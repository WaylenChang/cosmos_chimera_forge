"""Original long weapons. Source joints drive the body before any grip constraints."""
from sources import *
from poles_f import (interpolate, mount, vector, passage, carry, finish, palm, landing,
                     unwind, reroute, joint_continuity, solve_pose, support_fit, fit, ground,
                     constant, endpoint, combine, rawpoints, connect, put, template, REV)
from poles_d import reference
from poles_f_arm import plant_turn
REV.update(O=19,G=20)
CLIPS.update(pushG='perfect_block',jabG='atk_unarmed_fist_front',powerG='sup_self',
             burstG='command_overload',stepG='dodge_miss_r',shiftG='dodge_miss_l',harvestG='gather_herb',
             sprintG='sprint')
UP=[2,3,4,11,12,13,14,34,35,36,37]
BODY_G=[1,2,3,4,7,8,30,31,12,13,35,36]
NEW={'takeGuard':(0,47),'takeJump':(20,29),'takeSweep':(4,8),'nio40':(14,24)}
@lru_cache(None)
def observation(key):
    if key in ('high65','ready65'):
        raw=np.load(ER/'refn65-study.npz')
        a,b=(49,55) if key=='high65' else (57,71)
        assert sha(ROOT/'.local/pose-lab/refn65.mp4')==str(raw['sha'])
        ids=np.arange(a,b+1)
        ok=((raw['mask'][ids]>>11)&63)==63
        assert ok[0] and ok[-1] and ok.sum()>=len(ids)-1
        times=raw['times'][ids]
        data=raw['xyz'][ids].copy()
        for j in range(11,17):
            for axis in range(3):data[:,j,axis]=np.interp(times,times[ok],data[ok,j,axis])
        return data*[-1.53,-1.53,1.53],dict(clip='refn65',interval=key,frameRange=[a,b],
            seconds=times[[0,-1]].tolist(),sha256=str(raw['sha']),model='RTMW3D-x',
            visibleArmFrames=[ids[ok].tolist()]*6,channels='shoulder-relative wrist midpoint and elbow guide, depth estimated',
            license='Local review only. No redistribution of survey or film.')
    if key not in NEW:return measured(key)
    raw=np.load(G/(key+'-study.npz'));a,b=NEW[key]
    assert sha(ROOT/'.local/pose-lab'/(key+'.mp4'))==str(raw['sha'])
    index=np.arange(a,b+1)
    assert (((raw['mask'][index]>>11)&63)==63).all()
    # Front view of the staff mat and a rear view of the spear drill.
    xyz=raw['xyz'][index]*([1.53,-1.53,-1.53] if key in ['takeGuard','takeJump'] else [-1.53,-1.53,1.53])
    return xyz,dict(clip=key,frameRange=[a,b],seconds=raw['times'][[a,b]].tolist(),sha256=str(raw['sha']),
        model='RTMW3D-x',visibleArmFrames=[index.tolist()]*6,channels='shoulder-relative wrist midpoint and elbow guide, depth estimated',
        license='Local review only. No redistribution of survey or film.')
