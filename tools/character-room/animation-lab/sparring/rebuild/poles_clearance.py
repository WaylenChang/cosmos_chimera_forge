"""One bounded, measured clearance pass. Keep B1 on disk and accept changes per take."""
from poles_audit import *
from scipy.spatial import cKDTree

FIRST=WORKP/'first'
def angle_path(cost,angles,active,sigma=2.7):
    cost+=.26*angles**2
    cost[active<.01]+=2e4*angles**2
    hist=[];scores=cost[0];penalty=14*(angles[:,None]-angles)**2
    for row in cost[1:]:
        trial=scores[:,None]+penalty
        hist.append(trial.argmin(0));scores=trial.min(0)+row
    ix=[scores.argmin()]
    for a in reversed(hist):ix.append(a[ix[-1]])
    return smooth(angles[ix[::-1]],sigma)*active

def arc(axis,theta):
    return R.from_rotvec((axis[...,None,:]*theta[...,None]).reshape(-1,3)).as_matrix().reshape(theta.shape+(3,3))

def pivot(x,w,free):
    # Both shoulder centres lie on this axis. Rotating the closed chain about it
    # preserves both wrist transforms, the working face and each arm length.
    h,q,o,m=x;p=points(x);n=len(h)
    angles=np.deg2rad(np.arange(-57,58,3))
    axis=unit(p[:,12]-p[:,35]);base=p[:,12]
    turn=arc(axis,broadcast(angles,n))
    shaft=(turn@m[:,None])[:,:,:,1]
    origin=base[:,None]+mul(turn,(o-base)[:,None])
    lo,hi=w.vertices[:,1].min(),w.vertices[:,1].max()
    cost=np.zeros((n,len(angles)))
    centers=[(p[:,i],r) for i,r in [(1,.16),(2,.132),(3,.153),(4,.166),(5,.104),(6,.148),(10,.097),(33,.097)]]
    for leg in (7,30):
        for j,r in [(leg,.123),(leg+1,.099)]:
            for t in (0,.25,.5,.75):
                centers.append((p[:,j]*(1-t)+p[:,j+1]*t,r))
        centers.extend([(p[:,leg+2],.125),(p[:,leg+3]+.065*q[:,leg+3,:,2],.093)])
    for center,r in centers:
        v=center[:,None]-origin
        dist=norm(v-shaft*dot(v,shaft).clip(lo,hi)[:,:,None])
        cost+=3800*np.maximum(0,r-dist)**2
    # Exact prop floor support across the convex hull.
    tool=turn@m[:,None]
    floorMin=(tool[:,:,1]@w.hull.T).min(2)+origin[:,:,1]
    cost+=16000*np.maximum(0,.008-floorMin)**2
    for j in (13,14,36,37):
        y=base[:,None,1]+dot(turn[:,:,1],(p[:,j]-base)[:,None])
        cost+=3500*np.maximum(0,.084-y)**2
    angle=angle_path(cost,angles,free)
    delta=R.from_rotvec(axis*angle[:,None]).as_matrix()
    for j in [12,35]:q[:,j:j+18]=delta[:,None]@q[:,j:j+18]
    o[:]=base+mul(delta,o-base);m[:]=delta@m

def swivel(x,w,free,check_head=False):
    h,q,o,m=x;p=points(x);n=len(h)
    angles=np.deg2rad(np.arange(-100,101,5))
    for j,s in HANDS:
        base=p[:,j-2];end=p[:,j]
        u=unit(end-base)
        turn=arc(u,broadcast(angles,n))
        elbow=base[:,None]+mul(turn,(p[:,j-1]-base)[:,None])
        fore=unit(end[:,None]-elbow)
        side=q[:,None,4,:,0]*s
        above=q[:,None,4,:,1]
        pole=unit(elbow-base[:,None]-u[:,None]*dot(elbow-base[:,None],u[:,None])[:,:,None])
        cost=.24*(1-dot(fore,q[:,None,j,:,0]*s))
        cost+=3*np.maximum(0,dot(pole,above)+.05)**2+2*np.maximum(0,-dot(pole,side))**2
        for t,r in [(.14,.057),(.32,.064),(.53,.069),(.74,.076),(1,.077),(1.28,.085),(1.57,.09),(1.8,.093)]:
            pt=elbow*t+end[:,None]*(1-t) if t<=1 else elbow*(2-t)+base[:,None]*(t-1)
            local=mul(transpose(m)[:,None],pt-o[:,None])
            d=local.copy();d[:,:,1]-=d[:,:,1].clip(w.vertices[:,1].min(),w.vertices[:,1].max())
            cost+=12000*np.maximum(0,r-norm(d))**2
            if check_head:
                dist=w.tree.query(local,distance_upper_bound=.14)[0]
                cost+=18000*np.maximum(0,r-dist)**2
            cost+=1100*np.maximum(0,.14-norm(pt-p[:,None,6]))**2
            for foot in (8,31):cost+=950*np.maximum(0,.126-norm(pt-p[:,None,foot]))**2
            if t>.5:
                loc=mul(transpose(q[:,4])[:,None],pt-p[:,None,4])
                cost+=30*np.maximum(0,1-np.hypot(loc[:,:,0]/.218,loc[:,:,2]/.172))**2
        delta=R.from_rotvec(u*angle_path(cost,angles,free,1.8)[:,None]).as_matrix()
        q[:,j-2:j]=delta[:,None]@q[:,j-2:j]

