"""Bake standalone clips plus reusable stance edges and all early queue cuts."""
from refine_w import *
from itertools import product
from scipy.ndimage import maximum_filter1d
def gather(a,t):
    i=np.floor(t).astype(int).clip(0,len(a)-2)
    return mix(a[i],a[i+1],t-i)
def capsule_clear(q,p,it,weight):
    if len(it)!=2:return
    right,left=list(it)
    v=it[left];visible=v[:,7]>.01
    if not visible.any():return
    x=it[right]
    def dense(v):
        z=np.empty((len(v)*2-1,*v.shape[1:]));z[::2]=v;z[1::2]=(v[1:]+v[:-1])*.5
        return z
    fixed=list(contact.bounds(right,dense(x[:,:3]),matrix(dense(signfix(x[:,3:7])))))
    visible=dense(v[:,7])>.01
    center=p[:,12];base=v[:,:3]-center;m=matrix(v[:,3:7])
    def collisions(turn):
        mask=visible&contact.check(fixed,list(contact.bounds(left,dense(center+mul(turn,base)),matrix(dense(quat(turn@m))))))
        out=mask[::2].copy();out[1:]|=mask[1::2];out[:-1]|=mask[1::2]
        return out
    bad=collisions(np.broadcast_to(np.eye(3),m.shape))
    if not bad.any():return
    best=(int(bad.sum()),None)
    phase=np.linspace(0,np.pi,len(q))
    for magnitude in [8,16,26,38,55,72]:
        for theta in [0,-.75,.75,-1.57,1.57,3.14,2.35,-2.35]:
            pulse=magnitude*np.sin(phase)**2
            turn=spin(np.sin(theta)*pulse,np.cos(theta)*pulse,0)
            if not collisions(turn).any():
                best=(0,turn);break
        if not best[0]:break
    for pitch,yaw in [] if not best[0] else [(0,1),(-.65,1),(.8,1),(-1,0),(1,0),(0,-1),(1,-1),(-1,-1)]:
        angle=np.zeros(len(q));mask=bad.copy()
        for step in range(16):
            angle[mask]+=5
            wide=gauss(maximum_filter1d(angle,23),6)*weight
            turn=spin(pitch*wide,yaw*wide,0)
            mask=collisions(turn)
            if not mask.any():break
        if mask.sum()<best[0]:best=(int(mask.sum()),turn)
        if best[0]==0:break
    if best[0]:
        # Retain the original keyed ends and search a smooth shoulder arc.
        for magnitude in [16,28,42,58,74,90]:
            for theta in np.arange(0,np.pi*2,np.pi/8):
                envelope=magnitude*weight
                turn=spin(np.sin(theta)*envelope,np.cos(theta)*envelope,0)
                count=int(collisions(turn).sum())
                if count<best[0]:best=(count,turn)
                if not best[0]:break
            if not best[0]:break
    turn=best[1]
    if turn is not None:
        q[:,12:30]=turn[:,None]@q[:,12:30]
        v[:,:3]=center+mul(turn,base);v[:,3:7]=quat(turn@m)
def bridge(A,B,depart,resume,mode,span):
    ha,qa,ia,a=A[:4];hb,qb,ib,b=B[:4]
    hz=2
    n=span*hz+1;r=np.linspace(0,1,n);w=r**3*(10-15*r+6*r*r)
    # Match velocity at the cut, ease out of the source and into the target.
    def advance(x):return 9*np.tanh(x/9)
    ta=np.minimum(depart+advance(r*span),len(ha)-1)
    tb=np.maximum(resume-advance((1-r)*span),0)
    origin=np.array(a['delta']) if mode=='out' else np.zeros(3)
    delta=(ha[depart]-hb[resume]-origin)*[1,0,1]
    h=mix(gather(ha,ta)-origin,gather(hb,tb)+delta,w)
    def rot(x,y):
        X=unitq(gather(x,ta));Y=unitq(gather(y,tb))
        Y*=np.where((X[n//2]*Y[n//2]).sum(-1,keepdims=True)<0,-1,1)
        return matrix(mix(X,Y,w))
    q=world(rot(qa,qb));p=fk(q,h)
    free=ease(np.minimum(r,1-r)*5)
    # Resolve support in world space. Do not blend a rolling knee through a
    # planted ankle or drag an airborne wheel down to the floor.
    pa,pb=A[4],B[4]
    sa,sb=A[5],B[5]
    lead=min((9,32),key=lambda j:pa[depart,j,1]+pb[resume,j,1])
    carrying=pa[depart,lead,1]<.23 and pb[resume,lead,1]<.23
    transfer=(pa[depart,lead]-origin-pb[resume,lead]-delta)*[1,0,1]
    transfer*=min(1,.32/max(.001,norm(transfer))) if carrying else 0
    h+=w[:,None]*transfer;delta+=transfer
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
    p=fk(q,h);items={};swaps=[]
    for k in ia:
        s=side(k);j=14 if s==1 else 37
        f0=a['turns'][k][depart];f1=b['turns'][k][resume]
        f=f0+(f1-f0)*w
        if abs(f1-f0)>.5:swaps.append('Left' if s==1 else 'Right')
        if dagger(k):digits_w(q,j,s,f)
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
    control=pathq(s,'V')
    assert sha(control)==json.loads((D/(s+'-V-audit.json')).read_bytes())['sha']
    src=load(control)
    doc=Asset()
    for key in src['asset']['extras']['props']:doc.add_prop(dict(key=key,name=key.split('-')[0]))
    takes={};links={};combos={}
    for a in src['animations']:
        slot=a['name']
        t,h,q,it,c=refine(s,slot)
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
        data,c=bridge(takes[a],takes[b],d,r,mode,span)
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
    meta.update(stage='SQW',revision=32,parent=sha(control),edges=links,combinations=combos,
        transitions={i:{j:['out_'+i,'in_'+j] for j in takes} for i in takes},edgeView=len(doc.doc['bufferViews']))
    doc.doc['bufferViews'].append(dict(buffer=0,byteOffset=start,byteLength=len(doc.bin)-start))
    doc.doc['asset']['extras']=meta
    tmp=W/(s+'.partial');doc.save(tmp)
    target=pathq(s,'W')
    if target.exists() and sha(target)!=sha(tmp):
        trial=W/(s+'-'+sha(target)[:12]+'.glb')
        if not trial.exists():trial.write_bytes(target.read_bytes())
        assert sha(trial)==sha(target)
    tmp.replace(target)
    print('published',s,len(links),sha(target),flush=True)
if __name__=='__main__':pack(sys.argv[1])


