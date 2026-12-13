"""Blender batch export for Unity's Model + Model@clip convention.

blender -b --factory-startup --python-exit-code 1 -P character_fbx.py -- \
    --source model.glb --out model.fbx --clip chr_idle --clip chr_run
Use --clips-json file.json for a JSON array of names. The companion takes
contain bone animation only. GLB inputs use the active mesh on each node.
"""
import argparse
import json
import math
from pathlib import Path
import re
import shutil
import struct
import sys
from tempfile import TemporaryDirectory


def paths(out, clips):
    if out.suffix.lower() != ".fbx" or not out.stem or "@" in out.stem:
        raise ValueError("--out must be a model .fbx without @")
    if not isinstance(clips, list):
        raise ValueError("clips must be an array of names")
    result = {}
    names = set()
    for name in clips:
        if (not isinstance(name, str) or not name.strip() or name != name.strip()
                or re.search(r'[\x00-\x1f<>:"/\\|?*@]', name) or name.endswith(".")
                or len(name.encode()) > 63):
            raise ValueError(f"invalid clip name: {name!r}")
        if name.casefold() in names:
            raise ValueError(f"duplicate clip: {name}")
        names.add(name.casefold())
        result[name] = out.with_name(f"{out.stem}@{name}.fbx")
    return result


