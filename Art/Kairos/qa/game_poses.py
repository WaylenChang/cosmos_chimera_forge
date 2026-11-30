import bpy,math
from mathutils import Vector
from pathlib import Path
s=bpy.context.scene;r=bpy.data.objects['Kairos | pose rig'];c=s.camera;d=Path(bpy.data.filepath).parent/'qa'
s.cycles.samples=4;s.render.resolution_x=270;s.render.resolution_y=330
for name,fr in [('walk',8),('run',7),('jump',16),('roll_dodge',11),('crouch',18),('block',16),('attack',12),('knockdown',28)]:
    r.animation_data.action=bpy.data.actions['chr_'+name];s.frame_set(fr)
    hip=r.pose.bones['Hips'].head
    center=Vector((hip.x,hip.y,.98 if name!='jump' else 1.16))
    v=Vector((.48,-1,.17)).normalized();c.location=center+4*v;c.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler();c.data.ortho_scale=2.55 if name=='jump' else 2.18
    s.render.filepath=str(d/('game-'+name+'.png'));bpy.ops.render.render(write_still=True)
