"""Run with Blender --background Kairos.blend --python refine_kairos.py."""
import math
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

scene = bpy.context.scene
root = Path(__file__).resolve().parent
rig = bpy.data.objects['Kairos | pose rig']
unit = 1.78 / 679
front = bpy.data.materials['Paint • portrait']
ink = bpy.data.materials['Midnight indigo']
denim = bpy.data.materials['Indigo twill']
brass = bpy.data.materials['Worn brass']


def surface(obj):
    mesh = obj.data
    return BVHTree.FromPolygons([v.co for v in mesh.vertices], [p.vertices[:] for p in mesh.polygons])


def grid(name, columns, rows, vertices, materials, bone, texcoords=None):
    faces = []
    for j in range(rows - 1):
        for i in range(columns - 1):
            a = j * columns + i
            faces.append((a, a + columns, a + columns + 1, a + 1))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)
    for mat in materials:
        mesh.materials.append(mat)
    layer = mesh.uv_layers.new() if texcoords else None
    for face in mesh.polygons:
        face.use_smooth = True
        if layer:
            for loop in face.loop_indices:
                layer.data[loop].uv = texcoords[mesh.loops[loop].vertex_index]
    group = obj.vertex_groups.new(name=bone)
    group.add(list(range(len(vertices))), 1.0, 'REPLACE')
    obj.parent = rig
    arm = obj.modifiers.new('Follow character', 'ARMATURE')
    arm.object = rig
    return obj


face_surface = surface(bpy.data.objects['04 • Sculpted brow, cheeks, nose and jaw'])


def face_point(px, py, lift):
    x = (px * 640 / 1199 - 320) * unit
    z = (684 - py * 700 / 1312) * unit
    point, _, _, _ = face_surface.ray_cast(Vector((x, -1, z)), Vector((0, 1, 0)))
    if point is None:
        raise ValueError(f'Eyelid missed the face at {px}, {py}')
    point.y -= lift * unit
    return point


# Bounds follow each painted eye independently, including its canthi.
for side, x0, x1, top, bottom in [
    ('R', 564.5, 590, (98.1, 93.2, 98.1), (100.4, 104, 101.1)),
    ('L', 608.5, 634.8, (98.3, 93.1, 97.1), (101.3, 104, 99.8)),
]:
    opened, closed, uvs = [], [], []
    rows = (0, .24, .5, .79, .89, 1)
    for r in rows:
        for i in range(33):
            u = i / 32
            x = x0 + (x1 - x0) * u
            def arc(values):
                a, mid, b = values
                return a * (1-u) + b*u + 4*u*(1-u)*(mid-(a+b)/2)
            y0, y1 = arc(top), arc(bottom)
            opened.append(face_point(x, y0 + .3*r, .07))
            closed.append(face_point(x, y0 + (y1-y0)*r, .12 + .45*math.sin(math.pi*r)))
            uvs.append((x/1199, 1-(y1+1.6+1.2*r)/1312))
    lid = grid('Upper eyelid.'+side, 33, len(rows), opened, [front, ink], 'Head', uvs)
    for f in lid.data.polygons:
        if f.index//32 == len(rows)-2:
            f.material_index = 1
    lid.shape_key_add(name='Basis')
    blink = lid.shape_key_add(name='Blink.'+side)
    for vert, co in zip(blink.data, closed):
        vert.co = co
    for frame, value in ((1,0),(14,0),(16,1),(17,1),(20,0),(49,0)):
        blink.value = value
        blink.keyframe_insert(data_path='value', frame=frame)

# Wrap the gusset and flap around each thigh. The outer corners turn with the leg.
for sign, side in [(-1,'R'),(1,'L')]:
    bone = 'Thigh.'+side
    thigh = surface(bpy.data.objects['Cargo thigh.'+side])

    def pocket_point(u, h, thickness):
        theta = math.radians(26 + 94*u)
        normal = Vector((sign*math.sin(theta), -math.cos(theta), 0))
        center = Vector((sign*46*unit,4*unit,(684-h)*unit))
        point, _, _, _ = thigh.ray_cast(center + normal*.25, -normal)
        if point is None:
            raise ValueError(f'Cargo pocket missed thigh at {u}, {h}')
        return point + normal * (thickness*unit)

    for is_flap in (False, True):
        pts, uvs = [], []
        for j in range(9):
            v = j / 8
            for i in range(25):
                u = i / 24
                corner = (abs(2*u-1)**4)
                if is_flap:
                    h = 371 + 22*v - 5*corner*v - 3*u
                    depth = 3.5 + 4*v + 1.2*math.sin(math.pi*u)
                    # Sample plain twill so the metal stud has a single highlight.
                    tex_h = 401 + 12*v
                else:
                    h = 375 + 61*v - 4*corner*v - 3*u
                    depth = 1 + 5*math.sin(math.pi*(.07+.86*u))**.5 * math.sin(math.pi*(.08+.84*v))**.5
                    tex_h = 395 + 35*v
                pts.append(pocket_point(u,h,depth))
                tex_x = 320 + sign*(58 + 23*u)
                uvs.append((tex_x/640,1-tex_h/700))
        part = grid(('Flap.' if is_flap else 'Bellows pocket.')+side,25,9,pts,[front,denim],bone,uvs)
        # Extrude towards the thigh regardless of side-dependent winding.
        solid = part.modifiers.new('Folded return', 'SOLIDIFY')
        solid.thickness = (2.4 if is_flap else 4)*unit*sign
        solid.material_offset_rim = 1
    p = pocket_point(.44,385,8.8)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=10,location=p)
    stud=bpy.context.object
    stud.name='Pocket press stud.'+side
    stud.scale=(2.0*unit,2.0*unit,1.8*unit)
    stud.data.materials.append(brass)
    matrix=stud.matrix_world.copy()
    bpy.context.view_layer.update()
    matrix=stud.matrix_world.copy()
    stud.parent=rig
    stud.parent_type='BONE'
    stud.parent_bone=bone
    stud.matrix_world=matrix

scene.frame_set(1)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Kairos-v2.blend'))

