"""Mass proxy shared by the transfer solver and the readback ledger."""
from base_y import *
from force import support_shift
from scipy.linalg import solveh_banded
from functools import lru_cache

def barycenter(p,it):
    weights={1:10.,2:6.,3:9.,4:5.,6:4.6}
    for i in (7,30):
        for j,m in enumerate([3.,4.5,2.7,.7,.5,1.1,1.25,.75]):weights[i+j]=m
    total=sum(weights.values())
    body=sum(p[:,j]*m for j,m in weights.items())
    for k,v in it.items():
        mass,lever=(.34,.17) if dagger(k) else (1.66,.57) if 'axe' in k else (2.9,.0) if 'shield' in k else (1.13,.38)
        center=v[:,:3]+lever*matrix(v[:,3:7])[:,:,1]
        m=mass*v[:,7:8]
        body+=center*m;total=total+m
    return body/total
@lru_cache(None)
def system(n):
    # Enforce both cut positions, velocities and adjacent keys as hard
    # boundary data. Solve the interior mass trajectory for minimum jerk.
    d=np.diff(np.eye(n),n=3,axis=0)
    m=d.T@d
    a=np.eye(n)+8500*m
    b=a[4:-4,4:-4]
    return np.array([np.pad(np.diag(b,-i),(0,i)) for i in range(4)]),-8500*m[4:-4]
def carry_load(q,h,it):
    n=len(q);p=fk(q,h)
    mass=barycenter(p,it)
    lhs,rhs=system(n)
    step=np.zeros_like(h)
    step[4:-4]=solveh_banded(lhs,rhs@mass,lower=True)
    step*=min(1,.021/max(1.e-9,norm(step).max()))
    saved=q.copy();base=h.copy()
    oldjerk=norm(np.diff(mass[::2],n=3,axis=0))
    for gain in [1.,.55]:
        shift=support_shift(q,h,step*gain)
        props={k:np.column_stack((v[:,:3]+shift,v[:,3:])) for k,v in it.items()}
        curve=barycenter(fk(q,h),props)
        new=norm(np.diff(curve[::2],n=3,axis=0))
        hip0=norm(np.diff(base[::2],axis=0,n=3)).max()
        hip1=norm(np.diff(h[::2],axis=0,n=3)).max()
        if hip1<=max(.003,hip0+.0003) and new.max()<=oldjerk.max()+1.e-7 and np.dot(new,new)<np.dot(oldjerk,oldjerk):
            for k in it:it[k][:,:3]+=shift
            return
        q[:]=saved;h[:]=base

