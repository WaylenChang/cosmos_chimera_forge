"""Create the AF graph from pinned AD clips and exact seam samples."""
from action_af import *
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
    # If an interpolated elbow folds through its shoulder, open a curved
    # path outside it. Keep the wrist frame, time and attack tracks intact.
    for j in (13,36):
        swing=bend(q,j)
        if swing.max()<=149:continue
        original=q[:,j-1].copy()
        target=q[:,j,:,0]
        lo=swing.max()
        chosen=original
        for axis in (1,2):
            for direction in (-1,1):
                for excursion in (19,32,48,65):
                    theta=np.radians(direction*excursion)*np.sin(np.pi*r)**2
                    turn=R.from_rotvec(original[:,:,axis]*theta[:,None]).as_matrix()
                    q[:,j-1]=turn@original
                    score=bend(q,j).max()+.15*excursion
                    if score<lo:lo=score;chosen=q[:,j-1].copy()
        q[:,j-1]=chosen
    # Start the forearm casting arc before releasing the lower fingers.
    # Finish the re-grip while the hand is still approaching the load.
    for k in ia:
        if dagger(k) and a['hold']!=b['hold']:
            d=side(k);j=14 if d==1 else 37
            drive=peak(r,.025,.62,.98)
            limb(q,j,-16*drive,d*21*drive,d*13*drive)
    p=fk(q,h);items={};swaps=[]
    for k in ia:
        s=side(k);j=14 if s==1 else 37
        f0=a['turns'][k][depart];f1=b['turns'][k][resume]
        center=.405+(.046*s if len(ia)>1 else 0)
        width=min(15/span,.54)
        f=f0+(f1-f0)*smoothstep((r-center)/width+.5)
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
    carry_load(q,h,items)
    if any(t in a['id'] or t in b['id'] for t in ('spin','flurry')):
        # Finish transporting the stance after the hand and mass solve.
        # Pass its final translation to the next clip along with the prop.
        for _ in range(2):
            p=fk(q,h)
            feet=[shoes(p,q,j) for j in (9,32)]
            weights=np.stack([smoothstep((.023-np.maximum(y[:-1],y[1:]))/.009) for y,_ in feet])
            if 'flurry' in a['id'] and np.max(feet[1][0])<.012:
                # The forward foot alone bears the loaded landing. The free
                # boot is coming off its toe and must not pull the support.
                weights[0]=0
            stride=sum(w0[:,None]*v for w0,(_,v) in zip(weights,feet))
            stride/=np.maximum(1,weights.sum(0))[:,None]
            correction=gauss(-stride,1.55 if 'flurry' in a['id'] else 2.6,axis=0,mode='nearest')
            correction*=smoothstep((np.minimum(r[:-1],1-r[1:])*span-1.0)/3)[:,None]
            shift=np.vstack([np.zeros(3),np.cumsum(correction,0)])*[1,0,1]
            h+=shift;delta+=shift[-1]
            for v in items.values():v[:,:3]+=shift
    if swaps:
        # Additional grip keys on the same clock. Keep the original body
        # poses and evaluate the bent fingers at each new blade angle.
        hz=4
        u=np.arange((n-1)*2+1)*.5
        l=unitq(gather(signfix(quat(unpack_q(q))),u))
        h=gather(h,u);q=world(matrix(l));p=fk(q,h)
        for k in items:
            d=side(k);j=14 if d==1 else 37
            v=items[k]
            f0=a['turns'][k][depart];f1=b['turns'][k][resume]
            mid=.405+(.046*d if len(ia)>1 else 0)
            f=f0+(f1-f0)*smoothstep((u/(n-1)-mid)/width+.5)
            digits_w(q,j,d,f)
            items[k]=np.c_[p[:,j]+mul(q[:,j],seat(d,k)),quat(q[:,j]@pivot(d,f)),gather(v[:,7:],u)]
        n=len(h)
        capsule_clear(q,p,items,gather(free[:,None],u)[:,0])
    data=np.column_stack([h,quat(unpack_q(q)).reshape(n,-1),*items.values()]).astype('<f4')
    assert np.isfinite(data).all()
    return data,dict(frames=span+1,density=hz,depart=depart,resume=resume,delta=delta.tolist(),mode=mode,swaps=swaps)
