"""Inspect the saved 45-ring study meshes in Blender without saving changes."""

import json
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def tree(obj):
    return BVHTree.FromPolygons(
        [obj.matrix_world @ v.co for v in obj.data.vertices],
        [p.vertices[:] for p in obj.data.polygons],
    )


folder = Path(bpy.data.filepath).parent
locks = json.loads((folder / "locks.json").read_bytes())
objects = bpy.context.scene.objects
base = tree(objects["Scalp_00"])
seen = set()
for name, spec in locks.items():
    obj = objects[name]
    mesh = obj.data
    if mesh in seen or not mesh.color_attributes:
        raise ValueError(name)
    seen.add(mesh)
    if spec["group"] == "Scalp":
        continue
    bm = bmesh.new()
    bm.from_mesh(mesh)
    if len(bm.verts) != 45 * 24 or not all(e.is_manifold for e in bm.edges):
        raise ValueError("Unexpected topology " + name)
    bm.free()
    root = spec["path_mm"][0]
    center = Vector((root[0], -root[2], root[1])) * 0.001
    ring = [obj.matrix_world @ mesh.vertices[i].co for i in range(24)]
    if (sum(ring, Vector()) / 24 - center).length > 0.0001:
        raise ValueError("First ring center mismatch " + name)
    cap = BVHTree.FromPolygons(ring, [(0, i, i + 1) for i in range(1, 23)])
    if not base.overlap(cap):
        raise ValueError("Root cap misses scalp " + name)
    hidden = obj.hide_get()
    obj.hide_set(not hidden)
    if obj.hide_get() == hidden:
        raise ValueError("Visibility failed " + name)
    obj.hide_set(hidden)
print(
    folder.name,
    len(seen) - 1,
    "closed locks with root cap contact and independent data",
)
