"""Build only the H siblings, preserving each bank's own family, rig and source motion."""
from inertia import *
from poles_f_arm import reroute
from poles_e import joint_continuity
from poles_d import write_event

def rephase(w,x,e,locks):
    # Invert energy-weighted travel rather than linearly blending poses.
    # This shares the same source time for both hands, legs, hips and head.
    n=size(x);t=np.arange(n,dtype=float);v=np.diff(w.tip(x),axis=0)*120
    p,lever,I=load_scale(w,x)
    angular=omega(x[3])
    rotational=.5*(I[:-1]+I[1:])*np.sum(angular**2,axis=1)
    linear=w.settings['mass']*np.sum((np.diff(p+lever,axis=0)*120)**2,axis=1)
    work=np.sqrt((rotational+linear)/w.settings['mass']+.2*dot(v,v)+.14)
    if e.get('combo'):
        # Borrow time from the old plateau in the centre while leaving the
        # first and last two source samples and their velocities untouched.
        span=quint(np.minimum(t-1,t[::-1]-1)/8.)
        amount=.57
    else:
        span=quint(np.minimum(t-1,t[::-1]-1)/7.)
        amount=.72
    for j in locks:span*=quint((abs(t-j)-1)/5.)
    density=np.r_[0.,np.cumsum(work)]
    sigma=5.8 if w.spin or w.sword else 4.5
    avg=smooth(density,sigma,mode='reflect')
    if e.get('route')==START and w.family=='staff':
        # Extend the bending path through the last nine frames of the
        # old take. Its last sharp turn was crowded into five samples.
        span[-27:]=quint((n-1-t[-27:])/1.5)
        span[-1]=0
        avg[-30:]=mix(avg[-30:],np.linspace(density[-30],density[-1],30),quint(np.arange(30)/12))
        amount=.95
    target=density+amount*span*(avg-density)
    timing=np.interp(target,density,t)
    # Limit changes in local tempo near protected cuts.
    for _ in range(3):
        for i in range(1,n):
            if span[i]>0:timing[i]=max(timing[i],timing[i-1]+.20)
        for i in range(n-2,-1,-1):
            if span[i]>0:timing[i]=min(timing[i],timing[i+1]-.20)
    if max(abs(timing-t))<.025:return x
    if np.min(np.diff(timing))<.1:return x
    y=sample7(x,timing)
    preserve_grip(w,x,y,timing)
    if quality(w,y)>=quality(w,x) or w.floor(y).min()<min(.001,w.floor(x).min()-.00005):return x
    if skin_floor(y[1],points(y)).min()<min(-.0005,skin_floor(x[1],points(x)).min()-.00015):return x
    hits=collisions(w,y)
    if hits:
        prev=collisions(w,x)
        if any(not val.issubset(prev.get(k,set())) for k,val in hits.items()):return x
    if 'guideOpen' in e:
        old=opening(e);held=np.interp(timing,t,old)
        e['guideOpen']=held.tolist()
    e['sourceTicksH']=timing.round(6).tolist()
    return y

def combine_phases(w,shots):
    stages=[START,LOOP,LOOP,FINISH]
    k=w.roles[WH];e=w.entries[k]
    pieces=[];shift=np.zeros(3);phaseList=[];beats=[];ops=[]
    ix=0
    for i,r in enumerate(stages):
        src=w.templates[r];y=shots[w.roles[r]];n=size(y)
        ends=slice(None,None if i==3 else -1)
        pieces.append(move(part(y,ends),shift))
        ops.append(opening(src)[ends])
        beats.extend(ix+j for j in src.get('beats',[src['event']['tick']]))
        phaseList.append([r,ix,ix+n-1])
        shift+=np.array(src['delta']);ix+=n-1
    x=cat(*pieces);assert size(x)==e['frames']
    e.update(delta=shift.tolist(),travel=float(shift[2]),phases=phaseList)
    if e.get('beats'):e.update(beats=beats)
    if any(o.max()>0 for o in ops):e['guideOpen']=np.concatenate(ops).tolist()
    e['phaseOffsetsH']=[p[1] for p in phaseList]
    shots[k]=x

