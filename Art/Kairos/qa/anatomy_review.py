import bpy,math
from mathutils import Vector
from pathlib import Path
s=bpy.context.scene;r=bpy.data.objects['Kairos | pose rig'];p=r.pose.bones;c=s.camera
d=Path(bpy.data.filepath).parent/'qa'/'anatomy-check';d.mkdir(exist_ok=True);tag=Path(bpy.data.filepath).stem
s.cycles.samples=8;s.render.resolution_percentage=100
def shot(label,ctr,direction,scale,size):
    direction=direction.normalized();c.location=ctr+direction*3;c.rotation_euler=(-direction).to_track_quat('-Z','Y').to_euler();c.data.ortho_scale=scale
    s.render.resolution_x,s.render.resolution_y=size;s.render.filepath=str(d/f'{tag}-{label}.png');bpy.ops.render.render(write_still=True)
def faceview(label,ang,pt=(0,-.025,1.646),scale=.285):
    h=p['Head'];xf=h.matrix@h.bone.matrix_local.inverted();a=math.radians(ang)
    shot(label,xf@Vector(pt),xf.to_quaternion()@Vector((math.sin(a),-math.cos(a),.015)),scale,(328,330))
r.animation_data.action=bpy.data.actions['chr_idle'];s.frame_set(1)
for i,yaw in enumerate((0,37,88,-45,-88)):faceview('face'+str(i),yaw)
for side,sg in [('L',1),('R',-1)]:faceview('ear'+side,sg*84,(sg*.076,.001,1.642),.126)
for a,yaw in enumerate((0,47,90,180)):
    ry=math.radians(yaw);shot('feet'+str(a),Vector((0,0,.23)),Vector((math.sin(ry),-math.cos(ry),.09)),.78,(300,290))
shot('standing',Vector((0,0,.91)),Vector((.12,-1,.025)),1.99,(290,400))
r.animation_data.action=bpy.data.actions['chr_fish_wait'];s.frame_set(1)
b=p['Digit5.1.R'];cen=b.head.lerp(p['Digit5.2.R'].tail,.45)
for i,v in enumerate([(-1,0,.3),(-.7,-.7,.3),(.6,-.8,.05)]):shot('thumb'+str(i),cen,Vector(v),.145,(308,290))
r.animation_data.action=bpy.data.actions['chr_idle'];s.frame_set(1)
head=next(o for o in s.objects if o.name.startswith('04 •'))
for nm in ('A','O'):
    for k in list(head.data.shape_keys.key_blocks)[1:]:k.value=float(k.name=='Viseme_'+nm)
    for side in 'LR':bpy.data.objects['Upper eyelid.'+side].data.shape_keys.key_blocks['Blink.'+side].value=float(nm=='O')
    faceview('speech'+nm,30)
