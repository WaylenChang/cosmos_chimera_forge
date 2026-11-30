import bpy,math
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene;c=s.camera;p=Path(bpy.data.filepath)
def shot(yaw,fr):
    s.frame_set(fr)
    t=math.radians(yaw);v=Vector((math.sin(t),-math.cos(t),0))
    c.location=Vector((0,0,1.645))+4*v;c.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler();c.data.ortho_scale=.32
    s.render.resolution_x=s.render.resolution_y=300;s.render.filepath=str(p.parent/'qa'/f'{p.stem}-profile-{yaw}-{fr}.png');bpy.ops.render.render(write_still=True)
for a in (90,-90,45,0):
    for f in (1,10,16):shot(a,f)