def store(doc,w,k,x,e):
    h,q,o,m=x
    e.update(hips=h.tolist(),revision=21,frames=len(h),duration=(len(h)-1)/120)
    ev=e['event']
    if ev:
        side=ev.get('face',1)
        tip=w.tip(x,side);j=ev['tick']
        ev.update(trajectory=tip.tolist(),reach=float(tip[j,2]),times=(np.arange(len(h))/120).tolist(),at=j/120)
        local={'sword':[0,.225,0],'scythe':[0,1.37,.118],'staff':[0,.90,0],'axe':[0,.4,0],'hammer':[0,.4,0]}.get(w.family,[0,1,0])
        ev['base']=(o+mul(m,local)).tolist()
        if 'palm' in ev:
            p=points(x)
            ev.update(palm=p[:,37].tolist(),arcRoot=(o+mul(m,[0,1.455,.12] if w.family=='scythe' else [0,1.,0])).tolist())
            if 'palmAxis' in ev:ev['palmAxis']=unit(p[:,37]-p[:,36]).tolist()
    items={};emit(items,w.key,o,m)
    doc.take(k,np.arange(len(h))/120,(points(x),q),items,e)

def elbow_pass(w,x,e):
    if not w.spin:return x
    n=size(x);t=np.arange(n);fade=quint((np.minimum(t,t[::-1])-1)/6)
    y=copy7(x)
    # Re-route an unnecessary revolution. The right sweep needs a longer
    # turn instead, because its alternate bend crosses the hammer handle.
    if w.family=='hammer' and e.get('combo') and e['attack']==w.roles[FINISH] and e['target']==w.roles['atk_sweep_r']:
        p=points(y)
        u=unit(p[:,14]-p[:,12]);bend=unit(np.cross(u,np.cross(p[:,13]-p[:,12],u)))
        prev=mul(aim(u[:-1],u[1:]),bend[:-1])
        phi=np.r_[0.,np.cumsum(np.arctan2(dot(u[1:],np.cross(prev,bend[1:])),dot(prev,bend[1:])))]
        turn=(smooth(phi,5.6)-phi)*quint((np.minimum(t,t[::-1])-1)/10)
        v=R.from_rotvec(u*turn[:,None]).as_matrix()
        for j in [12,13]:y[1][:,j]=aim(y[1][:,j,:,0],mul(v,y[1][:,j,:,0]))@y[1][:,j]
    else:
        reroute(y)
        joint_continuity(y,fade)
    for d,b in zip(y,x):d[:2]=b[:2];d[-2:]=b[-2:]
    if abs(y[1]-x[1]).max()<.00001:return x
    # The rear elbow can unwind even when changing the opposite forearm
    # would add shaft contact. The two solves share an unchanged handle.
    if w.family=='hammer' and e['route']=='atk_roll_backward':
        y[1][:,12:14]=x[1][:,12:14]
    hits=collisions(w,y)
    if hits:
        old=collisions(w,x)
        if any(len(val)>len(old.get(k,set())) for k,val in hits.items()):return x
    return y

