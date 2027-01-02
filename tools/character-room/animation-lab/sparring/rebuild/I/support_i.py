"""Constrain the final support pass to the clearances and exact queued ports."""
from path_i import *
from scipy.ndimage import maximum_filter1d
from scipy.linalg import solveh_banded

def planted(v,f,locks):
    n=len(f)
    drift=slips(v)
    weighted=np.where(np.maximum(f[1:],f[:-1])<.012,1.,.0015)
    # Minimize material velocity while loaded and take up the residual in flight.
    # The cut and its two tangent samples remain exact.
    A=np.zeros((3,n))
    A[0]=.00036
    A[0,locks]+=1e9
    A[0,1:]+=weighted;A[0,:-1]+=weighted
    A[1,:-1]=-weighted
    k=.008
    A[0,2:]+=k;A[0,1:-1]+=4*k;A[0,:-2]+=k
    A[1,1:-1]-=2*k;A[1,:-2]-=2*k;A[2,:-2]+=k
    rhs=np.zeros((n,3))
    rhs[:-1]+=drift*weighted[:,None];rhs[1:]-=drift*weighted[:,None]
    d=solveh_banded(A,rhs,lower=True);d[locks]=0
    return norm_limit(d,.045)

def raised(x,w,locked):
    y=copy7(x)
    for _ in range(6):
        floor=w.floor(y)
        t=int(floor.argmin())
        if floor[t]>.0008:break
        o,m=y[2:]
        v=o[t]+m[t]@w.hull[np.argmin(w.hull@m[t,1])]-points(y)[t,2]
        normal=np.cross(v,[0,1,0])
        amount=(.002-floor[t])/max(.25,norm(normal))
        # Anticipate a low point just after the cut with a short lift and
        # a longer release. Both boundary velocities are inherited.
        u=np.arange(len(floor))
        a=np.exp(-((u-t)/11.)**2)
        a*=1-np.exp(-.16*distance_transform_edt(~locked)**2)
        if a[t]<1e-6:break
        rotate_upper(y,(a*min(.065,amount/a[t]))[:,None]*unit(normal))
    return y

def bootcost(v):
    f=v[:,:,1].min(1);m=np.maximum(f[1:],f[:-1])<=.012
    return norm(slips(v))[m].sum()+max(0,-.0005-f.min())*8

def finish(w,x,locks,e,row):
    if row['floorMm']<.4 and not w.sword:
        z=raised(x,w,locks)
        if w.floor(z).min()>w.floor(x).min() and not set(collisions(w,z)).difference(row['pairs']):x=z
    if row['hipAccelMm']<6 and row['slip']<.9 and row['soleMm']>-.5:return x
    h,q,o,m=x;n=len(h);p,vs,f=support(x)
    shift=np.zeros_like(h)
    if row['hipAccelMm']>6:
        a=np.flatnonzero(locks)
        for i,j in zip(a,a[1:]):
            if j-i<8:continue
            z=h[i-1:j+2];shift[i-1:j+2]=fit(z,2.8)-z
        shift[locks]=0
        shift[:,1]=np.maximum(shift[:,1],np.minimum(.0,.0008-w.floor(x)))
    y=copy7(x);y[0][:]+=shift;y[2][:]+=shift
    for ix,j in enumerate(feet):
        v=vs[ix];gap=f[:,ix];goal=p[:,j]
        load=planted(v,gap,locks)
        correction=quint((gap-.013)/.065)[:,None]*shift
        correction[:,1]+=maximum_filter1d((.00045-gap).clip(0),3)*quint(distance_transform_edt(~locks)/3.)
        correction[locks]=0
        best=float('inf');winner=None
        for scale in [1.,.5,0.]:
            q1=y[1];q1[:,j-2:j]=q[:,j-2:j]
            before=p[:,j-2];after=before+shift
            z=goal+correction+scale*load
            pole=after+mul(aim(goal-before,z-after),p[:,j-1]-before)
            leg(q1,j-2,after,z,pole)
            q1[locks,j-2:j]=q[locks,j-2:j]
            vp=shoe(points(y),q1,j)
            score=bootcost(vp)
            if score<best:best=score;winner=q1[:,j-2:j].copy()
            if score<.00015:break
        y[1][:,j-2:j]=winner
        if best>bootcost(v)+.0003 and not shift.any():y[1][:,j-2:j]=q[:,j-2:j]
    _,vs2,f2=support(y)
    if f2.min()<min(-.0006,f.min()-.0001):return x
    if max(map(bootcost,vs2))>max(map(bootcost,vs))+.00035:return x
    if (w.spin or row['floorMm']<120 or row['crossings']) and len(set().union(*collisions(w,y).values()))>row['crossings']:return x
    return y

