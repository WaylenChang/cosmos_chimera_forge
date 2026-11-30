import bpy,math
from mathutils import Vector
from pathlib import Path
D=Path(bpy.data.filepath).parent/'qa'/'lip-band';D.mkdir(exist_ok=True)
tag=Path(bpy.data.filepath).stem;s=bpy.context.scene;r=bpy.data.objects['Kairos | pose rig'];cam=s.camera
s.cycles.samples=6;s.render.resolution_percentage=100
r.animation_data.action=bpy.data.actions['chr_idle'];s.frame_set(1);pb=r.pose.bones['Head'];xf=pb.matrix@pb.bone.matrix_local.inverted()
h=next(o for o in s.objects if o.name.startswith('04 •'));keys=h.data.shape_keys.key_blocks
def shot(label,x,z,yaw,pitch,scale,w,h):
    center=xf@Vector((0,x,z));a,b=map(math.radians,(yaw,pitch))
    v=xf.to_quaternion()@Vector((math.sin(a)*math.cos(b),-math.cos(a)*math.cos(b),math.sin(b)));cam.location=center+3*v;cam.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale
    s.render.resolution_x=w;s.render.resolution_y=h;s.render.filepath=str(D/f'{tag}-{label}.png');bpy.ops.render.render(write_still=True)
for lab in ('Basis','MBP','A','O','I','E','U','AI'):
    for k in list(keys)[1:]:k.value=(.5 if lab=='AI' and k.name in ('Viseme_A','Viseme_I') else float(k.name=='Viseme_'+lab))
    for angle in ([0,42] if lab in ('Basis','A','O') else [0]):shot(lab+str(angle),-.079,1.602,angle,0,.098,310,210)
for k in list(keys)[1:]:k.value=0
for i,a in enumerate(range(0,360,45)):shot('band'+str(i),.003,1.686,a,7,.265,280,230)
shot('above',.003,1.685,132,48,.28,280,230)
