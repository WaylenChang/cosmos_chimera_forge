import bpy,math
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene;c=s.camera;p=Path(bpy.data.filepath);d=p.parent
def render(label,yaw,pitch,center,scale,w,h):
    a,b=map(math.radians,(yaw,pitch));v=Vector((math.sin(a)*math.cos(b),-math.cos(a)*math.cos(b),math.sin(b)))
    c.location=Vector(center)+v*4;c.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler();c.data.ortho_scale=scale
    s.render.resolution_x=w;s.render.resolution_y=h;s.render.filepath=str(d/'qa'/(p.stem+'-'+label+'.png'));bpy.ops.render.render(write_still=True)
render('trousers',66,0,(0,0,.7),.78,500,480)
render('sole',65,-65,(.06,-.014,.055),.37,500,330)
