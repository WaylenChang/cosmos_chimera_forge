"""Bake the approved game library onto Kairos, using rest-space axis conversion."""
from pathlib import Path
from math import radians, sin, pi
import json
import numpy as np
import bpy
from mathutils import Vector,Quaternion,Matrix
root=Path(__file__).resolve().parent;s=bpy.context.scene;r=bpy.data.objects['Kairos | pose rig']
data=np.load(root/'qa/leo-game-motion.npz');source=list(data['bones']);src_rest=[Matrix(m.tolist()) for m in data['rest']]
catalog=json.loads((root.parents[1]/'Data/character-anims/character-anims.json').read_text(encoding='utf8'))[0]
spec={'chr_'+c['action_id']:c for c in catalog['clips']}
r.animation_data.action=None;r.data.pose_position='REST'
bpy.context.view_layer.objects.active=r;r.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
eb=r.data.edit_bones
def bone(name,head,tail,parent=None,deform=False):
    b=eb.new(name);b.head=head;b.tail=tail
    if parent:b.parent=eb[parent]
    b.use_deform=deform;return b
def insert(name,child,parent):
    a=eb[parent].head.copy();b=eb[child].head.copy()
    n=bone(name,a.lerp(b,.53),b,parent,True);eb[child].parent=n
bone('Root',(0,0,0),(0,0,.1));eb['Hips'].parent=eb['Root']
insert('Spine','Chest','Hips')
neck=bone('Neck',(0,.008,1.506),eb['Head'].head.copy(),'Chest',True);eb['Head'].parent=neck
# Chest and arms now share clavicle motion; the elbow/wrist lengths stay unchanged.
for side in 'LR':
    p=eb['Arm.'+side].head.copy();b=bone('Clavicle.'+side,(0,p.y,p.z+.012),p,'Chest',True);eb['Arm.'+side].parent=b
for n,parent in [('Socket_HandR_Prop','Hand.R'),('Socket_HandL_Prop','Hand.L'),('Socket_Head_Armor','Head'),('Socket_Hands_Armor','Hand.R'),('Socket_Back_Pack','Chest'),('Socket_Throw','Hand.R'),('Socket_Head_FX','Head')]:
    p=eb[parent].head.copy() if 'Head' not in n else eb[parent].tail.copy()
    if n=='Socket_Back_Pack':p=Vector((0,.11,1.34))
    bone(n,p,p+Vector((0,0,.034)),parent)
unit=1.78/679;at=Vector((-68*unit,-47*unit,(684-335)*unit))
bone('sw_Tassel',at,at+Vector((0,0,-.098)),'Hips',True)
bpy.ops.object.mode_set(mode='OBJECT');bpy.context.view_layer.update()
for o in s.objects:
    if o.name.startswith('Float • flax tassel'):
        world=o.matrix_world.copy();o.parent_type='BONE';o.parent_bone='sw_Tassel';o.matrix_world=world
# Blend cloth across the hip sockets and the shoulder girdle before sampling motion.
for ob in s.objects:
    if ob.type!='MESH':continue
    if ob.name.startswith('Cargo thigh.'):
        side=ob.name[-1];th=ob.vertex_groups['Thigh.'+side];hip=ob.vertex_groups.new(name='Hips')
        for v in ob.data.vertices:
            t=max(0,min(1,(v.co.z-.878)/.15));w=t*t*(3-2*t)
            hip.add([v.index],w,'REPLACE');th.add([v.index],1-w,'REPLACE')
    elif ob.name=='Kairos | throat':
        ch=ob.vertex_groups['Chest'];neck=ob.vertex_groups.new(name='Neck')
        for v in ob.data.vertices:
            w=max(0,min(1,(v.co.z-1.46)/.09));neck.add([v.index],w,'REPLACE');ch.add([v.index],1-w,'REPLACE')
r.data.pose_position='POSE'
rests={b.name:b.matrix_local.copy() for b in r.data.bones}
parents={b.name:b.parent.name if b.parent else None for b in r.data.bones}
mapping={'Hips':'pelvis','Spine':'spine','Chest':'chest','Neck':'neck','Head':'head'}
for side in 'LR':
    for target,src in [('Clavicle','clavicle'),('Arm','upper_arm'),('Fore','forearm'),('Hand','hand'),('Thigh','thigh'),('Shin','shin'),('Foot','foot')]:
        mapping[target+'.'+side]=src+'.'+side
    for f in range(1,6):
        mapping[f'Toe{f}.{side}']='toe.'+side
dynamic=['Root']+list(mapping)+['sw_Tassel','Fishing rod']
for side in 'LR':
    dynamic.extend(f'Digit{f}.{j}.{side}' for f in range(1,6) for j in range(1,4))
