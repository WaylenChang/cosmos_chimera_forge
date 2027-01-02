"""Continuous grip path solve on the mounted 120 Hz rig, in metres."""
from common_i import *
from poles_c import project, rotate, wrist_rotation
from scipy.interpolate import CubicSpline
from functools import lru_cache
from scipy.linalg import cholesky_banded,cho_solve_banded

@lru_cache(1024)
def factor(n,s):
    # Minimize departure from the authored path and changes of velocity.
    # The two samples at each cut carry the actual position and tangent.
    a=s**4
    bands=np.zeros((3,n))
    bands[0]=6*a+1
    bands[0,[0,-1]]=a+1
    bands[0,[1,-2]]=5*a+1
    bands[1,:-1]=-4*a
    bands[1,[0,-2]]=-2*a
    bands[2,:-2]=a
    bands[0,[0,1,-2,-1]]+=1e10
    return cholesky_banded(bands,lower=True)

def fit(v,s):
    if len(v)<7:return v.copy()
    rhs=v.reshape(len(v),-1).copy()
    rhs[[0,1,-2,-1]]*=1e10+1
    z=cho_solve_banded((factor(len(v),s),True),rhs).reshape(v.shape)
    z[[0,1,-2,-1]]=v[[0,1,-2,-1]]
    return z

def orientation(m,s):
    q=R.from_matrix(m.reshape(-1,3,3)).as_quat().reshape(m.shape[:-2]+(4,))
    q[1:]*=np.cumprod(np.where(dot(q[:-1],q[1:])<0,-1.,1.),axis=0)[...,None]
    return R.from_quat(fit(q,s).reshape(-1,4)).as_matrix().reshape(m.shape)

def tilt(x,rx,ry,rz):
    rotate_upper(x,R.from_matrix(spin(rx,ry,rz)).as_rotvec())

def curve(t,keys,vals):
    return CubicSpline(keys,vals,bc_type='clamped')(np.clip(t,keys[0],keys[-1]))

def pole(w,x,e,weight):
    h,q,o,m=x; r=e['route'];j=e['event']['tick'];f=np.arange(len(h))-j
    flag=w.family=='banner'
    swing='sweep' in r
    cycle=r.startswith(WH)
    side=1 if 'left' in r or r.endswith('_l') else -1 if 'right' in r or r.endswith('_r') else 0
    rise='rise' in r; jump='jump' in r
    # Each family has its own line of delivery, brake and return.
    # Angles are expressed in the world attack frame, plus Y up, plus Z out.
    if swing:
        sign=-1 if r.endswith('_l') else 1
        u=curve(f,[-76,-31,0,23,58,88],[0,-1,.18,1,.37,0])
        amp=weight*quint((f+80)/24)*quint((96-f)/28)
        tilt(x,(-3 if flag else 0)*u*amp,sign*u*amp*(13 if flag else 20),-sign*5*amp)
        old=m[:,:,1].copy()
        m[:]=spin(-amp*(6 if flag else 9),sign*(9 if flag else 14)*u*amp,0)@m
        o[:]+=(m[:,:,1]-old)*.54
        return
    # A loose forward palm meters reach. Do not change the socket on the butt.
    ratio=1.18 if flag else 1.
    if cycle:ratio*=.69
    if r=='atk_front':ratio*=.80
    if r=='atk_roll':ratio*=.77
    t=f/ratio
    cover=weight*quint((t+57)/30)*quint((52-t)/29)
    yaw=-5+side*(13 if jump else 10)
    pitch=13 if rise else (-10 if jump and 'backward' not in r else (6 if 'backward' in r else 1))
    if cycle:
        yaw,pitch={START:(-11,4),LOOP:(4,7),FINISH:(-4,-5)}[r]
    if flag:yaw-=3;pitch+=3
    bank=(-1 if side>=0 else 1)
    dy=bank*(26 if not flag else 19)
    pre=-19 if rise else 25 if jump else (-12 if r=='atk_dash' else 14)
    knots=[-56,-29,-16,0,9,26,50]
    a=curve(t,knots,[yaw+dy*.6,yaw+dy,yaw+dy*.57,yaw,yaw-dy*.14,yaw-dy*.46,yaw])
    b=curve(t,knots,[pre*.5,pre,pre*.8,pitch,pitch+(3 if rise else -2),pitch-6,0])
    drive=curve(t,knots,[0,-.9,-.48,.82,1.,-.19,0])
    tilt(x,4*drive*cover,-7*drive*cover,-3*bank*cover)
    p=points(x);g=grips(x,w)
    lead=curve(t,knots,[.34,.48,.41,.175,.129,.35,.34])
    if flag:lead+=.026
    if cycle:lead+=.03
    axis=unit(mix(m[:,:,1],spin(-b,a,0)[:,:,2],cover))
    tail=o+g[:,0,1,None]*m[:,:,1]
    # Set the rear hand from the shoulder, not from the tip. A bent elbow
    # draws alongside the ribs before the arm drives through the hit.
    rear=p[:,12]+np.column_stack([.149-.185*drive+.025*side,-.19+.063*drive,
          curve(t,knots,[.12,-.102,-.069,.133,.364,.155,.09])])
    if cycle:
        rear[:,2]+=.075*drive
        rear[:,0]+=.048*(1-drive)
    target=mix(tail,rear,cover)
    m[:]=aim(m[:,:,1],axis)@m
    o[:]=target-axis*g[:,0,1,None]
    return mix(g[:,1,1],g[:,0,1]+lead,cover)

