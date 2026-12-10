"""Run with blender -b --factory-startup --python-exit-code 1 -P this_file.py."""
from pathlib import Path
import sys
import tempfile

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "acg-character"))
from garment_physics import MODIFIER, apply_collision, configure, contact_dependencies, material_surface


from rigid_accessory_contact import separate_rigid_mount, follow_rigid_contact


def sheet(name, x):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([(x, 0, 0), (x, 1, 0), (x, 0, 1)], [], [(0, 1, 2)])
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


body, shirt, coat = [sheet(name, i * .01) for i, name in enumerate(("body", "shirt", "coat"))]
configure(shirt, "fitted", body=body)
fabric = bpy.data.materials.new("exterior")
shirt.data.materials.append(fabric)
patch = material_surface(shirt, fabric)
configure(coat, "loose", body=body, inner_layers=[patch])
with tempfile.TemporaryDirectory() as tmp:
    path = str(Path(tmp) / "layers.blend")
    bpy.ops.wm.save_as_mainfile(filepath=path)
    bpy.ops.wm.open_mainfile(filepath=path)
    body, shirt, coat = [bpy.data.objects[name] for name in ("body", "shirt", "coat")]
    assert set(contact_dependencies(shirt)) == {body}
    patch = material_surface(shirt, bpy.data.materials["exterior"])
    assert set(contact_dependencies(coat)) == {body, patch}
    assert set(contact_dependencies(patch)) == {shirt}
    assert len(patch.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.polygons) == 1
    try:
        apply_collision(shirt, shirt.modifiers[MODIFIER], body, [coat])
    except ValueError as error:
        assert "cyclic" in str(error)
    else:
        raise AssertionError("mutual simulation dependency accepted")
    assert set(contact_dependencies(shirt)) == {body}
    apply_collision(coat, coat.modifiers[MODIFIER], body, initialize=False)
    assert set(contact_dependencies(coat)) == {body}
print("Passed cloth/XPBD layered contact, reload, cycle and removal checks")


support, mount, pin = [sheet(name, x) for name, x in [('knot', 0), ('cap', .001), ('pin', .008)]]
separate_rigid_mount(mount, support, .004)
follow_rigid_contact(pin, mount)
assert set(contact_dependencies(pin)) == {mount}
try:
    separate_rigid_mount(support, pin, .001)
except ValueError as error:
    assert 'cyclic' in str(error)
else:
    raise AssertionError('accepted a support driven by its own follower')
for x, mount_x, pin_x in [(0, .004, .011), (.02, .021, .008)]:
    mount.location.x = x
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    for obj, expected in ((mount, mount_x), (pin, pin_x)):
        evaluated = obj.evaluated_get(graph)
        point = evaluated.matrix_world @ evaluated.data.vertices[0].co
        assert abs(point.x - expected) < .000001, (obj.name, point.x, expected)
print('Passed rigid mount, fixed accessory and contact release checks')