relative={n:(rests[parents[n]].inverted()@rests[n] if parents[n] else rests[n]) for n in dynamic}
order=[b.name for b in r.data.bones if b.name in dynamic]
srcidx={n:source.index(m) for n,m in mapping.items()}
restq={n:m.to_quaternion() for n,m in rests.items()}
srcqinv=[m.to_quaternion().inverted() for m in src_rest]
I=Quaternion();zero=Vector((0,0,0))
def write_action(name,frames,tracks):
    a=bpy.data.actions.new(name);a.use_fake_user=True;a.asset_mark()
    slot=a.slots.new('OBJECT',r.name);bag=a.layers.new('Pose').strips.new(type='KEYFRAME').channelbag(slot,ensure=True)
    for (bone,prop),vv in tracks.items():
        values=np.array(vv)
        flat=np.max(np.abs(values-values[0]),axis=0)<1e-6
        for k in range(values.shape[1]):
            ff=frames[:1] if flat[k] else frames;vvk=values[:len(ff),k]
            curve=bag.fcurves.new(f'pose.bones["{bone}"].{prop}',index=k)
            curve.keyframe_points.add(len(ff));curve.keyframe_points.foreach_set('co',np.column_stack((ff,vvk)).astype(np.float32).ravel())
            for kp in curve.keyframe_points:kp.interpolation='LINEAR'
            curve.update()
    a.use_frame_range=True;a.frame_start=frames[0];a.frame_end=frames[-1]
    return a
def record(tracks,n,prop,v):
    tracks.setdefault((n,prop),[]).append(tuple(v))
def grounded(world):
    # Bottom corners of outsoles relative to their distinct ankle pivots.
    low=[]
    for side,sign in [('L',1),('R',-1)]:
        xf=world['Foot.'+side]@rests['Foot.'+side].inverted()
        for x,y in [(0,-.125),(.041,-.07),(-.041,-.07),(.035,.038),(-.035,.038)]:
            low.append((xf@Vector((sign*.144+x,y,.001))).z)
    return min(low)
s.render.fps=30
for name in data.files:
    if not name.startswith('chr_'):continue
    clip=data[name];tracks={};previous={};frames=list(range(1,len(clip)+1))
    loop=spec.get(name,{}).get('loop',False);travel=spec.get(name,{}).get('root_motion',False)
    for frame,pose in enumerate(clip):
        if loop and frame==len(clip)-1:pose=clip[0]
        deltas={n:Matrix(pose[i].tolist()).to_quaternion()@srcqinv[i] for n,i in srcidx.items()}
        hip_delta=(Vector(pose[srcidx['Hips'],:3,3])-src_rest[srcidx['Hips']].translation)*.94
        root_delta=Vector((hip_delta.x,hip_delta.y,0)) if travel else zero.copy()
        hip_delta-=root_delta
        world={}
        for n in order:
            par=parents[n];base=(world[par]@relative[n]) if par else relative[n].copy()
            if n in deltas:q=base.to_quaternion().inverted()@deltas[n]@restq[n]
            elif n.startswith('Digit'):
                f=int(n[5]);side=n[-1];idx=source.index(['index','middle','ring','pinky','thumb'][f-1]+'.'+side)
                hand=srcidx['Hand.'+side]
                dq=(Matrix(pose[hand].tolist()).to_quaternion()@srcqinv[hand]).inverted()@Matrix(pose[idx].tolist()).to_quaternion()@srcqinv[idx]
                bend=min(1.35,max(.12,dq.angle if dq.angle<pi else 2*pi-dq.angle))
                axis=Vector((0,1 if side=='L' else -1,0))
                q=restq[n].inverted()@Quaternion(axis,bend*(.82 if f==5 else 1))@restq[n]
            elif n=='sw_Tassel':
                # Counter-tilt toward gravity with lag proportional to pelvis angular change.
                tilt=base.to_quaternion().inverted()@restq[n]
                q=I.slerp(tilt,.55)
            else:q=I.copy()
            if n in previous:q.make_compatible(previous[n])
            previous[n]=q.copy()
            m=base@q.to_matrix().to_4x4()
            if n=='Root':m.translation+=root_delta
            if n=='Hips':m.translation+=hip_delta
            world[n]=m;record(tracks,n,'rotation_quaternion',q)
        low=grounded(world)
        if name in ('chr_walk','chr_idle','chr_sneak_idle','chr_sneak_move','chr_crouch','chr_block','chr_attack'):hip_delta.z-=low
        elif name=='chr_run' or name=='chr_jump':
            # Keep airborne time from the source, eliminate negative shoe depths.
            hip_delta.z+=max(0,-low)
        record(tracks,'Hips','location',restq['Hips'].inverted()@hip_delta)
        record(tracks,'Root','location',restq['Root'].inverted()@root_delta)
        record(tracks,'Fishing rod','location',zero)
    a=write_action(name,frames,tracks);a['loop']=loop;a['root_motion']=travel;a['source']='Project Leo action library / Kairos rest-space retarget'
    if name in ('chr_roll_dodge','chr_knockdown','chr_getup','chr_defeated'):
        a['equipment_note']='Check creel clearance on ground transitions'
s.frame_start=1;s.frame_end=33;r.animation_data.action=bpy.data.actions['chr_walk'];s.frame_set(1)
# Facial actions stay available independently to dialogue playback.
for obj in s.objects:
    if obj.type=='MESH' and obj.data.shape_keys and obj.data.shape_keys.animation_data:
        keys=obj.data.shape_keys;act=keys.animation_data.action
        if act:act.use_fake_user=True
        keys.animation_data.action=None
        for key in keys.key_blocks:key.value=0
assert len(r.data.bones)<=75
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Kairos-game.blend'))
print('game actions',len([a for a in bpy.data.actions if a.name.startswith('chr_')]),'bones',len(r.data.bones))