def heavy(w,x,e,weight):
    h,q,o,m=x;r=e['route'];hammer=w.family=='hammer'
    j=e['event']['tick'];u=np.arange(len(h))-j
    t=u/(1.17 if hammer else 1.)
    knots=[-65,-39,-19,0,14,33,58,83]
    amp=weight*quint((t+71)/28)*quint((84-t)/32)
    sweep='sweep' in r or 'dash' in r or r.startswith(WH)
    rise='rise' in r
    sign=1 if 'left' in r or r.endswith('_l') or r=='atk_dash' else -1
    if r=='atk_jump' or 'backward' in r:sign=1
    if sweep:
        face=e['event'].get('face',1)
        sign=face if not r.startswith(WH) else sign
    push=curve(t,knots,[0,-.68,-1,.27,1,.77,.14,0])
    # The back-weighted hammer delays its crown, drops vertically and braces
    # with a wide catch. The axe rolls off the shoulder and pulls to the hip.
    if hammer:
        pitch=curve(t,knots,[0,-3,-10,10,8,2,-3,0])
        if rise:pitch*=-1
        yaw=sign*push*(7 if sweep else 4)
        roll=sign*(4 if sweep else 6)
        if sweep:pitch=curve(t,knots,[0,-8,-12,-6,8,6,0,0])
        recoil=curve(t,knots,[0,.02,-.035,.032,.004,-.018,0,0])
        spread=curve(t,knots,[0,0,.046,.097,.134,.108,.03,0])
    else:
        pitch=curve(t,knots,[0,4,10,-5,-4,-1,4,0])*(-1 if rise else 1)
        yaw=sign*(11+push*10 if sweep else 7*push)
        roll=sign*(15 if sweep else 39)*(-1 if rise else 1)
        recoil=curve(t,knots,[0,-.033,.018,.046,-.055,-.079,-.013,0])
        spread=curve(t,knots,[0,-.038,-.04,.024,.034,.048,.02,0])
    tilt(x,amp*push*(6 if hammer else 2),amp*yaw*.6,amp*roll*.28)
    g=grips(x,w);rear=o+m[:,:,1]*g[:,0,1,None]
    old=m.copy()
    m[:]=spin(pitch*amp,yaw*.4*amp,roll*.72*amp)@m
    rear+=np.column_stack([sign*push*(.022 if hammer else .083),-push*(.043 if hammer else .01),recoil])*amp[:,None]
    o[:]=rear-m[:,:,1]*g[:,0,1,None]
    return g[:,1,1]+spread*amp

def winding(u,pole):
    ref=mul(aim(u[:-1],u[1:]),pole[:-1])
    return np.r_[0.,np.cumsum(np.arctan2(dot(u[1:],np.cross(ref,pole[1:])),dot(ref,pole[1:])))]

def restore_bend(q,p,j,s,goal,sigma,free,base):
    origin=p[:,j-2]
    v=goal-origin;u=unit(v);d=np.maximum(norm(v),.002)
    a=(.24**2-.223**2+d*d)/(2*d)
    center=origin+u*a[:,None]
    h=np.sqrt((.24**2-a**2).clip(0))
    # Carry the existing swivel along the new arm chord. Filtering the
    # unwrapped bend avoids zero crossings and nearest-angle jumps.
    D=unit(base[:,j]-base[:,j-2])
    b=project(base[:,j-1]-base[:,j-2],D)
    b=mul(aim(D,u),b)
    angle=winding(u,b)
    b=rotate(u,b,fit(angle,sigma*1.27)-angle)
    mid=center+b*h[:,None]
    for k,v in [(j-2,mid-origin),(j-1,goal-mid)]:
        old=q[:,k].copy()
        frame=orientation(old,sigma)
        frame=aim(frame[:,:,0],v*s)@frame
        q[:,k]=frame

