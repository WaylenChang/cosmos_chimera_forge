import bpy
from mathutils import Vector
from pathlib import Path
s=bpy.context.scene;d=Path(bpy.data.filepath).parent;r=bpy.data.objects['Kairos | pose rig']
assert all(i.packed_file for i in bpy.data.images if i.source=='FILE')
assert len([b for b in r.data.bones if b.name.startswith('Digit')])==30
assert len([b for b in r.data.bones if b.name.startswith('Toe')])==10
o=bpy.data.objects['Kairos | editable fitting anatomy']
assert all(abs(sum(g.weight for g in v.groups)-1)<.001 for v in o.data.vertices)
r.data.pose_position='REST';s.frame_set(1);c=s.camera;c.location=(0,-4,.90);c.rotation_euler=(Vector((0,0,.90))-c.location).to_track_quat('-Z','Y').to_euler();c.data.ortho_scale=2.08
s.cycles.samples=8;s.render.resolution_x=s.render.resolution_y=560;s.render.filepath=str(d/'qa/v7-rest.png');bpy.ops.render.render(write_still=True)
head=bpy.data.objects['04 • Sculpted brow, cheeks, nose and jaw']
top=max(v.co.z for v in bpy.data.objects['05 • Crown and wrapped hairline'].data.vertices)
chin=min(v.co.z for v in head.data.vertices);ground=min(v.co.z for v in o.data.vertices)
assert len([k for k in head.data.shape_keys.key_blocks if k.name.startswith('Viseme')])==6
print('fitting verts',len(o.data.vertices),'crown to foot',round(top-ground,3),'crown to chin',round(top-chin,3),'projected ratio',round((top-ground)/(top-chin),2))