def build(stem):
    w=config(stem)
    doc=Asset();doc.add_prop(w.prop);doc.doc['asset']['extras']=w.tags
    controls={k:read(w,k)[0] for k in w.roles.values()}
    shots={};w.rate=port_rate(w,controls[w.roles[LOOP]])
    locks=defaultdict(set)
    # Protect the actual shared branch samples. The compact whole attack
    # must enter via its first movement and leave via the last stroke.
    whole,start,finish=[w.roles[r] for r in (WH,START,FINISH)]
    for k,e in w.entries.items():
        if e.get('combo'):
            a,b=e['attack'],e['target']
            if a==whole or b==whole:continue
            if w.light:
                if b==start:e['resume']=37 if w.family=='staff' else 35
                if b==start and w.family=='staff' and w.entries[a]['route'] in ('atk_sweep','atk_dash'):
                    e['depart']+=5
                if a==finish:e['depart']=w.entries[finish]['beats'][-1]+11
            locks[a].add(e['depart']);locks[b].add(e['resume'])
        elif e.get('entry'):
            parent,off,length=e['entry'];locks[w.byid[parent]].add(4*(off+length))
    for r,k in w.roles.items():
        if k==whole:continue
        e=w.entries[k];x=controls[k]
        for j in e.get('beats',[]):locks[k].add(j)
        if e['event']:locks[k].add(e['event']['tick'])
        if e.get('entry'):locks[k].add(e['entry'][2]*4)
        y=x
        if not e.get('entry') or r.startswith('atk_'):
            y=rephase(w,x,e,locks[k])
        y=seam(w,y,e)
        protected=locks[k].copy()
        if (w.spin or w.sword) and r==FINISH:
            protected.discard(e['event']['tick'])
        y=polish_arc(w,y,e,protected)
        if w.sword and e.get('entry'):
            # R10 has a distinct load-bearing leg solve per branch. Its
            # source entry is a reference clock and can have a root offset.
            # Retain that entry and continue from its own velocity.
            n=e['entry'][2]*4+1
            y=cat(part(x,slice(0,n)),part(y,slice(n,None)))
        shots[k]=elbow_pass(w,y,e)
        if w.light and r in (START,LOOP,FINISH):
            e['label']=('法杖' if w.family=='staff' else '鐮刀')+'・狂野亂舞'+{START:'起勢',LOOP:'循環',FINISH:'終擊'}[r]
    for r,k in w.roles.items():
        e=w.entries[k]
        if not w.sword and e.get('entry'):
            id,off,length=e['entry'];n=length*4+1
            for dst,src in zip(shots[k],shots[w.byid[id]]):dst[:n]=src[4*off:4*off+n]
    combine_phases(w,shots)
    for k in w.roles.values():store(doc,w,k,shots[k],w.entries[k])
    print(stem,'public',len(shots),'spin',w.rate,flush=True)
    roles={k:r for r,k in w.roles.items()}
    nodes={r:shots[k] for k,r in roles.items()}
    raw={r:(*nodes[r],grips(nodes[r],w)[:,:,1],opening(w.templates[r])) for r in nodes}
    alias={}
    def bake(k):
        if k in alias:return alias[k]
        e=w.entries[k];x,old=read(w,k)
        if e.get('combo'):
            a,b=e['attack'],e['target']
            if whole in (a,b):
                src=w.links[finish if a==whole else a][start if b==whole else b]
                ref=w.entries[src];x=copy7(bake(src))
                delta=np.zeros(3);depart=ref['depart']
                if a==whole:
                    depart+=w.entries[whole]['phases'][-1][1]
                    delta=shots[whole][0][depart]-shots[finish][0][ref['depart']]
                    x=move(x,delta)
                e.update(depart=depart,resume=ref['resume'],phaseLink=src,delta=(np.array(ref['delta'])+delta).tolist())
                e.pop('sourceTicksH',None)
                e.pop('guideOpen',None)
                if 'guideOpen' in ref:e['guideOpen']=ref['guideOpen']
                if 'sourceTicksH' in ref:e['sourceTicksH']=ref['sourceTicksH']
                e.update(frames=size(x),duration=(size(x)-1)/120,travel=e['delta'][2])
                return x
            if w.light and (b==start or a==finish):
                # Re-solve a moving two-foot transfer for the new release
                # and pre-roll times. Never jump to the old impact pose.
                e['frames']=max(68,e['frames'])
                x,op=connect(w,e,nodes,raw,roles)
                wrists(x)
                x=transfer(w,w.parts,k,x,op)
                shift=e.pop('_shift');e.update(delta=shift,travel=shift[2])
                e.pop('guideOpen',None)
                if op.max()>0:e['guideOpen']=op.tolist()
            else:
                i=e['depart'];j=e['resume']
                for dst,v,u in zip(x,shots[a],move(shots[b],e['delta'])):
                    dst[:2]=v[i:i+2];dst[-2:]=u[j-1:j+1]
        else:x=seam(w,x,e)
        x=rephase(w,x,e,[])
        x=elbow_pass(w,polish_arc(w,x,e,[]),e)
        if e.get('combo') and (e['target']==start or e['attack']==finish):alias[k]=x
        return x
    for i,(k,e) in enumerate(w.entries.items()):
        if not e.get('transition'):continue
        x=bake(k);store(doc,w,k,x,e)
        if i%55==0:print(stem,i,k,flush=True)
    dest=path(stem,'H')
    if dest.exists():
        save=ROOT_H/(sha(dest)[:16]+'-'+dest.name)
        if not save.exists():save.write_bytes(dest.read_bytes())
    w.save(doc,'H') if not w.sword else save_sword(doc,dest)
def save_sword(doc,dest):
    tmp=dest.with_suffix('.partial');doc.save(tmp);tmp.replace(dest)
    print('Saved',dest.name,sha(dest),flush=True)
if __name__=='__main__':build(sys.argv[1])

