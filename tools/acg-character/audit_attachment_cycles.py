"""Measure a selected garment and attached detail through named Blender actions."""
import argparse
import hashlib
import json
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from motion_bindings import clip_bindings, set_clip
from secondary_motion import attachment_drift, edge_stretch


def geometry(obj, graph):
    evaluated = obj.evaluated_get(graph)
    mesh = evaluated.data
    xyz = np.empty((len(mesh.vertices), 3), np.float32)
    mesh.vertices.foreach_get("co", xyz.ravel())
    world = np.asarray(evaluated.matrix_world)
    return xyz @ world[:3, :3].T + world[:3, 3]


def audit(args):
    if args.output.exists():
        raise ValueError("Choose a new JSON output")
    bpy.ops.wm.open_mainfile(filepath=str(args.source.resolve()), load_ui=False)
    scene = bpy.context.scene
    rig, support, detail = [scene.objects[n] for n in (args.rig, args.support, args.detail)]
    if rig.type != "ARMATURE" or any(o.type != "MESH" for o in (support, detail)) or support == detail:
        raise ValueError("Expected one armature and two distinct mesh objects")
    scale = scene.unit_settings.scale_length if args.metres_per_unit is None else args.metres_per_unit
    if not np.isfinite(scale) or scale <= 0:
        raise ValueError("Invalid metres per scene unit")
    targets = list(scene.objects)
    shapes = {o.data.shape_keys: [k.value for k in o.data.shape_keys.key_blocks]
              for o in targets if o.type == "MESH" and o.data.shape_keys}
    transforms = {o: o.matrix_basis.copy() for o in targets}
    poses = {bone: bone.matrix_basis.copy() for bone in rig.pose.bones}
    bindings = clip_bindings([*targets, *shapes], True)
    rig.data.pose_position = "REST"
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    def points(obj):
        return geometry(obj, graph) * scale
    rest, accessory = points(support), points(detail)
    edges = np.array([edge.vertices[:] for edge in support.evaluated_get(graph).data.edges])
    rig.data.pose_position = "POSE"
    clips = {}
    for name in args.clips:
        action = bpy.data.actions[name]
        if rig not in bindings.get(action, {}) or name in clips:
            raise ValueError(f"{name}: duplicate or not bound to the supplied rig")
        set_clip(bindings, action, transforms, poses, shapes)
        start, end = action.frame_range
        if not start.is_integer() or not end.is_integer():
            raise ValueError(f"{name}: expected whole-frame bounds")
        rows = []
        for frame in range(int(start), int(end) + 1):
            scene.frame_set(frame)
            current, observed = points(support), points(detail)
            rows.append(dict(frame=frame, **edge_stretch(rest, current, edges, limit_m=args.limit_mm / 1000,
                                                        limit_ratio=args.limit_ratio),
                             **attachment_drift(rest, current, accessory, observed)))
        clips[name] = rows
    with args.source.open("rb") as stream:
        model_sha = hashlib.file_digest(stream, "sha256").hexdigest()
    result = dict(source_sha256=model_sha, rig=rig.name, support=support.name, detail=detail.name,
                  metres_per_unit=scale, limit_mm=args.limit_mm, limit_ratio=args.limit_ratio, clips=clips)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    for key in ("rig", "support", "detail"):
        parser.add_argument("--" + key, required=True)
    parser.add_argument("--clips", nargs="+", required=True)
    parser.add_argument("--limit-mm", type=float, required=True)
    parser.add_argument("--limit-ratio", type=float, required=True)
    parser.add_argument("--metres-per-unit", type=float)
    audit(parser.parse_args(sys.argv[sys.argv.index("--") + 1:]))
