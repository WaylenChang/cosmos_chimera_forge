"""Independent G branch assembly. The clip and entry contract is shared with the room."""
from polish import *
from palm_g import stabilize,tuck_time,transfer
def public(w,quality):
    shots={};refs={};raw={};ports={}
    for k,e in w.templates.items():
        c,plans,capture=author(w,e)
        n=size(c);t=np.arange(n)
        # Show the time-mapped performance before the prop solve, including
        # each source's own hand, hip and lower-body directions.
        if 'whirlwind' not in k:carry(w,k,e,c)
        shape(w,k,e,c,quality)
        frame=rawpoints(c)
        if quality:polish(w,k,c,e)
        raw[k]=c;refs[k]=dict(tracks=plans,video=capture,rig=frame)
    for port,k in PORTS.items():
        c=raw[k]
        ports[port]=constant(c,0,1)
        ports[port][0][0,[0,2]]=0
        ports[port][5][:]=0.
    for k,e in w.templates.items():
        c=raw[k];n=size(c);t=np.arange(n)
        e['motion']=refs[k]
        e['source']=' + '.join(sorted({r['pack'] for r in refs[k]['tracks'] if 'pack' in r})) + (' + RTMW3D' if refs[k]['video'] else '')
        e['donors']=[a['name'] for a in refs[k]['tracks'] if 'name' in a]
        entry=e.get('entry')
        start=e['start'];end=e['end']
        a=ports[start];b=ports[end]
        h,q,mid,m,st,op=c
        delta=(h[-1]-h[0])*Z
        if k.startswith('adv_') and k not in ('adv_walk','adv_sneak','adv_run') and 'roll' not in k and 'jump' not in k:delta*=0
        if k.startswith('atk_whirlwind'):delta*=0
        if k.startswith('def') or k.startswith('wpn') or k.startswith('hit'):delta*=0
        h[:]-=h[0]*Z
        hit=e['event'].get('tick',n//2)
        width=11 if k in ('adv_run','adv_walk','adv_sneak') else 28
        if k=='atk_whirlwind_loop':width=11
        if entry:
            parent=next(id for id,r in w.templates.items() if r['id']==entry[0])
            stop=entry[2]*4
            y=tuple(v[np.minimum(t,len(v)-1)] for v in raw[parent])
            length=60 if 'roll' in k else 30
            if 'roll' in k:
                # Finish the actual tuck before leading with either shoulder.
                start=min(134,hit-38)
                duration=42
                if hasattr(w,'landing') and w.family=='scythe' and k=='atk_roll_backward':
                    start,duration=151,64
                uu=quint((t-start)/min(duration,hit-5-start))
                c=tuple((passage if j in (1,3) else mix)(base,target,uu) for j,(base,target) in enumerate(zip(y,c)))
            else:c=combine(c,y,1-quint((t-stop)/length))
        else:c=combine(c,endpoint(a,0,n,0),1-quint(t/min(width,hit*.66)))
        c=combine(c,endpoint(b,0,n,delta),1-quint((n-1-t)/min(width,(n-1-hit)*.66)))
        raw[k]=c
    for k,e in w.templates.items():
        c=raw[k];n=size(c)
        x=fit(w,k,c,quality)
        shots[k]=x
    # A common stance is solved once. Protect its FK endpoints exactly.
    for k,e in w.templates.items():
        x=shots[k];delta=(x[0][-1]-x[0][0])*Z
        for port,i,shift in [(e['start'],0,0),(e['end'],-1,delta)]:
            for j,(dst,base) in enumerate(zip(x,shots[PORTS[port]])):
                dst[i]=base[0]+(shift if j in (0,2) else 0)
        if e.get('entry'):
            parent=next(id for id,r in w.templates.items() if r['id']==e['entry'][0])
            id,offset,stop=e['entry'];length=stop*4+1
            if quality:
                # Carry the exact plant through the branch. Solve the lower
                # body residual without changing either weapon hand.
                hold=shots[parent]
                ticks=np.arange(size(x))
                idx=np.minimum(ticks+4*offset,size(hold)-1)
                easeOut=1-quint((ticks-length+1)/(22 if 'roll' not in k else 47))
                shift=(hold[0][idx]-x[0])*easeOut[:,None]
                x[0][:]+=shift;x[2][:]+=shift
                chestBefore=points(x)[:,4].copy()
                for j in (1,7,8,9,10,30,31,32,33):
                    x[1][:,j]=blend(x[1][:,j],hold[1][idx,j],easeOut)
                # The hip rotation also carries the spine origin.
                x[2][:]+=points(x)[:,4]-chestBefore
                if hasattr(w,'landing'):x=w.landing(w,k,x)
                x=adjust_floor(x)
                shots[k]=x
            for dst,base in zip(x,shots[parent]):dst[:length]=base[4*offset:4*offset+length]
        if k in PORTS.values():assert not raw[k][5][0]
    if quality and hasattr(w,'reroute'):
        for shot in shots.values():w.reroute(shot)
    finalize(w,shots,raw,quality)
    return shots,raw

def support_pass(z,begin):
    # Preserve the entry and end transforms. Compare the same material point
    # on the shoe before accepting a second friction solve.
    def cost(x):
        p,vs,y=support(x)
        return sum((norm(slips(v))*(np.maximum(y[1:,i],y[:-1,i])<.012)).sum() for i,v in enumerate(vs))
    if begin>0:
        base=part(z,slice(begin,None))
    else:base=z
    candidate=friction10(base,.91,action='transfer')
    if cost(candidate)<cost(base) and skin_floor(candidate[1],points(candidate)).min()>-.001:
        for dst,src in zip(z,candidate):dst[begin:]=src
def wrists(z):
    # Keep palm position and thumb direction. Transfer rapid local hand roll
    # into a smooth forearm rotation about the radius, without changing the bend.
    p=points(z);q=z[1];t=np.arange(len(q))
    for j,s in HANDS:
        axis=unit(p[:,j]-p[:,j-1])
        hand=aim(q[:,j,:,0]*s,axis)@q[:,j]
        old=q[:,j-1]
        angle=np.unwrap(np.arctan2(dot(axis,np.cross(old[:,:,1],hand[:,:,1])),dot(old[:,:,1],hand[:,:,1])))
        turn=(angle-filtered(angle,3.1))*.85*window(t,1,8,t[-1]-8,t[-1]-1)
        old[:]=R.from_rotvec(axis*turn.clip(-.32,.32)[:,None]).as_matrix()@old
def finalize(w,shots,raw,quality):
    parts=mesh(w) if quality else None
    branch={}
    for e in w.templates.values():
        if e.get('entry'):
            id,offset,length=e['entry']
            branch.setdefault(id,set()).add(4*(offset+length))
    for k,z in shots.items():
        e=w.templates[k]
        if k=='atk_whirlwind':continue
        if quality:
            begin=4*e['entry'][2] if e.get('entry') else 0
            if 'whirlwind' in k:
                # Load the support first, then alternate the lead, even on the scythe.
                plant_turn(z,k)
            support_pass(z,begin)
            lock(z,k,begin)
            clear_tuck(w,z,k)
            free_floor(w,z,k)
            wrists(part(z,slice(begin,None)))
            if k.startswith('adv_roll') and w.family in ('banner','scythe'):
                tuck_time(w,parts,z,raw[k][5])
            # A shared prefix cannot end on a corrected palm and then
            # resume on a different hand. Pin each parent at its branch.
            edges=[begin,*sorted(branch.get(e['id'],())),size(z)-1]
            for a,b in zip(edges,edges[1:]):
                if b-a>16:
                    stabilize(w,parts,part(z,slice(a,b+1)),raw[k][5][a:b+1],0)
            if e.get('entry'):
                id,offset,stop=e['entry']
                parent=next(a for a,b in w.templates.items() if b['id']==id)
                for dst,base in zip(z,shots[parent]):dst[:begin+1]=base[4*offset:4*offset+begin+1]
    keys=['atk_whirlwind_'+x for x in ['start','loop','loop','finish']]
    def join(values):
        return np.concatenate([v[:-1] if i<3 else v for i,v in enumerate(values)])
    whole='atk_whirlwind'
    for table in (shots,raw):
        table[whole]=tuple(join(list(arr)) for arr in zip(*(table[k] for k in keys)))
    e=w.templates[whole]
    assert len(shots[whole][0])==e['frames']
    e['beats']=[];e['phases']=[];offset=0;layers=[]
    for i,k in enumerate(keys):
        part_e=w.templates[k]
        length=part_e['frames']-1
        e['beats']+=[offset+b for b in part_e['beats']]
        e['phases'].append([k,offset,offset+length])
        layers.append(dict(entry=k,key='entry',weight=[int(offset<=j<=offset+length) for j in range(e['frames'])]))
        offset+=length
    e['motion']=dict(tracks=layers,rig=rawpoints(raw[whole]),video=None)
    e['donors']=sorted(set(v for k in keys for v in w.templates[k]['donors']))
    e['source']='Concatenated phases, see phase clocks and inputs'