def support_shift(x,w,free,foot):
    h,q,o,m=x;t=phase(len(h));p=points(x)
    line=(p[:,foot]-p[:,41-foot])*Z
    com=shift_load(x,w)
    fraction=dot(com-p[:,41-foot],line)/np.maximum(.001,dot(line,line))
    target=.36+.28*ramp(t,.42,.54)
    amount=np.where(t<.4,np.minimum(target-fraction,0),np.maximum(target-fraction,0))
    lean=limit9(line*amount[:,None],.093)*window(t,.01,.13,.60,.92)[:,None]
    lean=smooth(lean,1.7,axis=0)*free[:,None]
    h+=lean;o+=lean
    legs10(x,[p[:,9],p[:,32]],np.clip(norm(lean)*800,0,1))

def check(w,x,parts):
    h,q,o,m=x;n=len(h)
    t,p,q,o,m,_=sample_glb(np.arange(n)/120,points(x),q,{key:np.column_stack([o,quat(m)])},{},True)
    z=p[:,1],q,o,m
    grip=norm(grips(z,w)[:,:,[0,2]]).max()*1000
    floorMm=w.floor(z).min()*1000
    crossings=contacts(parts,p,q,o,m)
    slipMm=sum(v['actualMm'] for v in slip(footprint(p,q),footprint(p,q)).values())
    return len(set().union(*crossings.values())),float(grip),float(floorMm),slipMm,float(skin_floor(q,p).min()*1000)

def preserve(stem):
    import shutil
    FIRST.mkdir(exist_ok=True)
    for file in [path(stem,'B'),WORKP/(stem+'-audit.json')]:
        if not (FIRST/file.name).exists():shutil.copyfile(file,FIRST/file.name)
    audit=json.loads((FIRST/(stem+'-audit.json')).read_bytes())
    assert audit['hashes']['B']==sha(FIRST/path(stem,'B').name)
    return audit

def refine(stem):
    w=Weapon(stem);parts=mesh(w)
    audit=preserve(stem)
    old=FIRST/path(stem,'B').name
    w.tree=cKDTree(w.vertices)
    doc=w.doc('B',sha(path(stem,'A')))
    before=load(old)
    doc.doc['asset']=before['asset']
    root=doc.doc['asset']['extras']
    root['clearanceParent']=sha(old)
    fixed=defaultdict(set)
    for a in before['animations']:
        e=a['extras']
        if e.get('combo'):
            fixed[e['attack']].update([e['depart'],e['depart']+1])
            fixed[e['target']].update([e['resume']-1,e['resume']])
        if e.get('entry'):
            fixed[next(w.slot(k) for k,r in w.rows.items() if r['id']==e['entry'][0])].update(range(e['entry'][2]*4+1))
    log={}
    for ix,a in enumerate(before['animations']):
        e=a['extras'];k=a['name']
        row=audit['transitions'][k] if e['transition'] else audit['public'][e['route']]['B']
        time,p,q,it,_=get('poles/first',named(stem,'B'),k)
        v=it[w.key];x=(p[:,1],q,v[:,:3],matrix(v[:,3:7]))
        n=len(time)
        balance=row.get('loadProjection')
        shift=balance and not balance[0]<.5<balance[1]
        need=row['contacts'] or row['midGripMm']>4 or row['minWeaponMm']<0
        if need or shift:
            t=np.arange(n);protected={0,1,n-2,n-1}|fixed[k]
            if 'entry' in e:protected.update(range(e['entry'][2]*4+1))
            free=quint(np.min(abs(t[:,None]-np.array(sorted(protected))),axis=1)/min(10,n*.12))
            if not e['transition'] and e['event']:
                hit=e['event']['tick'];free*=1-.95*bell(t,hit-13,hit,hit+13)
            z=copy7(x)
            if shift:support_shift(z,w,free,e['swingFirst'])
            if need:
                if row['minWeaponMm']<0 or any('Arm' not in a for a in row['contacts']):pivot(z,w,free)
                if any('Arm' in a for a in row['contacts']):swivel(z,w,free,any('/head' in a for a in row['contacts']))
                if row['midGripMm']>4:
                    # Limit extreme angular steps at the wrist by reseating after filtering the pole.
                    h,r,o,m=z
                    stations=grips(z,w)[:,:,1]
                    oldpose=copy7(z)
                    for j,s in HANDS:
                        s0=slice(j-2,j+1)
                        r[:,s0]=blend(r[:,s0],median_smooth(r[:,s0],3),free)
                    seat(z,w,stations,polish=True)
                    # Exact velocities and travel prefixes remain pinned in the final result.
                    for dst,src in zip(z,oldpose):dst[free==0]=src[free==0]
            c,g,f,d,y=check(w,z,parts)
            oldSlip=sum(r['actualMm'] for r in row['shoes'].values())
            ok=(c<=row['crossingSamples'] and g<=max(3.6,row['midGripMm']+.02)
                and f>=min(0,row['minWeaponMm'])-.01 and d<=oldSlip+.5 and y>=min(0,row['minBodyMm'])-.01)
            if ok and (c<row['crossingSamples'] or g<row['midGripMm']-.05 or f>row['minWeaponMm'] and row['minWeaponMm']<0 or shift):
                x=z;log[k]=dict(before=row['crossingSamples'],after=c,grip=g,clearance=f)
                if e['event']:
                    evt=e['event'];tip=w.tip(x,evt['face'])
                    evt.update(trajectory=tip.tolist(),reach=float(tip[evt['tick'],2]),
                        base=(x[2]+(.4 if w.family in ('axe','hammer') else .75)*x[3][:,:,1]).tolist())
                e['hips']=x[0].tolist()
        items={};emit(items,w.key,x[2],x[3])
        doc.take(k,time,(points(x),x[1]),items,e)
        if ix%30==0:print(stem,ix,len(log),'accepted',flush=True)
    w.save(doc,'B')
    dump(WORKP/(stem+'-clearance.json'),log)
if __name__=='__main__':refine(sys.argv[1])