def smooth_arms(w,x,sigma,lead=None,only=False):
    h,q,o,m=x;orig=copy7(x);base=points(x);n=len(h)
    edge=np.minimum(np.arange(n),np.arange(n)[::-1])
    free=quint((edge-1)/5)
    if only or w.sword:
        for j,s in HANDS:restore_bend(q,base,j,s,base[:,j],sigma,free,base)
    else:
        # The target override changes the handle, never the anatomical reference.
        xref=orig
        if lead is not None:
            xref,lead=lead
            base=points(xref)
        g=grips(xref,w)
        if hasattr(w,"rails"):g=w.rails;del w.rails
        if lead is not None:g[:,1,1]=lead
        g[:,:,1]=fit(g[:,:,1],sigma*.84)
        if np.max(abs(g[:,1,[0,2]]))>.002:
            # Keep released palms separate but avoid a pop on the first open tick.
            for k in [0,2]:
                mask=abs(g[:,1,k])>.00012
                g[mask,1,k]=fit(g[:,1,k],sigma*.67)[mask]
        # Preserve any intentional open palm, including its sideways gap.
        body=[2,3,4,5,6,11,34]
        q[:,body]=orientation(q[:,body],sigma*.76)
        p=points(x)
        pivot=o+m[:,:,1]*g[:,0,1,None]
        m[:]=orientation(m,sigma*.75)
        pivot=fit(pivot-p[:,2],sigma)+p[:,2]
        o[:]=pivot-m[:,:,1]*g[:,0,1,None]
        offsets=[]
        for i,(j,s) in enumerate(HANDS):
            old=xref[1][:,j].copy()
            local=transpose(xref[3])@old
            # The local wrist articulation retains the authored grip and releases.
            wrist=m@orientation(local,sigma*1.12)
            q[:,j:j+16]=(wrist@transpose(q[:,j].copy()))[:,None]@q[:,j:j+16]
            offsets.append(mul(m,g[:,i])-off(wrist,s,w.radius))
        # Smoothly constrain both targets to the intersection of the arm spans.
        # Increase elbow reserve away from the two exact boundary tangents.
        for z in range(7):
            if z<4 and w.family in ('spear','banner'):
                axis=m[:,:,1]
                for node,radius in [(4,.143),(3,.144),(5,.114)]:
                    d=o-p[:,node]
                    away=d+axis*(-dot(d,axis)).clip(*w.ends)[:,None]
                    o[:]+=unit(away)*((radius-norm(away)).clip(0)*free)[:,None]
            for (j,s),a in zip(HANDS,offsets):
                v=o+a-p[:,j-2];d=norm(v)
                cap=.46299-.014*free
                err=(d-cap).clip(0)
                if z<3:err=np.logaddexp(0,(d-cap)*160)/160
                o[:]-=unit(v)*err[:,None]
            if z<3:o[:]=fit(o-p[:,2],sigma*.53)+p[:,2]
        for (j,s),offset in zip(HANDS,offsets):
            restore_bend(q,p,j,s,o+offset,sigma,free,base)
    for d,v in zip(x,orig):d[:2]=v[:2];d[-2:]=v[-2:]
    return x

def shape(w,x,e,amp=1.,s=3.85,only=False):
    y=copy7(x);n=size(x);lead=None
    if e['event'] and not w.sword and not w.light and amp>0:
        f=np.arange(n)
        weight=amp*quint((np.minimum(f,f[::-1])-1)/17)
        lead=(x,(heavy if w.spin else pole)(w,y,e,weight))
    return smooth_arms(w,y,s,lead,only)

from stance9 import support
from pose import solve as leg
from scipy.ndimage import distance_transform_edt

