"""Bake level support feet in armature space. Airborne and ground-roll clips keep their original movement."""
from mathutils import Matrix,Quaternion,Vector
from math import radians,sqrt
floor_z=0
stances={'idle','talk_idle','talk_gesture','block','sneak_idle','crouch','backpack_open','command_point','command_recall','command_attack','item_use_self','item_use_other','field_deploy','summon','recall','victory','fish_cast','fish_reel','fish_wait'}
gaits={'walk','run','sneak_move','jump','throw_cube','throw_card','throw_bead','attack','hit_react'}
stances.update({'pet_xs','pet_s','pet_m','pet_l','pet_xl'})
ground={side:p['Foot.'+side].bone.head_local.z-.4*u for side in 'LR'}
def aligned(old,start,end):
    return (start.normalized().rotation_difference(end.normalized())@old).normalized()
def key_values(a,keys):
    bag=a.layers[0].strips[0].channelbags[0]
    for (name,prop),samples in keys.items():
        path=p[name].path_from_id(prop)
        for j in range(len(samples[0][1])):
            fc=bag.fcurves.find(path,index=j)
            if fc is None:fc=bag.fcurves.new(path,index=j)
            kp=fc.keyframe_points;kp.clear();kp.add(len(samples));kp.foreach_set('co',np.array([(fr,val[j]) for fr,val in samples],'f').ravel())
            for k in kp:k.interpolation='LINEAR'
            fc.update()
for a in list(bpy.data.actions):
    label=a.name.removeprefix('chr_')
    if a.name=='Kairos | check the fishing rod':label='fish_check'
    fixed=label in stances or label=='fish_check'
    if not fixed and label not in gaits:continue
    r.animation_data.action=a;keys={};prior={};anchor_xy={}
    def record(name,prop,v):
        if isinstance(v,Quaternion):
            if name in prior:v.make_compatible(prior[name])
            prior[name]=v.copy()
        keys.setdefault((name,prop),[]).append((fr,tuple(v)))
    for fr in range(int(a.frame_range[0]),int(a.frame_range[1])+1):
        s.frame_set(fr);hips=p['Hips'];targets={};rotations={};lower=0
        for sg,side in [(1,'L'),(-1,'R')]:
            th,sh,ft=[p[n+'.'+side] for n in ('Thigh','Shin','Foot')]
            ap=ft.head.copy();base=ft.bone.matrix_local.to_quaternion();delta=ft.matrix.to_quaternion()@base.inverted()
            if fixed:
                if side not in anchor_xy:
                    center=hips.head
                    anchor_xy[side]=(center.x+sg*(.164 if label.startswith('fish') else .141),center.y+sg*(.053 if label.startswith('fish') else .027))
                targets[side]=Vector((*anchor_xy[side],ground[side]))
                rotations[side]=Quaternion((0,0,1),radians(7*sg))@base
                hip=th.head;dst=targets[side];length=(sh.head-hip).length+(ft.head-sh.head).length-.008
                lower=max(lower,hip.z-dst.z-sqrt(max(.01,length**2-(hip.x-dst.x)**2-(hip.y-dst.y)**2)))
            else:
                # Remove lateral ankle roll. Retain fore/aft heel strike and toe-off during swing.
                fore=delta@Vector((0,-1,0));yaw=math.atan2(fore.x,-fore.y);pitch=math.asin(max(-1,min(1,fore.z)))
                sole=(ft.matrix@ft.bone.matrix_local.inverted())
                rest=ft.bone.head_local;low=min((sole@Vector((rest.x+dx,yy,.4*u))).z for dx in (-.032,.032) for yy in (-.135,.045))
                contact=float(1-smooth(.004,.042,low))
                yaw=max(-.46,min(.46,yaw))
                rot=Quaternion((0,0,1),yaw)@Quaternion((1,0,0),-pitch*(1-contact))
                rotations[side]=rot@base
                nz=min((rot@(Vector((rest.x+dx,yy,.4*u))-rest)).z for dx in (-.032,.032) for yy in (-.135,.045))
                targets[side]=Vector((ap.x,ap.y,max(0,low)-nz))
        offset=Vector((0,0,-max(0,lower)));hipq=hips.parent.matrix.to_quaternion()@hips.parent.bone.matrix_local.to_quaternion().inverted()@hips.bone.matrix_local.to_quaternion()
        if fixed:record('Hips','location',hips.location+hipq.inverted()@offset)
        for side in 'LR':
            th,sh,ft=[p[n+'.'+side] for n in ('Thigh','Shin','Foot')];hip=th.head+offset;k0=sh.head+offset;a0=ft.head+offset
            hip_to_knee=k0-hip;knee_to_ankle=a0-k0;l1=hip_to_knee.length;l2=knee_to_ankle.length
            dst=targets[side];vec=(dst-hip).normalized();ln=min((dst-hip).length,l1+l2-.00001)
            mid=(l1*l1-l2*l2+ln*ln)/(2*ln)
            pole=(k0-hip)-vec*vec.dot(k0-hip)
            if fixed or pole.length<.005:
                fwd=Vector((.09 if side=='L' else -.09,-1,0));pole=fwd-vec*vec.dot(fwd)
            newk=hip+mid*vec+sqrt(max(0,l1*l1-mid*mid))*pole.normalized()
            tq=aligned(th.matrix.to_quaternion(),hip_to_knee,newk-hip);sq=aligned(sh.matrix.to_quaternion(),knee_to_ankle,dst-newk)
            par=th.parent.matrix.to_quaternion()
            for b,new in ((th,tq),(sh,sq),(ft,rotations[side])):
                local=b.parent.bone.matrix_local.to_quaternion().inverted()@b.bone.matrix_local.to_quaternion()
                record(b.name,'rotation_quaternion',(local.inverted()@par.inverted()@new).normalized());par=new
    key_values(a,keys)