def select_glb(source, dest, clips):
    """Copy GLB chunks verbatim, filtering animation records before Blender imports them."""
    with source.open("rb") as stream:
        header = stream.read(20)
        if len(header) != 20:
            raise ValueError("truncated GLB header")
        magic, version, size, count, kind = struct.unpack("<4sIII4s", header)
        if (magic, version, size, kind) != (b"glTF", 2, source.stat().st_size, b"JSON") or count > size - 20 or count % 4:
            raise ValueError("invalid GLB header")
        doc = json.loads(stream.read(count))
        if any("uri" in item and not item["uri"].startswith("data:")
               for key in ("buffers", "images") for item in doc.get(key, [])):
            raise ValueError("external resources are unsupported; use a packed source")
        animations = doc.pop("animations", [])
        selected = {}
        for name in clips:
            found = [a for a in animations if a.get("name") == name]
            if len(found) != 1:
                raise ValueError(f"missing or ambiguous clip: {name}")
            selected[name] = found[0]
        if selected:
            doc["animations"] = list(selected.values())
        raw = json.dumps(doc, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode()
        raw += b" " * (-len(raw) % 4)
        with dest.open("xb") as target:
            target.write(struct.pack("<4sIII4s", magic, 2, size - count + len(raw), len(raw), kind))
            target.write(raw)
            shutil.copyfileobj(stream, target)
        return {k: sum(c["target"]["path"] == "weights" for c in a["channels"])
                for k, a in selected.items()}


def load(source, folder, clips):
    import bpy
    if source.suffix.lower() == ".glb":
        temp = folder / "selected.glb"
        morph_channels = select_glb(source, temp, clips)
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.context.scene.render.fps = 30
        bpy.ops.import_scene.gltf(filepath=str(temp), disable_bone_shape=True, import_pack_images=True)
    elif source.suffix.lower() == ".blend":
        bpy.ops.wm.open_mainfile(filepath=str(source), load_ui=False)
        morph_channels = {}
    else:
        raise ValueError("--source must be a .glb or .blend")
    return morph_channels


def _rig():
    import bpy
    rigs = [o for o in bpy.context.scene.objects if o.type == "ARMATURE"]
    if len(rigs) != 1:
        raise ValueError(f"expected one imported armature, got {len(rigs)}")
    return rigs[0]


def _bones(rig):
    return {b.name: b.parent.name if b.parent else None for b in rig.data.bones}


def _meshes(rig, objects):
    record = {}
    for obj in objects:
        if obj.type != "MESH":
            continue
        skin = any(m.type == "ARMATURE" and m.object == rig for m in obj.modifiers)
        groups = {g.index for g in obj.vertex_groups if g.name in rig.data.bones}
        weighted = sum(any(g.group in groups and g.weight > 0 for g in v.groups)
                       for v in obj.data.vertices) if skin else 0
        keys = obj.data.shape_keys
        record[obj.name] = dict(vertices=len(obj.data.vertices), skin=skin, weighted=weighted,
                                morphs=[k.name for k in keys.key_blocks[1:]] if keys else [])
    if not any(m["weighted"] for m in record.values()):
        raise ValueError("no meshes with armature weights")
    return record


def _export(folder, model, files, clips, morph_channels):
    import bpy
    from acg_render import _limit_weights
    from motion_bindings import clip_bindings, set_clip
    from mathutils import Matrix

    scene = bpy.context.scene
    rig = _rig()
    items = [o for o in scene.objects if o.type == "MESH" and not o.hide_render
             and (o.find_armature() == rig or o in rig.children_recursive)]
    shape_keys = {o.data.shape_keys for o in items if o.data.shape_keys}
    targets = [rig, *items, *shape_keys]
    bindings = clip_bindings(targets, True)
    actions = {}
    for name in clips:
        action = bpy.data.actions.get(name)
        if not action or rig not in bindings.get(action, {}):
            raise ValueError(f"no bound armature action: {name}")
        actions[name] = action
    for pb in rig.pose.bones:
        pb.matrix_basis = Matrix.Identity(4)
    rig.data.pose_position = "REST"
    bpy.context.view_layer.update()
    collection = bpy.data.collections.new("Character FBX model")
    collection.objects.link(rig)
    for o in items:
        collection.objects.link(o)
        for mod in o.modifiers:
            if mod.name == "acg_outline":
                mod.show_viewport = mod.show_render = False
        if o.vertex_groups:
            _limit_weights(o, set(rig.data.bones.keys()), 4)
    bones = _bones(rig)
    meshes = _meshes(rig, items)
    common = dict(add_leaf_bones=False, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS",
                  axis_forward="-Z", axis_up="Y", use_mesh_modifiers=False, check_existing=False)
    filename = folder / model.name
    print("Exporting model", filename.name, len(bones), len(meshes), flush=True)
    bpy.ops.export_scene.fbx(filepath=str(filename), collection=collection.name,
                             object_types={"ARMATURE", "MESH"}, mesh_smooth_type="FACE",
                             path_mode="COPY", embed_textures=True, bake_anim=False, **common)
    result = dict(bones=bones, rig=rig.name, meshes=meshes, clips={}, materials=_material_info(items))
    if not clips:
        return result
    # Mesh simulations and their shape-key channels are not part of armature-only takes.
    for obj in list(scene.objects):
        if obj.type == "MESH":
            for col in list(obj.users_collection):
                col.objects.unlink(obj)
    # Unity collapses a lone root. Keep the same rig hierarchy in the companion take.
    rig.data.pose_position = "POSE"
    keep = bpy.data.objects.new("acg_keep_root", None)
    scene.collection.objects.link(keep)
    anim = bpy.data.collections.new("Character FBX take")
    anim.objects.link(keep)
    anim.objects.link(rig)
    poses = {pb: Matrix.Identity(4) for pb in rig.pose.bones}
    transforms = {rig: rig.matrix_basis.copy()}
    for name, action in actions.items():
        bindings[action] = {rig: bindings[action][rig]}
        set_clip(bindings, action, transforms, poses, {})
        start, end = action.frame_range
        scene.frame_start, scene.frame_end = math.floor(start), math.ceil(end)
        if scene.frame_start == scene.frame_end:
            scene.frame_end += 1
        scene.name = name
        if scene.name != name:
            raise ValueError(f"cannot preserve take name: {name}")
        scene.frame_set(scene.frame_start)
        print("Exporting take", name, scene.frame_start, scene.frame_end, flush=True)
        bpy.ops.export_scene.fbx(filepath=str(folder / files[name].name), collection=anim.name,
                                 object_types={"ARMATURE", "EMPTY"}, bake_anim=True,
                                 bake_anim_use_all_actions=False, bake_anim_use_nla_strips=False,
                                 bake_anim_force_startend_keying=True, bake_anim_use_all_bones=True,
                                 bake_anim_simplify_factor=0.0, bake_anim_step=1, **common)
        result["clips"][name] = dict(frames=[scene.frame_start, scene.frame_end],
                                    fps=scene.render.fps / scene.render.fps_base,
                                    omitted_morph_channels=morph_channels.get(name))
    return result


def _fbx_info(path):
    from io_scene_fbx import parse_fbx
    root, version = parse_fbx.parse(str(path))
    objects = next(el.elems for el in root.elems if el.id == b"Objects")
    takes = [o.props[1].split(b"\0", 1)[0].decode() for o in objects if o.id == b"AnimationStack"]
    videos = [o for o in objects if o.id == b"Video"]
    embedded = [v for v in videos if any(e.id == b"Content" and e.props[0] for e in v.elems)]
    return dict(version=version, animation_stacks=takes, videos=len(videos),
                embedded_videos=len(embedded), materials=sum(o.id == b"Material" for o in objects))


def _material_info(objects):
    used = {slot.material for o in objects for slot in o.material_slots if slot.material}
    images, custom = set(), []
    for m in used:
        if not m.node_tree:
            continue
        nodes = m.node_tree.nodes
        images.update(n.image.name for n in nodes if n.type == "TEX_IMAGE" and n.image)
        if any(n.type in ("GROUP", "SHADERTORGB", "VALTORGB") for n in nodes):
            custom.append(m.name)
    return dict(source_materials=len(used), source_image_nodes=sorted(images),
                custom_shader_materials=sorted(custom),
                limits=["FBX cannot preserve procedural shader graphs or Unity toon shader assignments.",
                        "Embedded video counts do not validate texture channels or material appearance."])


def _readback(path):
    import bpy
    with path.open("rb") as f:
        if f.read(23) != b"Kaydara FBX Binary  \x00\x1a\x00":
            raise ValueError(f"not a binary FBX: {path}")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(path), use_image_search=False, use_anim=True, anim_offset=0)
    return _rig()


