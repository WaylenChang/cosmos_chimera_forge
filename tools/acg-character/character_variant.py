"""Create a reversible jaw-width trial for standard, separate-head Blender rigs.

blender -b --factory-startup --disable-autoexec --python-exit-code 5 \
    -P character_variant.py -- --source character.blend --profile trial.json --out new.blend

Only the Head mesh gains one relative shape key. A value of zero restores
the original face. The audit concerns geometry and curves, not visual quality.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import shutil
import sys
import tempfile

LIMIT = 0.05
KEY = "QA_JawWidth"


def settings(profile):
    if not isinstance(profile, dict) or not isinstance(profile.get("id"), str) or not profile["id"].strip():
        raise ValueError("profile.id is required")
    face = profile.get("face", {})
    if not isinstance(face, dict) or face.get("mode", "standard") != "standard":
        raise ValueError("jaw_width requires the standard face interface")
    variant = profile.get("variant")
    if not isinstance(variant, dict) or set(variant) != {"jaw_width"}:
        raise ValueError("expected only variant.jaw_width")
    width = variant["jaw_width"]
    if type(width) not in (int, float) or not -LIMIT <= width <= LIMIT:
        raise ValueError("jaw_width must be in [-0.05, 0.05]")
    for field in ("nodes", "aliases"):
        table = face.get(field, {})
        if not isinstance(table, dict) or not all(isinstance(s, str) and s.strip() for s in table.values()):
            raise ValueError(f"invalid face.{field}")
    return face, width


def check_paths(source, profile, out):
    if not source.is_file() or source.suffix.lower() != ".blend" or not profile.is_file():
        raise ValueError("expected existing source .blend and profile file")
    if out.suffix.lower() != ".blend":
        raise ValueError("output must be a new .blend file")
    report = out.with_suffix(".json")
    for target in (out, report):
        if target.exists() or target.is_symlink():
            raise FileExistsError(target)
    return report


def ramp(values, low, high):
    """Smooth falloff avoids a crease along mask boundaries."""
    import numpy as np
    x = np.clip((values - low) / (high - low), 0., 1.)
    return x * x * (3 - 2 * x)


def jaw_field(points, eye_l, eye_r, clearance, protected):
    """World-space metres, Z up. Infer frontal depth from the named eye pair."""
    import numpy as np
    span = np.linalg.norm(eye_l - eye_r)
    if not 0.025 < span < 0.20:
        raise ValueError("implausible eye separation for a metre-scale rig")
    lateral = (eye_l - eye_r) / span
    if abs(lateral[2]) > .1:
        raise ValueError("expected upright, neutral eye landmarks")
    front = np.cross(lateral, [0., 0., 1.])
    front /= np.linalg.norm(front)
    origin = (eye_l + eye_r) / 2
    rel = points - origin
    x, y = rel @ lateral, rel @ front
    central = (abs(x) < .12 * span) & (y > 0) & (rel[:, 2] < 0)
    if not central.any():
        raise ValueError("cannot locate the chin in front of the eyes")
    chin = np.where(central)[0][rel[central, 2].argmin()]
    height = -rel[chin, 2]
    depth = y[central].max()
    if not .45 < height / span < 1.8 or not .08 < depth / span < 1.3:
        raise ValueError("inconsistent chin or frontal landmarks")
    down = -rel[:, 2] / height
    side = abs(x) / span
    # Leave the eye line, central mouth, back of the head and ear/neck margins fixed.
    mask = (ramp(down, .30, .58) * (1 - ramp(down, .86, 1.0))
            * ramp(side, .30, .55) * (1 - ramp(side, .80, 1.05))
            * ramp(y / depth, -.12, .25) * ramp(clearance / span, .10, .25))
    mask[protected] = 0
    shift = (LIMIT * mask * x)[:, None] * lateral
    if not np.isfinite(shift).all() or not all(np.any(sign * shift @ lateral > 1e-6) for sign in (-1, 1)):
        raise ValueError("jaw region is empty or unilateral")
    return shift, {"eye_distance_mm": float(span * 1000), "chin_index": int(chin),
                   "eye_to_chin_mm": float(height * 1000), "front_depth_mm": float(depth * 1000)}


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def coords(vertices):
    import numpy as np
    a = np.empty(len(vertices) * 3, dtype="f")
    vertices.foreach_get("co", a)
    return a.reshape(-1, 3)


def world(obj):
    import numpy as np
    mat = np.asarray(obj.matrix_world)
    return coords(obj.data.vertices) @ mat[:3, :3].T + mat[:3, 3]


def resolve(scene, face):
    from character_face import DEFAULT_NODES, REQUIRED
    roles = {**DEFAULT_NODES, **face.get("nodes", {})}
    aliases = face.get("aliases", {})
    objects = {}
    for role, expected in REQUIRED["standard"].items():
        obj = scene.objects.get(roles[role])
        if obj is None or obj.type != "MESH" or not obj.data.shape_keys:
            raise ValueError(f"missing keyed mesh for {role}")
        keys = obj.data.shape_keys
        names = {aliases.get(k, k) for k in expected}
        if not keys.use_relative or len(names) != len(expected) or not names.issubset(keys.key_blocks.keys()):
            raise ValueError(f"invalid relative keys for {role}")
        objects[role] = obj
    if len(set(objects.values())) != len(objects):
        raise ValueError("ambiguous face roles")
    return objects


def fingerprint(bpy, objects):
    """Hash existing face shape data and action curves independently of their order."""
    import numpy as np
    face = hashlib.sha256()
    for role, obj in sorted(objects.items()):
        face.update(role.encode())
        face.update(coords(obj.data.vertices).tobytes())
        for key in obj.data.shape_keys.key_blocks:
            if key.name != KEY:
                face.update(key.name.encode())
                face.update(coords(key.data).tobytes())
    curves = hashlib.sha256()
    for action in sorted(bpy.data.actions, key=lambda a: a.name):
        curves.update(action.name.encode())
        for layer in action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        curves.update(repr((bag.slot_handle, fc.data_path, fc.array_index)).encode())
                        a = np.empty(2 * len(fc.keyframe_points), dtype="f")
                        fc.keyframe_points.foreach_get("co", a)
                        curves.update(a.tobytes())
    return {"face_sha256": face.hexdigest(), "action_keys_sha256": curves.hexdigest(),
            "actions": len(bpy.data.actions)}


def apply_variant(scene, objects, width):
    from mathutils.kdtree import KDTree
    import numpy as np
    head = objects["head"]
    keys = head.data.shape_keys
    if head.data.users != 1 or head.data.library or KEY in keys.key_blocks:
        raise ValueError("expected an unmodified, local, single-user head")
    if any(abs(k.value) > 1e-6 for k in list(keys.key_blocks)[1:]):
        raise ValueError("open the source at a neutral face first")
    base = coords(keys.reference_key.data)
    if not np.array_equal(base, coords(head.data.vertices)):
        raise ValueError("head basis differs from undeformed mesh")
    positions = world(head)
    eyes = [world(objects[n]).mean(axis=0) for n in ("eye_l", "eye_r")]
    anchors = ["Body surface", "L_EarShell", "R_EarShell", "L_EarConcha",
               "R_EarConcha", "L_EarRidge", "R_EarRidge"]
    if any(scene.objects.get(n) is None or scene.objects[n].type != "MESH" for n in anchors):
        raise ValueError("missing body or ear anchors")
    guard = np.vstack([world(scene.objects[n]) for n in anchors])
    guard = guard[guard[:, 2] >= positions[:, 2].min() - .06]
    tree = KDTree(len(guard))
    for i, point in enumerate(guard):
        tree.insert(point, i)
    tree.balance()
    distance = np.array([tree.find(p)[2] for p in positions])
    protected = np.zeros(len(base), dtype=bool)
    for poly in head.data.polygons:
        material = head.data.materials[poly.material_index]
        if material is None or not material.name.lower().startswith("skin"):
            protected[list(poly.vertices)] = True
    if not protected.any():
        raise ValueError("no eye/mouth material boundary")
    shift, facts = jaw_field(positions, *eyes, distance, protected)
    transform = np.asarray(head.matrix_world)[:3, :3]
    goal = (base + shift @ np.linalg.inv(transform).T).astype("f")
    diff = (goal.astype(float) - base) @ transform.T
    changed = np.linalg.norm(diff, axis=1) > 0
    locked = protected | (distance <= facts["eye_distance_mm"] * .0001)
    if changed[locked].any():
        raise ValueError("protected landmarks moved")
    block = head.shape_key_add(name=KEY, from_mix=False)
    block.slider_min = -1
    block.slider_max = 1
    block.data.foreach_set("co", goal.ravel())
    block.value = width / LIMIT
    head.data.update()
    facts.update(vertices=len(base), affected=int(changed.sum()), protected=int(locked.sum()),
                 min_anchor_distance_mm=float(distance[changed].min() * 1000),
                 max_delta_mm=float(np.linalg.norm(diff, axis=1).max() * abs(width / LIMIT) * 1000))
    return goal, facts


def verify(bpy, objects, goal, width, aliases):
    import numpy as np
    head = objects["head"]
    keys = head.data.shape_keys
    block = keys.key_blocks[KEY]
    if (not np.array_equal(goal, coords(block.data)) or block.relative_key != keys.reference_key
            or not math.isclose(block.value, width / LIMIT, abs_tol=1e-6)):
        raise ValueError("trial key readback failed")
    # The saved trial is closed without saving these in-memory probe changes.
    controls = [aliases.get(name, name) for name in ("Viseme_A", "Blink")]
    linked = [("teeth", controls[0]), ("tongue", controls[0]),
              ("eye_l", controls[1]), ("eye_r", controls[1])]
    old_modifiers = [(m, m.show_viewport) for m in head.modifiers]
    saved = block.value
    try:
        for modifier in head.modifiers:
            modifier.show_viewport = False
        worst = driver_error = 0.
        base = coords(keys.reference_key.data)
        for amount in (0., .5, 1., 0.):
            for name in controls:
                keys.key_blocks[name].value = amount
            for weight in (0., saved, 0.):
                block.value = weight
                keys.update_tag()
                bpy.context.view_layer.update()
                graph = bpy.context.evaluated_depsgraph_get()
                evaluated = head.evaluated_get(graph)
                expect = base + weight * (goal - base)
                for name in controls:
                    expect += amount * (coords(keys.key_blocks[name].data) - base)
                actual = coords(evaluated.data.vertices)
                if not np.isfinite(actual).all():
                    raise ValueError("non-finite evaluated geometry")
                worst = max(worst, float(np.linalg.norm(actual - expect, axis=1).max()))
                for role, name in linked:
                    part = objects[role].evaluated_get(graph)
                    value = part.data.shape_keys.key_blocks[name].value
                    driver_error = max(driver_error, abs(value - amount))
        if worst > 1.e-6 or driver_error > 1.e-6:
            raise ValueError(f"shape stack or driver mismatch {worst}, {driver_error}")
        return {"stack_max_error_mm": worst * 1000, "driver_max_error": driver_error,
                "expression_probe": controls, "stack_samples": 12}
    finally:
        for modifier, enabled in old_modifiers:
            modifier.show_viewport = enabled
        for name in controls:
            keys.key_blocks[name].value = 0.
        block.value = saved


def write_transfer(path, head, result):
    """Record verified neutral vertices and an additive identity offset, in glTF axes."""
    import numpy as np
    mesh = head.data
    keys = mesh.shape_keys
    base = coords(keys.reference_key.data)
    delta = (coords(keys.key_blocks[KEY].data) - base) * keys.key_blocks[KEY].value
    corners = np.empty(len(mesh.loops), dtype="<i4")
    sizes = np.empty(len(mesh.polygons), dtype="<i4")
    mesh.loops.foreach_get("vertex_index", corners)
    mesh.polygons.foreach_get("loop_total", sizes)
    axes = np.array([1, 1, -1], dtype="<f4")
    meta = {key: result[key] for key in ("id", "source_sha256", "jaw_width")}
    meta.update(version=1, node=head.name)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        np.savez_compressed(stream, metadata=json.dumps(meta), base=base[:, [0, 2, 1]] * axes,
                            delta=delta[:, [0, 2, 1]] * axes, corners=corners, sizes=sizes)
    result["transfer_sha256"] = sha(path)


def main(argv):
    import bpy
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from character_profile import parse
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("source", "profile", "out"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--transfer", type=Path, help="optional new .npz identity map")
    args = parser.parse_args(argv)
    source, path, out = (p.absolute() for p in (args.source, args.profile, args.out))
    report = check_paths(source, path, out)
    if args.transfer is not None:
        args.transfer = args.transfer.absolute()
        if args.transfer.suffix.lower() != ".npz":
            raise ValueError("transfer must be a new .npz file")
        if args.transfer.exists() or args.transfer.is_symlink():
            raise FileExistsError(args.transfer)
    profile = parse(path.read_bytes())
    face, width = settings(profile)
    before = sha(source)
    bpy.ops.wm.open_mainfile(filepath=str(source), load_ui=False)
    scene = bpy.context.scene
    if scene.unit_settings.scale_length != 1:
        raise ValueError("expected metre scene units")
    objects = resolve(scene, face)
    original = fingerprint(bpy, objects)
    goal, metrics = apply_variant(scene, objects, width)
    out.parent.mkdir(parents=True, exist_ok=True)
    # The trial and final file must share a parent for Blender's // relative paths.
    with tempfile.NamedTemporaryFile(dir=out.parent, suffix=".blend", delete=False) as temp:
        trial = Path(temp.name)
    try:
        bpy.context.preferences.filepaths.save_version = 0
        if "FINISHED" not in bpy.ops.wm.save_as_mainfile(filepath=str(trial), copy=True, compress=True, relative_remap=True):
            raise ValueError("failed to save trial")
        bpy.ops.wm.open_mainfile(filepath=str(trial), load_ui=False)
        reopened = resolve(bpy.context.scene, face)
        if original != fingerprint(bpy, reopened):
            raise ValueError("face or animation key data changed")
        metrics.update(verify(bpy, reopened, goal, width, face.get("aliases", {})))
        if before != sha(source):
            raise ValueError("source changed during generation")
        result = dict(id=profile["id"], source_sha256=before, profile_sha256=sha(path),
                      output_sha256=sha(trial), blender=bpy.app.version_string,
                      jaw_width=width, key=KEY, key_value=width / LIMIT,
                      original=original, metrics=metrics, scope="Geometry trial only. Close-up quality unverified.")
        if args.transfer is not None:
            write_transfer(args.transfer, reopened["head"], result)
        data = json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False)
        with trial.open("rb") as src, out.open("xb") as dest:
            shutil.copyfileobj(src, dest)
        with report.open("x", encoding="utf8") as stream:
            stream.write(data)
        print(data)
    finally:
        trial.unlink(missing_ok=True)


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1:])
