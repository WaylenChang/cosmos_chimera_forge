import bpy,math
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene;c=s.camera;d=Path(bpy.data.filepath).parent/'qa';prefix=Path(bpy.data.filepath).stem
def shot(tag,frame,yaw,z,scale,w,h,pitch=1):
    s.frame_set(frame)
    a,b=map(math.radians,(yaw,pitch));v=Vector((math.sin(a)*math.cos(b),-math.cos(a)*math.cos(b),math.sin(b)))
    c.location=Vector((0,0,z))+4*v;c.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler();c.data.ortho_scale=scale
    s.render.resolution_x=w;s.render.resolution_y=h;s.render.filepath=str(d/(prefix+'-'+tag+'.png'));bpy.ops.render.render(write_still=True)
shot('face',1,-18,1.64,.34,420,420)
shot('close',16,-18,1.64,.34,420,420)
shot('side',1,60,.77,.56,400,440)
shot('full',1,-10,.9,2.03,600,760,2)
if prefix.endswith('v2'):
    for frame in [14,15,16,17,18,19,20]:
        shot('blink'+str(frame),frame,-18,1.64,.34,320,320)
