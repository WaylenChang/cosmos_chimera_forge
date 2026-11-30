import bpy,math
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene;c=s.camera;root=Path(bpy.data.filepath).parent;r=bpy.data.objects['Kairos | pose rig']
r.animation_data.action=bpy.data.actions['Kairos | check the fishing rod']
def shot(name,angle,pitch,frame,scale,z,w,h,samples):
    s.frame_set(frame)
    a,b=map(math.radians,(angle,pitch));v=Vector((math.sin(a)*math.cos(b),-math.cos(a)*math.cos(b),math.sin(b)))
    center=Vector((0,-.055,z));c.location=center+4*v;c.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler();c.data.ortho_scale=scale
    s.cycles.samples=samples;s.render.resolution_x=w;s.render.resolution_y=h;s.render.filepath=str(root/name);bpy.ops.render.render(write_still=True)
bpy.data.objects['Studio | slate floor'].hide_render=True
for i,(a,b) in enumerate([(j,0) for j in range(0,360,45)]+[(20,j) for j in (-89,-65,-40,-15,15,40,65,89)]):
    shot('qa/v7-orbit-%d.png'%i,a,b,1,2.32,.91,194,216,3)


