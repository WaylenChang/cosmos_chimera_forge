from pathlib import Path
import bpy,math
from mathutils import Vector
s=bpy.context.scene;c=s.camera;d=Path(bpy.data.filepath).parent/'qa'
def shoot(fr,yaw,size,name):
    s.frame_set(fr)
    a=math.radians(yaw);v=Vector((math.sin(a),-math.cos(a),.012)).normalized()
    c.location=Vector((0,0,1.645))+4*v;c.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler();c.data.ortho_scale=.30
    s.render.resolution_x=s.render.resolution_y=size;s.render.filepath=str(d/(name+'.png'));bpy.ops.render.render(write_still=True)
for fr in range(1,50,2):shoot(fr,-18,350,'talk-%02d'%fr)
for name,fr in [('A',10),('I',26),('U',20),('E',37),('O',16),('MBP',31)]:
    for a in [0,45,-45,85,-85]:shoot(fr,a,220,'mouth-%s-%d'%(name,a))