def motion_input(w,e):
    k=e['route'];f=w.family;staff=f=='staff';reap=f=='scythe';flag=f=='banner';long=not (staff or reap)
    n=e['frames'];t=np.arange(n);u=t/(n-1)
    hit=e['event'].get('tick',0);v=t-hit
    loop='whirlwind' in k;roll='roll' in k;jump='jump' in k
    sweep='sweep' in k;side=-1 if k.endswith(('_left','_l')) else 1
    guard=k.startswith('def_') or k=='wpn_block'
    base='rest' if long else 'guard'
    z=u
    if hit and not loop:
        base='stab' if long else 'combo' if staff else 'guard'
        mark={'stab':.335,'combo':.397,'guard':.45}[base]
        z=np.interp(t,[max(0,hit-86),hit,min(hit+94,n-1)],[0,mark,1])
    elif not hit:
        if k.startswith('adv_roll'):base='roll';z=np.interp(t,[25,151,187],[0,.77,1])
        elif k.startswith('adv_jump'):base='leap';z=np.interp(t,[94,171,207],[0,.696,1])
        elif k.startswith('hit'):base='hit';z=np.interp(t,[24,99],[0,1])
        elif k in ('adv_walk','adv_crouch','adv_sneak'):base=k[4:]
        elif k=='adv_run':base='run' if long else 'sprintG';z=3*u%1
        elif guard:
            base='block' if long else 'brace'
            if k=='def_guard':z=.514+.04*np.sin(u*2*np.pi)
    mirror=base in ('stab','combo','run') or k.endswith('_right')
    h,q,p=evaluate_source(base,z,mirror);h[:,1]+=.83
    records=[dict(**tracks(base)[2],key=base,mirrored=mirror,weight='base',clock=(z*tracks(base)[2]['seconds']).round(6).tolist())]
    def layer(key,z,weight,nodes=UP,flip=False):
        nodes=list(nodes);weight=np.broadcast_to(weight,(n,))
        z=np.clip(z,0,1)
        if key in AD:
            shift,a,rot=sample_ad(key,z);metadata=decode(key)[2];flip=True
            b=np.stack([rot[j] for j in nodes],axis=1)
            if 1 in nodes:h[:]+=shift*weight[:,None]*.35
        else:
            _,b,a=evaluate_source(key,z,flip);b=b[:,nodes];metadata=dict(**tracks(key)[2],key=key)
        q[:,nodes]=passage(q[:,nodes],b,weight)
        p[:,nodes]=mix(p[:,nodes],a[:,nodes],weight)
        records.append(dict(**metadata,mirrored=flip,nodes=nodes,weight=weight.round(6).tolist(),
                            clock=(z*metadata['seconds']).round(6).tolist()))
    if not hit:
        if long:
            name=('flagJog' if k=='adv_run' else 'flagIdle') if flag else 'pikeWalk' if k=='adv_walk' else 'pikeIdle'
            layer(name,u,.10 if roll else .29 if flag else .32,[2,3,4] if flag else [2,3,4,12,13,35,36])
            if k=='adv_run' and flag:layer(name,u,.21,[7,8,30,31])
        elif not roll:
            layer('pushG' if guard else 'guard' if staff else 'coil',.24+.19*u,.33 if guard else .24,UP,staff)
        if k in ('def_parry','hit_side'):layer('stepG' if flag or reap else 'shiftG',u,.53*np.sin(np.pi*u)**2,range(1,11))
        if roll:
            angle={'adv_roll':90,'adv_roll_right':-90,'adv_roll_backward':180,'adv_roll_forward':0}[k]
            r=spin(0,angle*window(t,1,37,141,193),0)
            q[:,1:]=r[:,None]@q[:,1:];p=mul(r[:,None],p)
            d=(h[:,2]-h[0,2])/max(.01,h[-1,2]-h[0,2])
            h[:,[0,2]]=(d[:,None]*mul(spin(0,angle,0),[0,0,2.12]))[:,[0,2]]
        if jump:h+=quint((t-78)/115)[:,None]*{'adv_jump_left':[.64,0,0],'adv_jump_right':[-.64,0,0],'adv_jump_backward':[0,0,-.66],'adv_jump':[0,0,.87]}[k]
        if k in ('adv_run','adv_walk','adv_sneak'):h[:,2]+=u*{'adv_run':4.48,'adv_walk':1.16,'adv_sneak':.66}[k]
    elif long:
        pick=3 if 'rise' in k or k.endswith(('_left','_l')) else 2 if jump or flag or k.endswith('_right') else 1
        peak=[0,.309,.675,.675][pick]
        track=np.interp(v,[-74,0,63],[0,peak,1])
        weight=(.36 if sweep else .53 if flag else .63)*bell(v,-78,-6,66)
        layer('pike'+str(pick),track,weight,BODY_G)
        if flag:layer('flagIdle',.25+.45*u,.19*bell(v,-77,-42,4),[1,2,3,4])
        if k=='atk_dash':layer('run',np.clip((v+74)/53,0,1),.36*bell(v,-71,-40,-10),UP,True)
    elif staff:
        layer('jabG' if side==1 else 'rightJab',(v+31)/64,.41*bell(v,-40,-4,31),UP,side<0)
        if e['method']=='seal':
            layer('powerG',(v+65)/46,.27*bell(v,-66,-32,0))
            layer('cast',(v+29)/57,.47*bell(v,-39,2,43),[3,4,5,6,34,35,36,37])
            layer('burstG',(v+24)/58,.29*bell(v,-27,4,37),[3,4,34,35,36])
        else:layer('pushG',(v+25)/57,.32*bell(v,-28,5,38),UP,side==1)
    else:
        # Hand harvest is a torso cue only. No bladed donor was available.
        layer('harvestG',.24+.48*u,.14*bell(v,-43,12,52),[2,3])
        layer('hook',(v+46)/72,.49*bell(v,-49,-8,20),UP,side<0)
        layer('coil',.39+.60*(v+18)/56,(.61 if k=='atk_reap' else .42)*bell(v,-22,16,57),UP,side<0)
        layer('shiftG' if side>0 else 'stepG',(v+49)/106,.5*bell(v,-54,3,59),[1,7,8,9,30,31,32])
    if e.get('entry'):
        parent=next(a for a in w.templates.values() if a['id']==e['entry'][0])
        hp,qp,pp,_=motion_input(w,parent)
        stop=e['entry'][2]*4;end=149 if roll else 115 if jump else stop+32
        weight=1-quint((t-stop)/max(1,end-stop))
        j=np.minimum(t,len(hp)-1);h+=hp[min(end,len(hp)-1)]*Z
        q=blend(q,qp[j],weight);p=mix(p,pp[j],weight);h=mix(h,hp[j],weight)
        records.append(dict(entry=parent['route'],weight=weight.round(5).tolist(),key='entry'))
        if roll or jump:
            leg=[1,7,8,9,10,30,31,32,33]
            q[:,leg]=qp[j][:,leg];h=hp[j].copy()
    return h,q,p,records

