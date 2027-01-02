from stroke import *
from build_w import gather,product
from dynamics import *
def bridge(A,B,depart,resume,mode,span):
    ha,qa,ia,a=A[:4];hb,qb,ib,b=B[:4]
    hz=2
    n=span*hz+1;r=np.linspace(0,1,n);w=r**3*(10-15*r+6*r*r)
    # Match velocity at the cut, ease out of the source and into the target.
    inertia=load_profile(ia)
    def advance(x):return (7+inertia*3)*np.tanh(x/(7+inertia*3))
    ta=np.minimum(depart+advance(r*span),len(ha)-1)
    tb=np.maximum(resume-advance((1-r)*span),0)
    origin=np.array(a['delta']) if mode=='out' else np.zeros(3)
    delta=(ha[depart]-hb[resume]-origin)*[1,0,1]
    h=mix(gather(ha,ta)-origin,gather(hb,tb)+delta,w)
    def rot(x,y):
        X=unitq(gather(x,ta));Y=unitq(gather(y,tb))
        Y*=np.where((X[n//2]*Y[n//2]).sum(-1,keepdims=True)<0,-1,1)
        return matrix(mix(X,Y,w))
    l=rot(qa,qb)
    h,l=carry_velocity(h,l,A,B,depart,resume,r,span,inertia,origin,delta)
    q=world(l);p=fk(q,h)
    free=smoothstep(np.minimum(r,1-r)*4)
    # Resolve support in world space. Do not blend a rolling knee through a
    # planted ankle or drag an airborne wheel down to the floor.
    pa,pb=A[4],B[4]
    sa,sb=A[5],B[5]
    lead=min((9,32),key=lambda j:pa[depart,j,1]+pb[resume,j,1])
    carrying=pa[depart,lead,1]<.23 and pb[resume,lead,1]<.23
    transfer=(pa[depart,lead]-origin-pb[resume,lead]-delta)*[1,0,1]
    transfer*=min(1,.32/max(.001,norm(transfer))) if carrying else 0
    h+=w[:,None]*transfer;delta+=transfer
    compression(h,pa,pb,depart,resume,r,span,inertia,carrying)
    for j in [9,32]:
        ankle0=gather(pa[:,j],ta)-origin
        ankle1=gather(pb[:,j],tb)+delta
        target=mix(ankle0,ankle1,w)
        if carrying and j==lead:
            target=mix(target,np.broadcast_to(ankle0[0],target.shape),free*.86)
        if carrying and j!=lead:
            target[:,1]+=np.sin(np.pi*r)**2*min(.12,.36*norm((ankle1[-1]-ankle0[0])*[1,0,1]))
        q[:,j]=rot(sa[:,j],sb[:,j])
        q[:,j+1]=rot(sa[:,j+1],sb[:,j+1])
        base=fk(q,h)
        old=q[:,j-2:j].copy()
        if carrying and j==lead:
            y,_=shoes(base,q,j)
            target[:,1]-=(y+target[:,1]-base[:,j,1]-.001)*free
        swivel(q,base,j-2,target)
        q[:,j-2:j]=blend(old,q[:,j-2:j],free)
    p=fk(q,h)
    low=floor(q,p)
    if not (min(ha[depart,1],hb[resume,1])>1.45):
        lift=np.clip(.001-low,0,.18)*free
        h[:,1]+=gauss(lift,1.6,mode='nearest')*free
    # A support roll can dip below the floor after rotation interpolation.
    # Resolve it at the ankle without moving the strike or the locked endpoints.
    for j in (9,32):
        pos=fk(q,h);y,v=shoes(pos,q,j)
        target=pos[:,j].copy()
        target[:,1]+=np.maximum(0,.001-y)*ease(np.minimum(r,1-r)*16)
        swivel(q,pos,j-2,target)
    # Carry the remaining horizontal motion with the loaded shoe. The
    # destination receives the exact same translation as the last key.
    p=fk(q,h)
    footprints=[shoes(p,q,j) for j in [9,32]]
    loads=np.stack([ease((.027-y[:-1])/.022) for y,_ in footprints])
    residual=(np.stack([v for _,v in footprints])*loads[:,:,None]).sum(0)
    residual/=np.maximum(1,loads.sum(0))[:,None]
    carry=np.cumsum(np.vstack([np.zeros(3),-residual*free[:-1,None]]),axis=0)*[1,0,1]
    carry=gauss(carry,2.8,axis=0,mode='nearest');carry-=carry[0]
    h+=carry;delta+=carry[-1]
    # Retain the tangent on the two sides of each junction after IK.
    h,q=join_tangents(h,q,A,B,depart,resume,origin,delta)
    regain_support(q,h,lead)
    # Enforce the floor after tangent transport. Absorb the correction
    # at the leg without changing the pelvis or extending the shin.
    for j in (9,32):
        pose=fk(q,h)
        y,_=shoes(pose,q,j)
        lift=np.maximum(0,.00065-y)
        lift[[0,-1]]=0
        if lift.any():
            target=pose[:,j].copy()
            target[:,1]+=lift
            original=q[:,j-2:j].copy()
            swivel(q,pose,j-2,target)
            q[lift==0,j-2:j]=original[lift==0]
    p=fk(q,h);items={};swaps=[]
    for k in ia:
        s=side(k);j=14 if s==1 else 37
        f0=a['turns'][k][depart];f1=b['turns'][k][resume]
        f=f0+(f1-f0)*smoothstep((r-.07)/.86)
        if abs(f1-f0)>.5:swaps.append('Left' if s==1 else 'Right')
        if dagger(k):
            if len(ia)>1 and span>30 and np.ptp(f)<.01:
                align(q,j,smoothstep((np.minimum(r,1-r)-.09)/.30))
            digits_w(q,j,s,f)
        rel=rot(ia[k][0],ib[k][0])
        if dagger(k):rel=spin(0,s*180*f,0)@rel
        xyz=p[:,j]+mul(q[:,j],seat(s,k))
        scale=mix(np.tile(ia[k][1],(n,1)),np.tile(ib[k][1],(n,1)),w)
        items[k]=np.c_[xyz,quat(q[:,j]@rel),scale]
    capsule_clear(q,p,items,free)
    data=np.column_stack([h,quat(unpack_q(q)).reshape(n,-1),*items.values()]).astype('<f4')
    assert np.isfinite(data).all()
    return data,dict(frames=span+1,density=hz,depart=depart,resume=resume,delta=delta.tolist(),mode=mode,swaps=swaps)
def pack(s):
    capture(s)
    control=pathq(s,'W')
    assert sha(control)==json.loads((W/(s+'.json')).read_bytes())['sha']
    src=load(control)
    doc=Asset()
    for key in src['asset']['extras']['props']:doc.add_prop(dict(key=key,name=key.split('-')[0]))
    takes={};links={};combos={}
    for a in src['animations']:
        slot=a['name']
        t,h,q,it,c=stroke(s,slot)
        c.update(start=slot,end=slot)
        doc.take(slot,t,(fk(q,h),q),it,c)
        local={}
        for k,v in it.items():
            sign=side(k);j=14 if sign==1 else 37
            rel=transpose(q[:,j])@matrix(v[:,3:7])
            if dagger(k):rel=spin(0,-sign*180*np.array(c['turns'][k]),0)@rel
            local[k]=quat(rel),v[0,7:]
        takes[slot]=h,quat(unpack_q(q)),local,c,fk(q,h),quat(q)
    print('solo',s,len(takes),flush=True)
    start=len(doc.bin)
    def add(id,a,b,d,r,mode,span):
        A,B=takes[a],takes[b]
        d,r,span=timing(A,B,d,r,mode,span)
        if s=='axe_1h' and (a,b)==('atk_jump_left','atk_front'):d+=7
        data,c=bridge(A,B,d,r,mode,span)
        c.update(first=a,last=b,offset=(len(doc.bin)-start)//4)
        links[id]=c;doc.bin.extend(data.tobytes())
        if len(links)%100==0:print('links',s,len(links),flush=True)
    for slot,(_,_,_,a,_,_) in takes.items():
        add('out_'+slot,slot,'idle',a['frames']-1,0,'out',32)
        add('in_'+slot,'idle',slot,0,0,'in',32)
    for i,j in product(takes,repeat=2):
        a=takes[i][3];b=takes[j][3]
        if not b['event'] or not (a['event'] or i in ['guard','block','parry','evade']):continue
        last=max([a['event'].get('tick',int(a['frames']*(.8 if i=='evade' else .58))),*a['event'].get('accents',{}).values()])
        d=min(a['frames']-3,last+int(.052*a['frames']+.5))
        entry=any(x in b['route'] for x in ['jump','roll','dash','sneak','rise'])
        r=0 if entry else max(0,b['event']['tick']-int(b['frames']*.13))
        id='sq_'+i+'__'+j
        combos.setdefault(i,{})[j]=id
        span=38 if entry else 36
        flying=i in ('atk_flurry_start','atk_flurry_loop')
        incoming=j in ('atk_flurry_loop','atk_flurry_finish')
        if (i,j) in [('atk_jump_left','atk_rise'),('atk_sweep_l','atk_rise')] and s=='axe_1h':d+=11
        if s=='axe_1h' and i in ('follow','atk_roll_left') and j=='atk_rise':d+=7
        if (i,j)==('atk_charged_spin','attack') and s=='sword_shield_guard':d+=15
        if s=='axe_1h' and i=='atk_charged_spin' and j.startswith(('atk_jump','atk_roll')):d+=14
        if s=='axe_1h' and i in ('follow','atk_jump_left') and j=='atk_front':d+=9 if i=='follow' else 20
        if flying and incoming:d=a['frames']-3;r=2;span=10
        elif flying or incoming:
            span=60
            if incoming:r=0
        add(id,i,j,d,r,'queue',span)
    meta=dict(src['asset']['extras'])
    meta.update(stage='SQX',revision=33,parent=sha(control),edges=links,combinations=combos,
        transitions={i:{j:['out_'+i,'in_'+j] for j in takes} for i in takes},edgeView=len(doc.doc['bufferViews']))
    doc.doc['bufferViews'].append(dict(buffer=0,byteOffset=start,byteLength=len(doc.bin)-start))
    doc.doc['asset']['extras']=meta
    tmp=X/(s+'.partial');doc.save(tmp)
    target=pathq(s,'X')
    if target.exists() and sha(target)!=sha(tmp):
        trial=X/(s+'-'+sha(target)[:12]+'.glb')
        if not trial.exists():trial.write_bytes(target.read_bytes())
        assert sha(trial)==sha(target)
    tmp.replace(target)
    print('published',s,len(links),sha(target),flush=True)
if __name__=='__main__':pack(sys.argv[1])


