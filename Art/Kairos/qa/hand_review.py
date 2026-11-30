import bpy,math
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene;r=bpy.data.objects['Kairos | pose rig'];c=s.camera
for fr in [1,25]:
    s.frame_set(fr)
    bones=[b for b in r.pose.bones if b.name.startswith('Digit')]
    assert len(bones)==30 and all(b.rotation_quaternion.angle>.02 for b in bones)
    for o in [o for o in s.objects if o.name.startswith('Digit ')]:
        assert all(abs(sum(g.weight for g in v.groups)-1)<1e-5 for v in o.data.vertices)
    center=r.matrix_world@r.pose.bones['Digit3.1.L'].head
    v=Vector((.85,-.65,-.10)).normalized();c.location=center+v*3;c.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler();c.data.ortho_scale=.24
    s.render.resolution_x=s.render.resolution_y=340;s.render.filepath=str(Path(bpy.data.filepath).parent/'qa'/f'hand-v4-{fr}.png');bpy.ops.render.render(write_still=True)