def pack(s):
    capture(s)
    control=pathq(s,'AD')
    assert sha(control)==json.loads((AD/(s+'.json')).read_bytes())['sha']
    src=load(control)
    doc=Asset()
    for key in src['asset']['extras']['props']:doc.add_prop(dict(key=key,name=key.split('-')[0]))
    original,blob,offset=filedata('B',name(s,'AD'))
    edge=original['asset']['extras']['edgeView']
    assert edge==len(original['bufferViews'])-1==len(original['accessors'])
    doc.doc=deepcopy(original)
    end=doc.doc['bufferViews'].pop()['byteOffset']
    doc.bin=bytearray(blob[offset:offset+end])
    doc.cache.clear()
    doc.doc['animations']=[]
    source={a['name']:a for a in original['animations']}
    def revised(a):return 'spin' in a or 'flurry' in a
    takes={};links={};combos={}
    slots=[a['name'] for a in src['animations']]
    for slot in slots:
        t,h,q,it,c=bake_action(s,slot)
        c.update(start=slot,end=slot)
        if revised(slot):doc.take(slot,t,(fk(q,h),q),it,c)
        else:doc.doc['animations'].append(source[slot])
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
        if not (revised(a) or revised(b)):
            previous=deepcopy(original['asset']['extras']['edges'][id])
            pos=offset+end+4*previous['offset']
            count=1+(previous['frames']-1)*previous['density']
            size=count*4*(215+10*len(doc.props))
            previous['offset']=(len(doc.bin)-start)//4
            links[id]=previous
            doc.bin.extend(blob[pos:pos+size])
            return
        A,B=takes[a],takes[b]
        seamless=any(a in (p+'start',p+'loop') and b in (p+'loop',p+'finish') for p in (RUSH,'atk_flurry_'))
        def sample(T,part,offset):
            h,l,tools,c,p,w=T
            if not len(w[part]):return np.empty((0,215+10*len(tools)))
            q=matrix(w[part]);record=[h[part]+offset,l[part].reshape(len(q),-1)]
            for k,(local,sc) in tools.items():
                j=14 if side(k)==1 else 37
                record.append(np.c_[p[part,j]+mul(q[:,j],seat(side(k),k))+offset,quat(q[:,j]@matrix(local[part])),np.tile(sc,(len(q),1))])
            return np.column_stack(record)
        if seamless and mode=='queue':
            d=len(A[0])-3;r=2
            delta=(A[0][-1]-B[0][0])*[1,0,1]
            assert np.allclose(A[0][-1],B[0][0]+delta,atol=1.e-5)
            data=np.vstack([sample(A,slice(d,None),0),sample(B,slice(1,3),delta)]).astype('<f4')
            for i in [3+4*j for j in range(N)]+[218+10*j for j in range(len(A[2]))]:
                data[:,i:i+4]=signfix(data[:,i:i+4])
            c=dict(frames=5,density=1,depart=d,resume=r,delta=delta.tolist(),mode=mode,swaps=[])
        else:
            # Route grounded cuts through takeoff and airborne exits through
            # touchdown. Keep the launch and landing keys in the packed path.
            exit_air=a in ('atk_flurry_start','atk_flurry_loop')
            enter_air=b in ('atk_flurry_loop','atk_flurry_finish')
            A0=takes['atk_flurry_finish'] if exit_air else A
            B0=takes['atk_flurry_start'] if enter_air else B
            if b in ('atk_flurry','atk_flurry_start') and mode=='queue':r=28
            if exit_air:d=len(A[0])-1 if mode=='out' else len(A[0])-3
            if enter_air:r=0 if mode=='in' else 2
            d0=(len(A0[0])-1 if mode=='out' else 61) if exit_air else d
            r0=(0 if mode=='in' else 28) if enter_air else r
            data,c=bridge(A0,B0,d0,r0,mode,span)
            factor=c["density"]
            def dense_clip(t):
                # Interpolate at the actual edge rate and rebuild prop
                # seats with FK. Only the forward-grip wheel uses this path.
                h,l,tools,meta,_,_=t
                u=np.arange(factor*(len(h)-1)+1)/factor
                l=unitq(gather(signfix(l),u));q=world(matrix(l));h=gather(h,u)
                props={k:(unitq(gather(signfix(v),u)),sc) for k,(v,sc) in tools.items()}
                return h,l,props,meta,fk(q,h),quat(q)
            delta=np.array(c['delta'])
            if exit_air:
                origin=np.array(A[3]['delta']) if mode=='out' else np.zeros(3)
                landing=(A[0][-1]-A0[0][0])*[1,0,1]-origin
                shift=landing+(np.array(A0[3]['delta']) if mode=='out' else np.zeros(3))
                delta+=shift
                for i in [0]+[215+10*j for j in range(len(A[2]))]:data[:,i:i+3]+=shift
                data=np.vstack([sample(dense_clip(A),slice(factor*d,-1),-origin),
                                sample(dense_clip(A0),slice(0,factor*d0),landing),data])
                c['touchdown']=d0
            if enter_air:
                launch=delta+(B0[0][-1]-B[0][0])*[1,0,1]
                data=np.vstack([data,sample(dense_clip(B0),slice(factor*r0+1,None),delta),
                                sample(dense_clip(B),slice(1,factor*r+1),launch)])
                delta=launch
                c['takeoff']=r0
            if exit_air or enter_air:
                for i in [3+4*j for j in range(N)]+[218+10*j for j in range(len(A[2]))]:
                    data[:,i:i+4]=signfix(data[:,i:i+4])
                data=data.astype('<f4')
                c.update(frames=1+(len(data)-1)//factor,depart=d,resume=r,delta=delta.tolist())
        if c['density']>1 and any(part in id for part in ('spin','shield_charge','flurry')):
            from support import adjust
            data=adjust(data,c['density'])
        if c['density']>1:
            from stance import resolve
            data=resolve(data,c['density'])
        assert len(data)==1+c['density']*(c['frames']-1),(s,id,len(data),c)
        assert np.allclose(data[-1,:3],B[0][r]+c['delta'],atol=1e-5),(s,id)
        c.update(first=a,last=b,offset=(len(doc.bin)-start)//4)
        links[id]=c;doc.bin.extend(data.tobytes())
        if len(links)%100==0:print('links',s,len(links),flush=True)
    # Use the original bridge durations before Z added flight keys.
    old=load(pathq(s,'Y'))['asset']['extras']['edges']
    paths={}
    def hold(i):return takes[i][3]['hold']
    for i in takes:
        home='idle_forward' if hold(i)=='F' else 'idle'
        add('out_'+i,i,home,len(takes[i][0])-1,0,'out',old.get('out_'+i,{'frames':37})['frames']-1)
        for mode in ('R','F') if s in BLADES else ('R',):
            add('in_'+mode+'_'+i,'idle_forward' if mode=='F' else 'idle',i,0,0,'in',old.get('in_'+i,{'frames':37})['frames']-1)
        paths[i]={j:['out_'+i,'in_'+hold(i)+'_'+j] for j in takes}
    for a,b in product(takes,repeat=2):
        ca,cb=takes[a][3],takes[b][3]
        if not (cb['event'] and (ca['event'] or a in ['guard','block','parry','evade'])):continue
        id='sq_'+a+'__'+b
        combos.setdefault(a,{})[b]=id
        if id in old:
            edge=old[id]
            d,r,span=edge['depart'],edge['resume'],edge['frames']-1
        else:
            d=min(ca['frames']-3,max(int(ca['frames']*.55),ca['event'].get('tick',0)+14))
            r=0 if b in PHASES or any(x in b for x in ['jump','roll','dash','sneak']) else max(0,cb['event']['tick']-24)
            span=42
        # The old branches could interrupt on the first half-turn.
        # Keep the whole rotation even when the next attack is already queued.
        if 'spin' in a:d=max(d,ca['event']['tick']+82)
        if 'spin' in b:r=min(r,cb['event']['tick']-55)
        if a=='atk_flurry_finish' and b.startswith('atk_melee_'):
            # Retain impact compression before the rear toe leaves the floor.
            d=max(d,64)
        if s=='sword_shield_guard':
            # Release the rim on the last loaded step before cutting down.
            if a=='atk_charged_spin' and b=='atk_front':d+=3
            if a=='atk_shield_charge_loop' and b=='atk_charged_spin':r-=3
        if hold(a)!=hold(b):span=max(30,span)
        add(id,a,b,d,r,'queue',span)
    meta=dict(src['asset']['extras'])
    meta.update(stage='SQAF',revision=41,parent=sha(control),edges=links,combinations=combos,
        transitions=paths,edgeView=len(doc.doc['bufferViews']))
    doc.doc['bufferViews'].append(dict(buffer=0,byteOffset=start,byteLength=len(doc.bin)-start))
    doc.doc['asset']['extras']=meta
    tmp=AF/(s+'.partial');doc.save(tmp)
    target=pathq(s,'AF')
    if target.exists() and sha(target)!=sha(tmp):
        trial=AF/(s+'-'+sha(target)[:12]+'.glb')
        if not trial.exists():trial.write_bytes(target.read_bytes())
        assert sha(trial)==sha(target)
    tmp.replace(target)
    print('published',s,len(links),sha(target),flush=True)
if __name__=='__main__':pack(sys.argv[1])


