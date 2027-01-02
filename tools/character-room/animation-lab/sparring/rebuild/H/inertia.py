"""H. Coupled upper-body and implement dynamics on the existing performances."""
from probe import *
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'G'))
from assembly import connect,unwind,wrists,palm,transfer,quint
from poles_c import motion_cost
from scipy.linalg import solveh_banded
from scipy.spatial import ConvexHull
from types import SimpleNamespace
from flow7 import sample7
import copy
DT=1/120
UPPER=np.r_[2:7,11:30,34:53]
WH='atk_whirlwind'
START,LOOP,FINISH=[WH+'_'+s for s in ['start','loop','finish']]
def config(stem):
    name=BASES[stem]
    original=OUT/'B'/(name+'.glb')
    doc=load(original)
    meta=copy.deepcopy(doc['asset']['extras'])
    meta.update(stage='H',stem=stem,revision=21,motionParent=sha(original),rate=120)
    if stem=='sword_2h':
        geom=floats(PROPS[key]['vertices']).reshape(-1,3).astype(float)
        physics=dict(meta['model'],workingPoint=[0,L,0],handleRadius=.012)
        w=SimpleNamespace(family='sword',stem=stem,vertices=geom,hull=geom[ConvexHull(geom).vertices],
            prop=dict(key=key,name='Kit499sword'),key=key,radius=.012,physics=physics,work=np.array([0,L,0]))
        w.tip=lambda x,face=1:x[2]+mul(x[3],w.work)
        w.floor=lambda x:(x[3][:,1]@w.hull.T).min(1)+x[2][:,1]
        meta.update(physics=physics)
    else:
        w=Weapon(stem);w.unwind=unwind;w.palm=palm
    w.ends=w.vertices[:,1].min(),w.vertices[:,1].max()
    w.name=name;w.tags=meta;w.parts=mesh(w)
    w.entries={a['name']:copy.deepcopy(a['extras']) for a in doc['animations']}
    w.roles={e['route']:k for k,e in w.entries.items() if not e.get('transition')}
    w.byid={w.entries[k]['id']:k for k in w.roles.values()}
    w.templates={r:w.entries[k] for r,k in w.roles.items()}
    w.light=w.family in ('scythe','staff')
    w.spin=w.family in ('axe','hammer')
    w.links=meta['combinations']
    w.sword=stem=='sword_2h'
    w.settings=dict(gravity=9.81,centre=w.physics['centreM'],brake=w.physics['brakeNm'],mass=w.physics['massKg'])
    w.tags['inertiaSolve']=dict(**w.settings,assumed=True,method='moving grip, gravity moment, banded angular acceleration fit',baseline=name)
    return w
def read(w,k,after=False):
    t,p,q,it,e=get('B',named(w.stem,'H') if after else w.name,k)
    a=it[w.key];assert np.allclose(a[:,7:],1)
    return (p[:,1].copy(),q,a[:,:3].copy(),matrix(a[:,3:7])),e
def opening(e):return np.asarray(e.get('guideOpen',np.zeros(e['frames'])))
def dense(x):
    h,q,o,m=x
    _,p,q,o,m,_=sample_glb(np.arange(size(x))*DT,points(x),q,{key:np.column_stack([o,quat(m)])},{},True)
    return p,q,o,m
def collisions(w,x):
    p,q,o,m=dense(x)
    return contacts(w.parts,p,q,o,m)
def load_scale(w,x):
    # The head fraction is a design estimate. The centre and moving lever
    # are in the actual prop frame. Translate the reference inertia to the hand.
    h,q,o,m=x;pr=w.physics
    a=m[:,:,1];p=points(x);j=14 if not w.sword else 37
    station=dot(p[:,j]-o,a)
    rear=pr.get('travelGrip',[0])[0];mass=pr['massKg'];center=pr['centreM']
    intrinsic=max(.035,pr['inertiaKgM2']-mass*(center-rear)**2)
    lever=(center-station)[:,None]*a
    pivot=o+station[:,None]*a
    I=intrinsic+mass*dot(lever,lever)
    return pivot,lever,I
def rotate_upper(x,rv):
    # One rotation of the thorax carries both clavicles, all digits and
    # the entire prop. The lower chain and the two grip frames are invariant.
    h,q,o,m=x
    pivot=points(x)[:,2]
    rot=R.from_rotvec(rv).as_matrix()
    q[:,UPPER]=rot[:,None]@q[:,UPPER]
    o[:]=pivot+mul(rot,o-pivot);m[:]=rot@m
def norm_limit(v,cap):
    d=norm(v)
    return v*(cap*np.tanh(d/cap)/np.maximum(1e-12,d))[:,None]
def arc_twist(w,x):
    pivot,lever,I=load_scale(w,x)
    center=points(x)[:,2]
    tip=w.tip(x)
    radial=tip-center
    # Estimate the effective direction about the turning spine using the
    # distal velocity and the moving shaft independently.
    vel=np.diff(tip-center,axis=0)/DT
    rad=(radial[1:]+radial[:-1])*.5
    return .38*omega(x[3])+.62*np.cross(rad,vel)/np.maximum(.18,dot(rad,rad))[:,None]
def port_rate(w,loop):
    v=arc_twist(w,loop)
    mean=np.mean(np.r_[v[-12:],v[:12]],0)
    # Reserve an oblique redirect on a returning thrust or a hook that
    # turns through almost the same point in both directions.
    if w.family=='scythe':mean+=np.array([1.12,1.35,-.28])
    if w.family in ('spear','banner'):mean+=np.array([.34,1.15,-.17])
    speed={'spear':1.58,'banner':1.39,'hammer':4.05,'axe':4.45,'staff':2.78,'scythe':2.56,'sword':7}[w.family]
    return unit(mean)*speed
