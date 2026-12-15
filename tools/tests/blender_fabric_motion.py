"""Blender headless check: one pinned edge, gravity, free motion and floor contact."""
import math
from pathlib import Path
import sys
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "acg-character"))
from garment_physics import configure, FABRICS

scene = bpy.context.scene
scene.render.fps = 30
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete()
bpy.ops.mesh.primitive_cube_add(size=2, location=(0, 0, -1))
floor = bpy.context.object
floor.scale = (6, 6, 1)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
for frame, height in ((1, 0), (60, 0), (75, .035), (90, 0), (120, 0)):
    floor.location.z = height - 1
    floor.keyframe_insert(data_path="location", frame=frame)
samples = []
swing = {}


def strip(fabric, fit, collide, resolution=1):
    x = len(samples) * .55 - 2
    w, h = 4 * resolution + 1, 10 * resolution + 1
    points = [(x + i * .12 / (w - 1), j * .3 / (h - 1), .15)
              for j in range(h) for i in range(w)]
    faces = [(i, i + 1, i + w + 1, i + w) for i in range(w * (h - 1)) if i % w < w - 1]
    mesh = bpy.data.meshes.new(fabric)
    mesh.from_pydata(points, [], faces)
    obj = bpy.data.objects.new(fabric, mesh)
    scene.collection.objects.link(obj)
    obj.vertex_groups.new(name="seam").add(list(range(w)), 1, "REPLACE")
    mod = configure(obj, fit, "seam", floor if collide else None, fabric=fabric)
    if mod.type == "CLOTH":
        mass = mod.settings.mass
    else:
        node = next(n for n in mod.node_group.nodes if n.bl_idname == "GeometryNodeGroup")
        mass = node.inputs["Mass"].default_value
    assert math.isclose(mass * len(points), .036 * FABRICS[fabric][0], rel_tol=1e-4)
    swing[obj.name] = []
    samples.append((obj, fit, fabric, collide, []))


for fit in ("fitted", "loose"):
    strip("silk", fit, False)
    strip("silk", fit, True)
    strip("denim", fit, True)
    strip("denim", fit, False)
strip("cotton", "fitted", True, 2)
strip("knit", "loose", True)
for frame in range(1, 121):
    scene.frame_set(frame)
    dg = bpy.context.evaluated_depsgraph_get()
    for obj, fit, fabric, collide, track in samples:
        v = obj.evaluated_get(dg).data.vertices
        assert (v[0].co - obj.data.vertices[0].co).length < .001, (fit, fabric, frame, v[0].co[:])
        assert all(math.isfinite(c) for vertex in v for c in vertex.co)
        track.append(v[-1].co.z)
        swing[obj.name].append(v[-1].co.y)
for obj, fit, fabric, collide, track in samples:
    print(fit, fabric, collide, [round(v, 5) for v in (min(track), track[-1], max(track[-10:])-min(track[-10:]))])

    if collide:
        assert .030 < track[74] < .05, (fit, fabric, "moving collider", track[74])
        assert min(track) > -.003 and abs(track[-1]) < .01, (fit, fabric, "contact")
        assert max(track[-10:]) - min(track[-10:]) < .005, (fit, fabric, "settling")
    else:
        assert min(track) < -.10, (fit, fabric, "free fall")
        # Near vertical, the tip swings laterally with little change in height.
        lateral = swing[obj.name]
        assert min(lateral) < -.005 and max(lateral[lateral.index(min(lateral)):]) > 0, (fit, fabric)
        assert max(map(abs, lateral[-15:])) < abs(min(lateral)), (fit, fabric, "decay")
for fit in ("fitted", "loose"):
    silk, denim = [track for _, backend, _, collide, track in samples if backend == fit and not collide]
    assert max(abs(a - b) for a, b in zip(silk, denim)) > .002, fit
