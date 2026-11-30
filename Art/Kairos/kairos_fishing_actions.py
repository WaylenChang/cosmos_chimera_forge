"""Pose the three fishing clips in Kairos's own grip space and bake both props."""
from pathlib import Path
import sys,math
from mathutils import Vector,Matrix,Quaternion
import bpy
d=Path(bpy.data.filepath).parent;sys.path.insert(0,str(d.parents[1]/'tools/acg-character'))
from build_shared_character_actions import two_bone
r=bpy.data.objects['Kairos | pose rig'];s=bpy.context.scene;pb=r.pose.bones
r.data.pose_position='REST';bpy.context.view_layer.update()
reelparts=[o for o in s.objects if o.name.startswith('Reel •')]
world={o:o.matrix_world.copy() for o in reelparts}
bpy.context.view_layer.objects.active=r;r.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
eb=r.data.edit_bones;b=eb.new('Line reel');b.head=(.154,-.113,.996);b.tail=(.154,-.113,1.06);b.parent=eb['Hips']
bpy.ops.object.mode_set(mode='OBJECT')
for ob in reelparts:
    ob.parent=r;ob.parent_type='BONE';ob.parent_bone='Line reel';ob.matrix_world=world[ob]
r.data.pose_position='POSE'
def reset():
    r.animation_data.action=None
    for b in pb:b.matrix_basis=Matrix.Identity(4)
    bpy.context.view_layer.update()
reset()
r.animation_data.action=bpy.data.actions['Kairos | check the fishing rod'];s.frame_set(1)
base={b.name:b.matrix_basis.copy() for b in pb}
ref_hand=pb['Hand.R'].matrix.copy();ref_rod=pb['Fishing rod'].matrix.copy()
attachment=ref_hand.inverted()@ref_rod
ref_dir=(pb['Fishing rod'].tail-pb['Fishing rod'].head).normalized()
def rotate_bone(b,frm,to):
    pos=b.head.copy()
    b.matrix=Matrix.Translation(pos)@frm.normalized().rotation_difference(to.normalized()).to_matrix().to_4x4()@Matrix.Translation(-pos)@b.matrix
    bpy.context.view_layer.update()
def arm(side,wrist,pole):
    a,b,hand=[pb[n+'.'+side] for n in ['Arm','Fore','Hand']]
    elbow,end,_,_=two_bone(a.head,wrist,Vector(pole),(b.head-a.head).length,(hand.head-b.head).length)
    rotate_bone(a,b.head-a.head,elbow-a.head)
    rotate_bone(b,hand.head-b.head,end-b.head)
def hand_world(side,rot):
    hand=pb['Hand.'+side];m=rot.to_matrix().to_4x4();m.translation=hand.head.copy();hand.matrix=m;bpy.context.view_layer.update()
# Wrist/rod direction/thorax twist/head pitch; the endpoint of a cast is the first waiting pose.
wait=((-0.22,-.35,1.18),(-.31,-.82,.48),-4,-5)
load=((-0.32,-.13,1.48),(-.46,.32,.83),-15,-11)
release=((-0.29,-.42,1.38),(-.47,-.86,.19),9,2)
specs={
'chr_fish_cast':[(1,wait),(7,((-0.26,-.28,1.28),(-.46,-.18,.87),-9,-8)),(13,load),(17,release),(22,((-0.25,-.40,1.24),(-.35,-.91,.21),4,-1)),(31,wait)],
'chr_fish_wait':[(1,wait),(16,((-0.219,-.357,1.19),(-.31,-.80,.51),-3,-6)),(32,((-0.222,-.35,1.175),(-.30,-.82,.47),-4,-4)),(46,((-0.22,-.355,1.18),(-.33,-.82,.47),-5,-5)),(61,wait)],
'chr_fish_reel':[(1,wait),(8,((-0.23,-.33,1.27),(-.35,-.64,.68),-8,-5)),(17,((-0.245,-.305,1.32),(-.40,-.57,.73),-10,-8)),(26,((-0.24,-.32,1.26),(-.36,-.68,.64),-7,-7)),(37,wait)]}
def sample(keys,fr):
    for (a,early),(b,late) in zip(keys,keys[1:]):
        if a<=fr<=b:
            t=(fr-a)/(b-a);t=t*t*(3-2*t)
            return Vector(early[0]).lerp(Vector(late[0]),t),Vector(early[1]).lerp(Vector(late[1]),t).normalized(),early[2]*(1-t)+late[2]*t,early[3]*(1-t)+late[3]*t
reset()
for name,keys in specs.items():
    a=bpy.data.actions.new(name);a.use_fake_user=True;a.asset_mark();r.animation_data.action=a
    prev={}
    for fr in range(1,keys[-1][0]+1):
        for n,m in base.items():pb[n].matrix_basis=m
        wrist,axis,twist,pitch=sample(keys,fr)
        pb['Chest'].rotation_quaternion=Quaternion((0,1,0),math.radians(twist))
        pb['Head'].rotation_quaternion=Quaternion((1,0,0),math.radians(pitch))@Quaternion((0,1,0),math.radians(-10))
        bpy.context.view_layer.update()
        arm('R',wrist,(-.8,.5,-.65))
        hand_world('R',ref_dir.rotation_difference(axis)@ref_hand.to_quaternion())
        rod=pb['Fishing rod'];rod.matrix=pb['Hand.R'].matrix@attachment;bpy.context.view_layer.update()
        reel=pb['Line reel'];q=rod.matrix.to_quaternion()@rod.bone.matrix_local.to_quaternion().inverted()
        mat=q.to_matrix().to_4x4()@reel.bone.matrix_local
        reel_center=rod.head+axis*.125+q@Vector((.0,-.027,-.003));mat.translation=reel_center
        reel.matrix=mat
        phase=(fr-1)/(keys[-1][0]-1)*4*math.pi if name=='chr_fish_reel' else 0
        # The off hand works the outboard side of the drum.
        left=reel_center+q@Vector((.088,.026*math.sin(phase),.026*math.cos(phase)))
        arm('L',left,(.8,.12,-.75))
        pb['sw_Tassel'].rotation_quaternion=Quaternion((1,0,0),math.radians(twist*.28))
        for b in pb:
            if b.name.startswith('Socket_'):continue
            b.rotation_mode='QUATERNION';rot=b.rotation_quaternion.copy()
            if b.name in prev:rot.make_compatible(prev[b.name])
            b.rotation_quaternion=rot;prev[b.name]=rot
            b.keyframe_insert(data_path='rotation_quaternion',frame=fr,group=b.name)
            if b.name in ('Root','Hips','Fishing rod','Line reel'):b.keyframe_insert(data_path='location',frame=fr,group=b.name)
    a['loop']=name=='chr_fish_wait';a['root_motion']=False
    if name=='chr_fish_cast':a.pose_markers.new('Release line').frame=17
    elif name=='chr_fish_reel':a.pose_markers.new('Retrieve').frame=17
# Give every existing body clip a deterministic stowed reel state.
for a in bpy.data.actions:
    if a.name.startswith('chr_') and a.name not in specs:
        r.animation_data.action=a
        reel=pb['Line reel'];reel.matrix_basis=Matrix.Identity(4)
        for prop in ('location','rotation_quaternion'):reel.keyframe_insert(data_path=prop,frame=1,group=reel.name)
r.animation_data.action=bpy.data.actions['chr_fish_cast'];s.frame_start=1;s.frame_end=31;s.frame_set(1)
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
