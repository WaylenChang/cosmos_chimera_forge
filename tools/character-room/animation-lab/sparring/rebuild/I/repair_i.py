"""Targeted clearance on the reopened I candidate. This stage never retimes a cut."""
from path_i import *
from build_h import store,combine_phases,save_sword
from scipy.ndimage import maximum_filter1d
from audit_i import measure

def envelope(mask,locks,length=12):
    dist=distance_transform_edt(~mask)
    return quint(1-dist/length)*quint(distance_transform_edt(~locks)/min(length,8))

def shoes(x,locks):
    y=copy7(x);h,q,o,m=y;p,vs,f=support(y)
    for idx,j in enumerate(feet):
        # The roll can land close to the boundary. Lift the sole, not the body.
        gap=f[:,idx]
        if gap.min()>-.00035:continue
        lift=maximum_filter1d((.00075-gap).clip(0),size=5)
        lift=smooth(lift,1.35)*quint(distance_transform_edt(~locks)/3.)
        origin=p[:,j-2];goal=p[:,j]+lift[:,None]*[0,1,0]
        hint=p[:,j-1];leg(q,j-2,origin,goal,hint)
        q[lift==0,j-2:j]=x[1][lift==0,j-2:j]
    return y

def clearance(w,x,locks):
    y=copy7(x)
    for _ in range(3):
        floor=w.floor(y)
        low=floor<.001
        if not low.any():break
        t=floor.argmin()
        o,m=y[2:]
        bottom=w.hull[np.argmin(w.hull@m[t,1])]
        lever=o[t]+m[t]@bottom-points(y)[t,2]
        tangent=np.cross(lever,[0,1,0])
        rv=unit(tangent)*min(.12,(.004-floor[t])/max(.08,norm(tangent)))
        rotate_upper(y,envelope(low,locks,19)[:,None]*rv)
    return y

def bend(x,j,delta):
    p=points(x);q=x[1];axis=unit(p[:,j]-p[:,j-2])
    twist=R.from_rotvec(axis*delta[:,None]).as_matrix()
    for k in (j-2,j-1):
        q[:,k]=aim(q[:,k,:,0],mul(twist,q[:,k,:,0]))@q[:,k]

def contact_score(w,x):
    hits=collisions(w,x)
    return len(set().union(*hits.values())),hits

def separate(w,x,locks):
    count,hits=contact_score(w,x)
    for group in ['Leg','Toes','Left','Right']:
        if not count:return x
        rows=set().union(*(v for k,v in hits.items() if group in k and (group in ['Leg','Toes'] or 'Arm' in k)))
        if not rows:continue
        mask=np.zeros(size(x),bool)
        mask[np.array(list(rows))//2]=True
        weight=envelope(mask,locks,19)
        if not weight.any():continue
        best=x;prior=count
        prev=norm(np.diff(w.tip(x),axis=0,n=2)).max()*120
        if group in ('Left','Right'):
            tries=[v for a in [.18,.36,.54,.8] for v in [a,-a]]
        else:
            tries=[(axis,angle) for angle in (3.5,-3.5,7,-7,11,-11) for axis in (1,0,2)]
        for choice in tries:
            z=copy7(x)
            if group in ('Left','Right'):
                bend(z,14 if group=='Left' else 37,weight*choice)
            else:
                axis,ang=choice
                rotate_upper(z,weight[:,None]*np.eye(3)[axis]*np.deg2rad(ang))
                if norm(np.diff(w.tip(z),axis=0,n=2)).max()*120>prev+1.25:continue
            if w.floor(z).min()<min(.0004,w.floor(x).min()-.00001):continue
            total,current=contact_score(w,z)
            if total<count:
                best=z;count=total;hits=current
                if not count:break
        x=best
    return x

def refine_local(w,x,locks,e,row):
    if row['soleMm']<-.5:x=shoes(x,locks)
    if row['floorMm']<.5 and not w.sword:x=clearance(w,x,locks)
    if row['crossings'] and not w.sword:x=separate(w,x,locks)
    if row['armJerkMm']>14 or row['step']>14 or row['elbow']>160:
        # Solve contiguous windows with their own incoming and outgoing tangents.
        a=np.flatnonzero(locks)
        y=copy7(x)
        for i,j in zip(a,a[1:]):
            if j-i<=8:continue
            sub=part(y,slice(i-1,j+2))
            smooth_arms(w,sub,2.8)
        def metric(z):
            v,_=measure(w,z,e)
            return v,v['armJerkMm']+v['step']*1.8+max(0,v['elbow']-130)*.3+v['tipStep']*3
        start,p=metric(x);end,q=metric(y)
        if q<p and end['crossings']<=start['crossings'] and end['floorMm']>=min(.01,start['floorMm']-.05) and end['nativeGripMm']<=max(.25,start['nativeGripMm']+.01) and end['tipStep']<start['tipStep']+.45:
            x=y
    return x

def repair(stem,ground=False):
    from support_i import finish
    stage='clearance' if ground else 'beta'
    w=config(stem);dest=path(stem,'I');current=sha(dest)
    packet=json.loads((ROOT_I/stage/(stem+'.json')).read_bytes())
    assert packet['hash']==current,stem
    orig=load(dest)
    w.entries={a['name']:a['extras'] for a in orig['animations']}
    w.tags=orig['asset']['extras']
    w.templates={r:w.entries[k] for r,k in w.roles.items()}
    w.tags['directionI']['stage']='shoe support' if ground else 'clearance and local arm continuity'
    doc=Asset();doc.add_prop(w.prop);doc.doc['asset']['extras']=w.tags
    locks={k:np.zeros(e['frames'],bool) for k,e in w.entries.items()}
    for k,e in w.entries.items():
        locks[k][:2]=locks[k][-2:]=True
        if e.get('combo'):
            a,b=e['depart'],e['resume']
            locks[e['attack']][a:a+2]=True;locks[e['target']][b-1:b+1]=True
        if e.get('entry'):
            parent,off,n=e['entry']
            locks[k][:n*4+1]=True
            if not w.sword:locks[w.byid[parent]][off*4:off*4+n*4+1]=True
    whole=w.roles[WH]
    for r,start,end in w.entries[whole]['phases']:
        locks[w.roles[r]]|=locks[whole][start:end+1]
    shots={};changed=[]
    def one(k):
        x,e=read(w,k,True);old=packet['cases'][k]['after']
        z=(finish if ground else refine_local)(w,copy7(x),locks[k],e,old)
        for a,b in zip(z,x):a[locks[k]]=b[locks[k]]
        if any(abs(a-b).max()>1e-7 for a,b in zip(z,x)):changed.append(k)
        return z
    for k in w.roles.values():
        if k!=whole:shots[k]=one(k)
    combine_phases(w,shots)
    for i,(k,e) in enumerate(w.entries.items()):
        x=shots[k] if k in shots else one(k)
        store(doc,w,k,x,e);e['revision']=22
        if i%80==0:print(stem,i,len(changed),flush=True)
    backup=ROOT_I/(current[:16]+'-'+dest.name)
    if not backup.exists():backup.write_bytes(dest.read_bytes())
    dump(ROOT_I/(stem+('-support.json' if ground else '-repair.json')),dict(hash=current,changed=changed))
    w.save(doc,'I') if not w.sword else save_sword(doc,dest)
if __name__=='__main__':repair(sys.argv[1])

