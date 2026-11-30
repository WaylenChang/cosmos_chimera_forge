import bpy,math
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene;c=s.camera;p=Path(bpy.data.filepath).parent
for name,a,z,scale,w,h,fr in [('Kairos-v4',-12,.91,1.98,650,820,1),('head-v4',-20,1.63,.39,430,430,1),('creel-v4',148,.90,2.02,420,560,1)]:
    t=math.radians(a);v=Vector((math.sin(t),-math.cos(t),.045)).normalized()
    c.location=Vector((0,0,z))+4*v;c.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler();c.data.ortho_scale=scale
    s.frame_set(fr);s.cycles.samples=14;s.render.resolution_x=w;s.render.resolution_y=h;s.render.filepath=str(p/(name+'.png'));bpy.ops.render.render(write_still=True)
print('visemes', [k.name for k in bpy.data.objects['04 • Sculpted brow, cheeks, nose and jaw'].data.shape_keys.key_blocks])
