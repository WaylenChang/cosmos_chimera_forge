from pathlib import Path
import bpy
from mathutils import Vector
s=bpy.context.scene;rig=bpy.data.objects['Kairos | pose rig'];rig.animation_data.action=bpy.data.actions['chr_idle'];s.frame_set(1)
head=next(o for o in s.objects if o.name.startswith('04 •'));keys=head.data.shape_keys.key_blocks
d=Path(bpy.data.filepath).parent/'qa'/'surface-check'
c=s.camera;ctr=rig.pose.bones['Head'].head.copy()+Vector((0,-.018,.095));v=Vector((.12,-1,.06)).normalized()
c.location=ctr+4*v;c.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler();c.data.ortho_scale=.3
s.render.resolution_x=300;s.render.resolution_y=310;s.cycles.samples=4
for name in ('Viseme_A','Viseme_O'):
    for k in list(keys)[1:]:k.value=float(k.name==name)
    for side in 'LR':bpy.data.objects['Upper eyelid.'+side].data.shape_keys.key_blocks['Blink.'+side].value=float(name=='Viseme_O')
    s.render.filepath=str(d/(name+'.png'));bpy.ops.render.render(write_still=True)