def settle(w,x,e,s=3.6):
    h,q,o,m=x;p,vs,f=support(x)
    shift=fit(h,s)-h
    if e['event'] and w.spin:
        # Lower into the load after the impact. The axe carries the body over
        # the receiving leg. The hammer sinks through the feet in a wider base.
        t=np.arange(len(h))
        r=e['route'];u=t-e['event']['tick']
        fade=quint((np.minimum(t,t[::-1])-1)/21)
        down=np.exp(-((u-16)/(24 if w.family=='hammer' else 19))**2)*fade
        load=np.exp(-((u+26)/22)**2)*fade
        if w.family=='hammer':
            shift[:,1]+=.022*load-.054*down
            shift[:,2]+=.032*down-.024*load
        else:
            sign=1 if 'left' in r or r.endswith('_l') else -1
            shift[:,0]+=sign*(.049*down-.034*load)
            shift[:,1]-=.018*down
            shift[:,2]+=.015*load-.024*down
    # Keep the ankles under load. During flight the shoe can follow the hip.
    t=np.arange(len(h))
    gate=quint((np.minimum(t,t[::-1])-1)/5)
    goals=[]
    for idx,j in enumerate(feet):
        v=vs[idx];gap=f[:,idx]
        flight=quint((gap-.013)/.085)
        drift=slips(v)
        low=np.maximum(gap[:-1],gap[1:])<.012
        # Distribute the inverse of the loaded material-point travel across
        # the unloaded interval. Retain fixed ports and the roll of the shoe.
        corr=np.zeros_like(h)
        for a,b in np.flatnonzero(np.diff(np.r_[0,low,0])).reshape(-1,2):
            if a<=1 and b>=len(h)-2:continue
            d=np.vstack([np.zeros(3),np.cumsum(drift[a:b],axis=0)])
            fix=d[-1] if b>=len(h)-2 else d[0] if a<=1 else d.mean(0)
            corr[a:b+1]=fix-d
        corr=fit(norm_limit(corr,.016)*gate[:,None],1.9)*.68
        corr[[0,1,-2,-1]]=0
        goal=p[:,j]+shift*flight[:,None]+corr
        goal[:,1]+=(-gap-.0001).clip(0)*gate
        goals.append(goal)
    for z in range(4):
        for j,g in zip(feet,goals):
            v=g-p[:,j-2]-shift
            cap=norm(POS[j]-POS[j-1])+norm(POS[j-1]-POS[j-2])-.0033
            shift+=unit(v)*(norm(v)-cap).clip(0)[:,None]
    shift[:,1]=np.maximum(shift[:,1],np.minimum(.0,.002-w.floor(x)))
    shift[[0,1,-2,-1]]=0
    for j,g in zip(feet,goals):
        old=q[:,j-2:j].copy()
        axis=unit(p[:,j]-p[:,j-2])
        hint=p[:,j-2]+shift+mul(aim(axis,g-p[:,j-2]-shift),p[:,j-1]-p[:,j-2])
        leg(q,j-2,p[:,j-2]+shift,g,hint)
        q[[0,1,-2,-1],j-2:j]=old[[0,1,-2,-1]]
    h+=shift;o+=shift

def fade_back(w,x,y,a):
    # Reconstruct both wrists on the rigid handle after a local change of path.
    z=copy7(x)
    h,q,o,m=z
    if w.sword:return x
    h[:]=y[0];q[:]=y[1]
    for j in UPPER:q[:,j]=blend(x[1][:,j],y[1][:,j],a)
    m[:]=blend(x[3],y[3],a)
    o[:]=h+mix(x[2]-x[0],y[2]-y[0],a)
    g=mix(grips(x,w),grips(y,w),a)
    p=points(z)
    for k in range(4):
        for i,(j,s) in enumerate(HANDS):
            v=o+mul(m,g[:,i])-off(q[:,j],s,w.radius)-p[:,j-2]
            o[:]-=unit(v)*(norm(v)-.46294).clip(0)[:,None]
    for i,(j,s) in enumerate(HANDS):
        target=o+mul(m,g[:,i])-off(q[:,j],s,w.radius)
        restore_bend(q,p,j,s,target,0,a,p)
    for dest,src in zip(z,y):dest[a==1]=src[a==1]
    for j in UPPER:q[a==0,j]=x[1][a==0,j]
    return z

