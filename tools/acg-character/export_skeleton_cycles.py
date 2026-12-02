"""Bake evaluated skeleton motion to a self-contained Blender reference scene."""
import argparse
import hashlib
import json
import sys
import tempfile
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from motion_bindings import clip_bindings, set_clip


def fingerprint(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def matrices(rig):
    return np.array([rig.matrix_world @ bone.matrix for bone in rig.pose.bones])


def key_transform(obj, matrix, frame, last):
    loc, rotation, scale = matrix.decompose()
    if last is not None:
        rotation.make_compatible(last)
    obj.location, obj.rotation_quaternion, obj.scale = loc, rotation, scale
    for prop in ("location", "rotation_quaternion", "scale"):
        obj.keyframe_insert(prop, frame=frame, group=obj.name)
    return rotation


def export(args):
    source, output = args.source.resolve(), args.output.resolve()
    report = output.with_suffix(".json")
    if output.suffix.lower() != ".blend" or output.exists() or report.exists():
        raise ValueError("Choose a new .blend output and matching JSON report path")
    bpy.ops.wm.open_mainfile(filepath=str(source), load_ui=False)
    scene = bpy.context.scene
    rig = scene.objects[args.rig]
    if rig.type != "ARMATURE" or len(set(args.clips)) != len(args.clips):
        raise ValueError("Expected an armature and distinct action names")
    rig.data.pose_position = "POSE"
    targets = list(scene.objects)
    shapes = {o.data.shape_keys: [k.value for k in o.data.shape_keys.key_blocks]
              for o in targets if o.type == "MESH" and o.data.shape_keys}
    transforms = {o: o.matrix_basis.copy() for o in targets}
    poses = {b: b.matrix_basis.copy() for b in rig.pose.bones}
    bindings = clip_bindings([*targets, *shapes], True)
    lib = bpy.data.scenes.new("Skeleton motion reference")
    lib.render.fps, lib.render.fps_base = scene.render.fps, scene.render.fps_base
    skeleton = bpy.data.objects.new("Reference skeleton", rig.data.copy())
    lib.collection.objects.link(skeleton)
    scene.collection.objects.link(skeleton)
    bpy.context.view_layer.update()
    skeleton.rotation_mode = "QUATERNION"
    order = [bone.name for bone in rig.pose.bones]
    for bone in skeleton.pose.bones:
        bone.rotation_mode = "QUATERNION"
    expected = {}
    actions = []
    ranges = {}
    for name in args.clips:
        original = bpy.data.actions[name]
        if rig not in bindings.get(original, {}):
            raise ValueError(f"{name}: no authored slot for {rig.name}")
        start, end = original.frame_range
        if not start.is_integer() or not end.is_integer():
            raise ValueError(f"{name}: expected whole-frame clip bounds")
        ranges[name] = [int(start), int(end)]
        set_clip(bindings, original, transforms, poses, shapes)
        original.name = "source " + name
        action = bpy.data.actions.new(name)
        action.use_fake_user = True
        data = skeleton.animation_data_create()
        data.action = action
        actions.append(action)
        expected[name] = []
        previous = {}
        for frame in range(int(start), int(end) + 1):
            scene.frame_set(frame)
            expected[name].append(matrices(rig))
            previous[None] = key_transform(skeleton, rig.matrix_world, frame, previous.get(None))
            for bone in rig.pose.bones:
                previous[bone.name] = key_transform(skeleton.pose.bones[bone.name], bone.matrix_basis,
                                                     frame, previous.get(bone.name))
    skeleton.animation_data.action = actions[0]
    lib.frame_start, lib.frame_end = ranges[args.clips[0]]
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as folder:
        tmp = Path(folder) / output.name
        bpy.data.libraries.write(str(tmp), {lib, *actions}, fake_user=True, compress=True)
        bpy.ops.wm.open_mainfile(filepath=str(tmp), load_ui=False)
        scene = bpy.context.scene
        skeleton, = scene.objects
        if skeleton.type != "ARMATURE" or set(a.name for a in bpy.data.actions) != set(args.clips):
            raise ValueError("Unexpected contents in the reference library")
        if [b.name for b in skeleton.pose.bones] != order:
            raise ValueError("Skeleton changed during serialization")
        errors = {}
        for name in args.clips:
            action = bpy.data.actions[name]
            skeleton.animation_data.action = action
            skeleton.animation_data.action_slot = action.slots[0]
            start, end = ranges[name]
            worst = 0.0
            for i, frame in enumerate(range(start, end + 1)):
                scene.frame_set(frame)
                worst = max(worst, float(np.max(np.abs(matrices(skeleton) - expected[name][i]))))
            if not np.isfinite(worst) or worst > 0.0001:
                raise ValueError(f"{name}: pose matrix readback error {worst}")
            errors[name] = worst
        record = dict(source=source.name, source_sha256=fingerprint(source), rig=args.rig, bones=len(order),
                      fps=scene.render.fps / scene.render.fps_base, clips=ranges,
                      max_world_matrix_element_error=errors, library_sha256=fingerprint(tmp))
        tmp.rename(output)
        report.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--rig", required=True)
    parser.add_argument("--clips", nargs="+", required=True)
    export(parser.parse_args(sys.argv[sys.argv.index("--") + 1:]))
