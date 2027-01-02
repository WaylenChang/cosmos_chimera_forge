"""Clearance on unchanged cut times. Units are metres and radians."""
from common_j import *
from arm_screen import FILTER,sosfiltfilt
from scipy.ndimage import distance_transform_edt

def high(x):
    p=points(x);q=x[1]
    local=mul(transpose(q[:,4])[:,None],p[:,[13,14,36,37]]-p[:,None,4])
    return np.mean(sosfiltfilt(FILTER,local,axis=0,padlen=10)**2)**.5*1732.0508075688772

def weight(t0,t1,locked,n,span):
    t=np.arange(n)
    dist=(np.maximum(t0-t,t-t1)).clip(0)
    free=distance_transform_edt(~locked)
    reach=min(span,max(3,np.min(free[int(t0):int(np.ceil(t1))+1])+2))
    gain=quint(free/reach)*quint(1-dist/span)
    return gain

def palm(w,x,env,slide,roll,turn):
    """Rotate the rear palm and fingers together on the cylinder, then reconstruct both arm segments."""
    y=copy7(x);h,q,o,m=y;p=points(x);axis=m[:,:,1]
    u=R.from_rotvec(axis*(roll*env)[:,None]).as_matrix()
    end=o+mul(u,p[:,14]-o)+axis*(env*slide)[:,None]
    q[:,14:30]=u[:,None]@q[:,14:30]
    if norm(end-p[:,12]).max()>.46299:return None
    restore_bend(q,p,14,1,end,0,env,p)
    if turn:bend(y,14,env*turn)
    q[env==0]=x[1][env==0]
    return y

def tuck(x,env,angle,kind):
    """Move the knee about the hip-ankle chord, or carry both grips about the shoulder line."""
    y=copy7(x);p=points(x);q=y[1]
    if kind==0:bend(y,9,angle*env)
    if kind==1:
        u=unit(p[:,12]-p[:,35]);rot=R.from_rotvec(u*(angle*env)[:,None]).as_matrix()
        ids=np.r_[12:30,35:53]
        q[:,ids]=rot[:,None]@q[:,ids]
        y[2][:]=p[:,12]+mul(rot,y[2]-p[:,12])
        y[3][:]=rot@y[3]
    if kind>=2:
        rotate_upper(y,np.eye(3)[kind-2]*env[:,None]*angle)
    return y

def score(w,x):
    p=points(x);q=x[1]
    changes=[np.rad2deg(norm(omega(transpose(q[:,j-1])@q[:,j])).max()/120) for j in (14,37)]
    da=norm(np.diff(p[:,[8,13,14,36,37]],n=2,axis=0)).max()*1000
    tip=norm(np.diff(w.tip(x),n=2,axis=0)).max()*120
    return np.array([high(x),max(changes),da,tip])

def steer(w,x,env,angle,shift,fixed=None):
    """Keep the butt on the outside of the forearm through a change of line."""
    h,q,o,m=x;p=points(x);a=m[:,:,1]
    rear=p[:,14]+off(q[:,14],1,w.radius)
    v=unit(p[:,14]-rear)
    axis=np.cross(a,v)
    if fixed is not None:axis=axis[fixed]
    r=R.from_rotvec(axis*(angle*env)[:,None]).as_matrix()
    y=copy7(x);z=y[1]
    if angle:
        pivot=rear+shift*a
        y[2][:]=pivot+mul(r,o-pivot)
        y[3][:]=r@m
    else:
        # In a tucked roll the leg threads past the physical butt. Carry the
        # shaft through the palms, sharing the travel with the arms.
        local=np.array(shift)
        y[2][:]=o+mul(m,local)*env[:,None]
    axis=y[3][:,:,1]
    for i,(j,s) in enumerate(HANDS):
        z[:,j:j+16]=r[:,None]@q[:,j:j+16]
        end=y[2]+mul(r,p[:,j]-o)
        if not angle:end-=axis*(env*(min(shift[1],.048) if i==0 else shift[1]))[:,None]
        d=norm(end-p[:,j-2])
        if (d>.46295).any() or (d<.049).any():return None
        restore_bend(z,p,j,s,end,0,env,p)
    for u,b in zip(y,x):u[env==0]=b[env==0]
    return y

def resolve(w,x,k,locked,tag,frames):
    a=min(frames)*.5;b=max(frames)*.5
    region=slice(max(0,int(a)-29),min(size(x),int(b)+31))
    y=part(x,region);lo=region.start;n=size(y)
    env=weight(a-lo,b-lo,locked[region],n,22)
    if not env.any():return x,'locked'
    old=score(w,y);center=round((a+b)*.5)-lo
    best=None;chosen=None;val=1e9;success=0
    arm='Arm' in tag
    if arm:
        # Keep local corrections gradual at a moving exit. Try a fixed swing
        # plane as well as one that follows the rear palm through a turnover.
        options=[('palm',-.018,0,0),('palm',.024,0,0),('palm',0,.18,0),('palm',-.022,0,.27)]
        for theta in [.06,.095,.125,.165,.21,.245,.28,.33]:
            for offset in [.2,.135,.32,.075]:
                options.extend([('steer',theta,offset,center),('steer',theta,offset,None)])
    elif 'LowerLeg' in tag:
        options=[('knee',.053,0),('knee',-.053,0),('knee',.13,0),('knee',-.13,0)]
    else:
        options=[('steer',0,(0,slide,roll)) for slide in (.12,.135,.147,.158) for roll in (0,.04,.065)]
    for j,(mode,*params) in enumerate(options):
        z={'knee':tuck,'steer':steer,'palm':palm}[mode](*([] if mode=='knee' else [w]),y,env,*params)
        if z is None:continue
        if w.floor(z).min()<min(.001,w.floor(y).min()-.00012):continue
        if arm:
            g=grips(z,w)[:,:,1]
            if np.min(g[:,0])<w.ends[0]+.039 or np.min(g[:,1]-g[:,0])<.082:continue
        hits=collisions(w,z)
        if hits:continue
        delta=score(w,z)-old
        travel=norm(points(z)[:,[8,13,14,37]]-points(y)[:,[8,13,14,37]]).max()*1000
        penalty=np.maximum(delta,0)@[105,7,1.3,11]+travel*.13
        if penalty<val:
            val=penalty;chosen=[mode,params];best=z
        success+=1
        if val<6 or (success>=6 and val<23) or success>=22:break
    if best is None:return x,'unresolved'
    out=copy7(x)
    for u,v in zip(out,best):u[region]=v
    return out,chosen

def correct(w,x,k,locks):
    log=[]
    for tag,frames in collisions(w,x).items():
        x,decision=resolve(w,x,k,locks,tag,frames)
        log.append([tag,decision])
    return x,log