def _verify(folder, model, files, export):
    import bpy
    model_info = _fbx_info(folder / model.name)
    if model_info["animation_stacks"]:
        raise ValueError("unexpected animation in rest model")
    rig = _readback(folder / model.name)
    bones = _bones(rig)
    print("Model readback", rig.name, len(bones), len(bpy.data.actions), flush=True)
    if bones != export["bones"] or rig.name != export["rig"] or bpy.data.actions:
        raise ValueError(f"model skeleton or animation mismatch: {set(bones) ^ set(export['bones'])}")
    actual = _meshes(rig, bpy.context.scene.objects)
    before = export["meshes"]
    if set(actual) != set(before):
        raise ValueError(f"mesh name mismatch {set(actual) ^ set(before)}")
    for name, row in actual.items():
        if row != before[name]:
            raise ValueError(f"mesh mismatch: {name}, {str(row)[:280]} vs {str(before[name])[:280]}")
    report = dict(bones=len(bones), meshes=len(actual), skinned=sum(m["skin"] for m in actual.values()),
                  weighted_vertices=sum(m["weighted"] for m in actual.values()),
                  morph_names={k: v["morphs"] for k, v in actual.items() if v["morphs"]},
                  morph_vertices={k: v["vertices"] for k, v in actual.items() if v["morphs"]},
                  shape_keys=sum(len(m["morphs"]) for m in actual.values()), model_actions=0, takes={}, model_fbx=model_info)
    for name, path in files.items():
        if _fbx_info(folder / path.name)["animation_stacks"] != [name]:
            raise ValueError(f"expected exactly one FBX animation stack named {name}")
        rig = _readback(folder / path.name)
        actions = [(a.name, list(a.frame_range)) for a in bpy.data.actions]
        print("Take readback", rig.name, len(_bones(rig)), actions, flush=True)
        if _bones(rig) != bones or rig.name != export["rig"]:
            raise ValueError(f"take rig mismatch: {name}")
        if any(o.type == "MESH" for o in bpy.context.scene.objects):
            raise ValueError(f"unexpected mesh in armature take: {name}")
        # Blender splits a single stack into armature and static keep-root actions.
        if any(not key.endswith("|" + name) for key, frames in actions):
            raise ValueError(f"unexpected take: {actions}")
        if not rig.animation_data or not rig.animation_data.action:
            raise ValueError(f"unbound action: {name}")
        bound = rig.animation_data.action
        frames = list(bound.frame_range)
        duration = frames[1] - frames[0]
        scene = bpy.context.scene
        fps = scene.render.fps / scene.render.fps_base
        src = export["clips"][name]
        source_seconds = (src["frames"][1] - src["frames"][0]) / src["fps"]
        if duration <= 0 or abs(duration / fps - source_seconds) > 0.01 / fps:
            raise ValueError(f"take duration mismatch: {name}")
        report["takes"][name] = [bound.name, frames]
    return report


def generate(source, out, clips):
    import bpy
    if not bpy.app.background:
        raise ValueError("run in Blender background mode")
    source, out = source.absolute(), out.absolute()
    files = paths(out, clips)
    receipt = out.with_suffix(".fbx.json")
    outputs = [out, *files.values(), receipt]
    for p in outputs:
        if p.exists() or p.is_symlink():
            raise FileExistsError(p)
    out.parent.mkdir(parents=True, exist_ok=True)
    # Deep QA paths can exceed the Windows path limit inside Blender.
    with TemporaryDirectory() as stage:
        folder = Path(stage)
        channels = load(source, folder, clips)
        export = _export(folder, out, files, clips, channels)
        checks = _verify(folder, out, files, export)
        result = {"source": str(source), "model": str(out), "clips": export["clips"], "readback": checks,
                  "materials": export["materials"],
                  "unverified": ["Unity Avatar", "appearance", "contact", "physics"],
                  "limitations": ["Armature takes omit mesh morph curves, cloth simulation and object animation.",
                                  "Only the active outfit is exported, without runtime wardrobe alternatives."]}
        (folder / receipt.name).write_text(json.dumps(result, indent=2), encoding="utf8")
        for path in outputs:
            with (folder / path.name).open("rb") as src, path.open("xb") as dst:
                shutil.copyfileobj(src, dst)
    return result


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--clip", action="append", default=[])
    parser.add_argument("--clips-json", type=Path)
    args = parser.parse_args(argv)
    if args.clips_json:
        extra = json.loads(args.clips_json.read_text(encoding="utf-8-sig"))
        if not isinstance(extra, list):
            parser.error("--clips-json must be an array of names")
        args.clip.extend(extra)
    print(json.dumps(generate(args.source, args.out, args.clip), indent=2), flush=True)


if __name__ == "__main__":
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    main(sys.argv[sys.argv.index("--") + 1:])
