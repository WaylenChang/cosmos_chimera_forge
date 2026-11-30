import bpy,math
from mathutils import Vector
from pathlib import Path
s=bpy.context.scene;c=s.camera;p=Path(bpy.data.filepath).parent/'qa'
for fr,a in [(1,0),(10,42),(16,-32),(26,78),(31,-80),(37,0)]:
    s.frame_set(fr);v=Vector((math.sin(math.radians(a)),-math.cos(math.radians(a)),.03))
    center=bpy.data.objects['Kairos | pose rig'].pose.bones['Head'].head + Vector((0,-.035,.075))
    c.location=center+v*4;c.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler();c.data.ortho_scale=.34;s.cycles.samples=8;s.render.resolution_x=s.render.resolution_y=320
    s.render.filepath=str(p/f'v7-conversation-{fr}.png');bpy.ops.render.render(write_still=True)