def danger(w,x,y):
    mask=w.floor(y)<np.minimum(.0005,w.floor(x)-.00025)
    p=points(y);b=points(x)
    for j in (14,37):
        mask|=norm(p[:,j]-p[:,j-2])<np.minimum(.112,norm(b[:,j]-b[:,j-2])-.004)
        mask|=norm(np.diff(p[:,j-1],n=2,axis=0,prepend=p[:1,j-1],append=p[-1:,j-1]))>.044
    hits=collisions(w,y)
    if hits:
        old=collisions(w,x)
        for k,vals in hits.items():
            if len(old.get(k,()))>=len(vals):continue
            for i in vals:mask[i//2]=True
    mask[[0,1,-2,-1]]=False
    return mask

def refine(w,x,e):
    n=size(x)
    if n<9:return copy7(x)
    x=copy7(x)
    settle(w,x,e)
    y=shape(w,x,e,s=4.85 if e.get("combo") else 3.75)
    if not w.sword and not e.get('combo'):
        mask=danger(w,x,y)
        raw=y
        for _ in range(3):
            if not mask.any():break
            a=quint((distance_transform_edt(~mask)-3)/18.)
            # All siblings and the next cut must retain their two boundary keys.
            a[:2]=1;a[-2:]=1
            y=fade_back(w,x,raw,a)
            more=danger(w,x,y)
            if not more.any() or not (more&~mask).any():break
            mask|=more
    if w.sword and collisions(w,y):
        y=x
    if not w.sword and not e.get('combo'):
        # A second, short pass removes sharp swivel or wrist motion in the
        # regions returned to the contact-safe side of the longer trajectory.
        for span in [2.35,1.32]:
            z=smooth_arms(w,copy7(y),span)
            if w.floor(z).min()<min(.0005,w.floor(y).min()-.0001):continue
            if cost(w,z)<cost(w,y):
                y=z
                break
    for z,v in zip(y,x):z[:2]=v[:2];z[-2:]=v[-2:]
    return y

def extend_edges(w,x,left,right,gain=1.):
    # Preserve the outgoing motion over a moving support. Spread the measured
    # changes in direction and hand spacing over the whole clearance arc.
    y=copy7(x);n=size(x);edge=[0,1,-2,-1]
    new=cat(left,right)
    duration=np.clip(n*.157,6.8,13.5)*gain
    def shift(a,b):
        d=np.zeros_like(a);d[edge]=b-a[edge]
        return a+fit(d,duration)
    def spinshift(a,b):
        z=np.zeros(a.shape[:-1])
        z[edge]=R.from_matrix((b@transpose(a[edge])).reshape(-1,3,3)).as_rotvec().reshape(z[edge].shape)
        return R.from_rotvec(fit(z,duration).reshape(-1,3)).as_matrix().reshape(a.shape)@a
    h,q,o,m=y
    h[:]=shift(x[0],new[0])
    q[:]=spinshift(x[1],new[1])
    m[:]=spinshift(x[3],new[3])
    o[:]=shift(x[2]-x[0],new[2]-new[0])+h
    for a,b in zip(y,new):a[edge]=b
    # For the sword, use a rigid upper correction. Its H arm poses and
    # non-handle supports must remain on their own keyed contacts.
    if not w.sword:
        w.rails=shift(grips(x,w),grips(new,w))
        w.rails[:,0,[0,2]]=0.
        v=grips(x,w)
        mask=norm(v[:,1,[0,2]])<.00026
        w.rails[mask,1,0]=w.rails[mask,1,2]=0.
        w.rails[edge]=grips(new,w)
    if w.sword:
        y=copy7(x)
        y[2][:]+=h-y[0];y[0][:]=h
        y[1][:,7:11]=q[:,7:11];y[1][:,30:34]=q[:,30:34]
        for a,b in zip(y,new):a[edge]=b
    return y

def cost(w,x):
    p=points(x);q=x[1]
    body=norm(np.diff(p[:,[13,14,36,37]],axis=0,n=2)).max()*1e3
    jerk=norm(np.diff(p[:,[13,14,36,37]],axis=0,n=3)).max()*1e3
    arm=max(norm(omega(transpose(q[:,j-1])@q[:,j])).max()/120*57.3 for j in (14,37))
    tip=norm(np.diff(w.tip(x),n=2,axis=0)).max()*120
    hits=collisions(w,x)
    cross=len(set().union(*hits.values()))
    return jerk+body+arm+3*tip+cross*3+20*bool(cross)+max(0,.0001-w.floor(x).min())*3000

def connect_i(w,x,e,left,right):
    first=extend_edges(w,x,left,right)
    y=refine(w,first,e)
    if w.sword:return y
    if w.floor(y).min()>=.0008 and not collisions(w,y):return y
    best=cost(w,y)
    for gain,s in [(.71,2.95),(.48,1.62),(1.32,3.65)]:
        z=extend_edges(w,x,left,right,gain)
        settle(w,z,e)
        smooth_arms(w,z,s)
        score=cost(w,z)
        if score<best:best=score;y=z
        if best<25:break
    return y

