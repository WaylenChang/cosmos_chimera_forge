"""Seat floor transitions using deformed contact surfaces and audit the fishing grip."""
from pathlib import Path
import json
import bpy
import numpy as np
from mathutils import Vector
d=Path(bpy.data.filepath).parent
s=bpy.context.scene
rig=bpy.data.objects['Kairos | pose rig']
bones=rig.pose.bones
dg=bpy.context.evaluated_depsgraph_get()
out={}
soles=[o for o in s.objects if o.name.startswith(('Deck outsole','Deck | chevron tread'))]
probes=soles+[o for o in s.objects if o.name.startswith(('Rod | tip','Creel • bound hoop','Forearm and hand','Kairos | head','Deck boot','Cargo thigh','Knee and gathered')) and o.visible_get()]
def bottom(o):
    e=o.evaluated_get(dg)
    if e.type=='CURVE':
        return min((e.matrix_world@Vector(v)).z for v in e.bound_box)
    v=e.data.vertices
    xyz=np.empty(len(v)*3,np.float32)
    v.foreach_get('co',xyz)
    return float((xyz.reshape(-1,3)@np.array(e.matrix_world[2][:3])+e.matrix_world[2][3]).min())
# Convert hoops once to avoid evaluating their axis-aligned bounding boxes as a contact mesh.
hoops=[o for o in probes if o.type=='CURVE']
def min_z():
    vals=[bottom(o) for o in probes if o.type!='CURVE']
    for o in hoops:
        e=o.evaluated_get(dg);m=e.matrix_world
        for spline in e.data.splines:
            vals.extend((m@Vector(v.co[:3])).z-e.data.bevel_depth for v in spline.points)
    return min(vals)
for name in ('chr_knockdown','chr_getup','chr_defeated','chr_roll_dodge','chr_walk','chr_run','chr_jump','chr_crouch','chr_block','chr_attack'):
    a=bpy.data.actions[name];rig.animation_data.action=a
    ranges=[];adjust=[]
    for fr in range(1,int(a.frame_range[1])+1):
        s.frame_set(fr)
        z=min_z()
        ranges.append(z)
        # Preserve intentional air time. Lift only interpenetrating frames.
        amount=max(0,-z)
        if amount>0.0001:
            h=bones['Hips'];p=h.location.copy()+h.bone.matrix_local.to_quaternion().inverted()@Vector((0,0,amount))
            adjust.append((fr,p))
    for fr,p in adjust:
        h=bones['Hips'];h.location=p;h.keyframe_insert(data_path='location',frame=fr,group='Hips')
    out[name]={'before_min_m':round(min(ranges),4),'peak_correction_m':round(max(0,-min(ranges)),4)}
    for fr,p in adjust:
        s.frame_set(fr)
        assert min_z()>-.001,(name,fr,min_z())
prev=None
for name in ('chr_fish_cast','chr_fish_wait','chr_fish_reel'):
    a=bpy.data.actions[name];rig.animation_data.action=a
    delta=[];start=None
    for fr in range(1,int(a.frame_range[1])+1):
        s.frame_set(fr)
        grip=bones['Hand.R'].matrix.inverted()@bones['Fishing rod'].matrix
        if fr==1:
            init=grip.copy();start=[b.matrix.copy() for b in bones]
            if prev:assert max(np.max(np.abs(np.array(m)-np.array(n))) for m,n in zip(start,prev))<.0001
        delta.append(np.max(np.abs(np.array(grip)-np.array(init))))
    prev=[b.matrix.copy() for b in bones]
    assert max(delta)<.0001
    out[name]={'frames':fr,'max_relative_grip_matrix_error':float(max(delta))}
out['bones']=len(bones);out['actions']=sorted(a.name for a in bpy.data.actions if a.name.startswith('chr_'))
assert len(out['actions'])==37 and len(bones)<=75
(d/'qa'/'game-audit.json').write_text(json.dumps(out,indent=2),encoding='utf8')
rig.animation_data.action=bpy.data.actions['chr_fish_cast'];s.frame_set(1)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
