from pathlib import Path
from math import sin,cos,radians as rad
from mathutils import Vector
import bpy,sys
d=Path(bpy.data.filepath).parent/'qa'/'surface-check';d.mkdir(exist_ok=True)
s=bpy.context.scene;r=bpy.data.objects['Kairos | pose rig'];cam=s.camera;s.cycles.samples=4
s.render.resolution_percentage=100;bpy.data.objects['Studio | slate floor'].hide_render=True
refined='refined' in bpy.data.filepath
tag='new' if refined else 'old'
def shot(key,cen,yaw,pitch,scale,size):
    yaw=rad(yaw);pitch=rad(pitch);v=Vector((sin(yaw)*cos(pitch),-cos(yaw)*cos(pitch),sin(pitch)))
    cam.location=Vector(cen)+4*v;cam.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale
    s.render.resolution_x,s.render.resolution_y=size;s.render.filepath=str(d/f'{tag}-{key}.png');bpy.ops.render.render(write_still=True)
r.animation_data.action=bpy.data.actions['chr_fish_wait'];s.frame_set(1)
bone=r.pose.bones['Fishing rod'];center=bone.head+(bone.tail-bone.head).normalized()*.081
for i,yaw in enumerate((-92,8,110)):shot('grip'+str(i),center,yaw,22,.18,(310,300))
r.animation_data.action=bpy.data.actions['chr_idle'];s.frame_set(1);c=r.pose.bones['Head'].head.copy();c.z+=.095;c.y-=.018
for i,ang in enumerate((0,45,-72)):shot('face'+str(i),c,ang,3,.295,(310,320))
for i,(a,b) in enumerate([(a,0) for a in range(0,360,45)]+[(25,b) for b in (-88,-65,-40,-15,15,40,65,88)]):
    if refined or i<3:shot('body%02d'%i,(0,0,.94),a,b,2.12,(220,280))
if refined:
    for n,fr in [('chr_run',7),('chr_crouch',15),('chr_fish_cast',13)]:
        r.animation_data.action=bpy.data.actions[n];s.frame_set(fr);shot(n,(0,0,.95),25,2,2.18,(220,280))
    r.animation_data.action=bpy.data.actions['chr_idle'];s.frame_set(1)
    for o in s.objects:
        if o.type=='LIGHT':o.location.x*=-1;o.rotation_euler=(Vector((0,0,1.5))-o.location).to_track_quat('-Z','Y').to_euler()
    shot('reversed-key',c,0,3,.295,(310,320))
