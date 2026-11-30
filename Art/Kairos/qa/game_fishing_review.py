import bpy,math
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene;r=bpy.data.objects['Kairos | pose rig'];c=s.camera;d=Path(bpy.data.filepath).parent/'qa'
s.cycles.samples=4;s.render.resolution_x=340;s.render.resolution_y=360
for name,fr in [('fish_cast',1),('fish_cast',13),('fish_cast',17),('fish_reel',17),('fish_wait',32)]:
    r.animation_data.action=bpy.data.actions['chr_'+name];s.frame_set(fr)
    center=Vector((0,-.15,1.29));v=Vector((.5,-1,.08)).normalized();c.location=center+4*v;c.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler();c.data.ortho_scale=1.65
    s.render.filepath=str(d/f'{name}-{fr}.png');bpy.ops.render.render(write_still=True)
