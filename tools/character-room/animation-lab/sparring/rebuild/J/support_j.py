"""Solve support material drift at native and half frames with immutable cuts."""
from common_j import *
from scipy.linalg import solveh_banded

def planted(row,locks,cap):
    v,mask,ix,gap=row
    n=len(locks)
    m=mask.reshape(n-1,2).sum(1)
    # Half a native displacement acts on each half step. Unloaded intervals
    # absorb the displacement needed to preserve both ends of the route.
    drift=(slips(v,ix)*mask[:,None]).reshape(n-1,2,3).sum(1)*2/np.maximum(m,1)[:,None]
    weighted=np.where(m>0,.5*m,.002)
    A=np.zeros((3,n))
    A[0]=.00009
    A[0,locks]+=1e9
    A[0,1:]+=weighted;A[0,:-1]+=weighted
    A[1,:-1]=-weighted
    k=.015
    A[0,2:]+=k;A[0,1:-1]+=4*k;A[0,:-2]+=k
    A[1,1:-1]-=2*k;A[1,:-2]-=2*k;A[2,:-2]+=k
    rhs=np.zeros((n,3))
    rhs[:-1]+=drift*weighted[:,None];rhs[1:]-=drift*weighted[:,None]
    d=solveh_banded(A,rhs,lower=True);d[locks]=0
    return norm_limit(d,cap)

def travel(f,ref):
    v,mask,ix,gap=f;_,fixed,anchor,_=ref
    act=norm(slips(v,ix))*mask
    prev=norm(slips(v,anchor))*fixed
    return max(act.sum(),prev.sum()),max(act.max(),prev.max()),gap.min()

def settle(w,x,locks,e,r):
    if w.sword and e['route'] in ('adv_run','adv_walk','adv_sneak'):return x
    if r['slip']<.26:return x
    y=copy7(x);p=points(x)
    f=footprint(*dense(x)[:2])
    cap=.032 if e.get('combo') else .082
    for i,j in enumerate(feet):
        old=travel(f[i],f[i])
        if old[0]<.00018:continue
        delta=planted(f[i],locks,cap)
        if norm(delta).max()<.00002:continue
        # Guard the swing through toe release and avoid a knee whip when
        # the old ankle was close to extension.
        d=norm(np.diff(delta,axis=0,n=2)).max()
        scale=min(1.,.0045/max(d,1e-9))
        hip=p[:,j-2];tip=p[:,j]
        def peak(a):return norm(np.diff(a[:,j-1:j+1],axis=0,n=2)).max()
        acc=peak(p)
        for amount in (scale,.4*scale):
            q=y[1];q[:,j-2:j]=x[1][:,j-2:j]
            goal=tip+amount*delta
            hint=hip+mul(aim(tip-hip,goal-hip),p[:,j-1]-hip)
            leg(q,j-2,hip,goal,hint)
            frozen=locks|(norm(delta)<1e-7)
            q[frozen,j-2:j]=x[1][frozen,j-2:j]
            if peak(points(y))>max(.004,acc*1.12+.0006):continue
            ff=footprint(*dense(y)[:2])[i]
            new=travel(ff,f[i])
            if new[0]<old[0]-.00001 and new[1]<=old[1]+.00015 and new[2]>=min(-.0005,old[2]-.00006):break
        else:y[1][:,j-2:j]=x[1][:,j-2:j]
    if (r['floorMm']<165 or w.spin or r['crossings']) and collisions(w,y):return x
    return y