def preserve_grip(w,ref,y,times):
    # Interpolated bone directions can move the centres transversely at
    # fractional times. Fit the handle line to the two material points.
    p=points(y);st=grips(ref,w)
    f=np.floor(times).astype(int);z=np.ceil(times).astype(int)
    dst=mix(st[f],st[z],times-f)
    now=grips(y,w);m=y[3];o=y[2]
    a=mul(m,dst[:,1]-dst[:,0]);b=mul(m,now[:,1]-now[:,0])
    valid=(norm(a)>.05)&(norm(b)>.05)
    correction=aim(a[valid],b[valid])
    mid=o+mul(m,now.mean(1))
    m[valid]=correction@m[valid]
    o[:]=mid-mul(m,dst.mean(1))
    same=np.nonzero(times==f)[0]
    for val,src in zip(y,ref):val[same]=src[f[same]]
def seam(w,x,e):
    # Remove each phase's incompatible derivative over a short interval.
    # Introduce the same measured turning velocity on both sides of the
    # shared key. Retain the loop's original stance and direction.
    if w.sword:return x
    t=np.arange(size(x),dtype=float);offset=t*0;spinPart=t*0
    for end in (False,True):
        state=e.get('end' if end else 'start')
        spin=state=='spin'
        if not spin and not (w.spin and state in ('walk','run','sneak')):continue
        r=t[::-1] if end else t
        length=(15 if w.spin else 13) if spin else 11
        fade=1-quint((r-1)/(length-1))
        carry=(-1 if end else 1)*r*fade
        offset+=carry/np.maximum(1.,r*.84)
        if spin:spinPart+=carry
    if not np.any(offset):return x
    times=t-offset
    y=sample7(x,times)
    preserve_grip(w,x,y,times)
    rotate_upper(y,spinPart[:,None]*DT*w.rate)
    for val,src in zip(y,x):val[[0,-1]]=src[[0,-1]]
    return y

def displacement(w,x,e,free):
    # Penalize abrupt torque above the smooth voluntary motion. A positive
    # gravity moment helps a falling arc and resists the upward half.
    n=size(x);pivot,lever,I=load_scale(w,x)
    a=arc_twist(w,x)
    effort=w.settings['brake'];mass=w.settings['mass']
    inertia=I[1:-1]
    g=np.array([0.,-9.81,0.])
    gripAcc=smooth(np.diff(pivot,2,axis=0)/DT**2,3,axis=0)
    gravity=np.cross(lever[1:-1],mass*(g-norm_limit(gripAcc,18)))
    alpha=np.diff(a,axis=0)/DT
    course=smooth(alpha,7,axis=0,mode='nearest')
    load=gravity/inertia[:,None]
    # Keep intentional acceleration. Redistribute short peaks over the
    # available braking distance, retaining an uncompensated part of gravity.
    target=.31*course+.20*load
    demand=alpha-target
    drive=np.minimum(1.,norm(demand)*inertia/(2.5*effort))
    tau=np.clip(.037+.042*np.sqrt(inertia/effort)*3,.036,.078)
    gain=(tau/DT)**4*(.36+.64*drive)
    # Solve ||r||^2 + ||sqrt(gain) (D2 r + demand dt^2)||^2.
    # The two locked samples at either end preserve moving contact velocity.
    massDiagonal=1./np.maximum(1e-10,free)**2
    diag=massDiagonal.copy();diag[:-2]+=gain;diag[1:-1]+=4*gain;diag[2:]+=gain
    off=np.zeros(n);off[:-2]-=2*gain;off[1:-1]-=2*gain
    rhs=np.zeros((n,3));val=gain[:,None]*demand*DT**2
    rhs[:-2]-=val;rhs[1:-1]+=2*val;rhs[2:]-=val
    rot=solveh_banded(np.array([diag,off,np.r_[gain,0,0]]),rhs,lower=True,check_finite=True)
    rot[free==0]=0
    return norm_limit(rot,.20 if e.get('combo') else .123)
def quality(w,x):
    tip=w.tip(x);v=np.diff(tip,axis=0)
    a=np.diff(v,axis=0)
    b=np.diff(omega(x[3]),axis=0)*DT
    return float(np.sum(a*a)+.36*np.sum(b*b)+.9*np.sum(np.diff(a,axis=0)**2))
def polish_arc(w,x,e,locks):
    t=np.arange(size(x));n=len(t)
    free=quint(np.minimum(t-1,t[::-1]-1)/5)
    for j in locks:free*=quint((abs(t-j)-1)/5.)
    rv=displacement(w,x,e,free)
    baseline=quality(w,x);best=x
    if norm(rv).max()<.0001:return x
    for gain in (.87,.45,.19):
        y=copy7(x);rotate_upper(y,rv*gain)
        for a,b in zip(y,x):a[free==0]=b[free==0]
        if quality(w,y)>=baseline or w.floor(y).min()<min(.002,w.floor(x).min()-.00005):continue
        if not w.sword and not w.spin:
            if collisions(w,y):continue
        else:
            h=collisions(w,y)
            if h:
                prev=collisions(w,x)
                if any(not s.issubset(prev.get(k,set())) for k,s in h.items()):continue
        best=y;break
    return best


