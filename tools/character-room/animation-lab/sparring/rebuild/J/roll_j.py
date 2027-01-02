"""Solve support material drift at native and half frames with immutable cuts."""
from common_j import *
from scipy.linalg import solveh_banded

def weighted_plant(row,locks,cap,k):
    v,mask,ix,gap=row
    n=len(locks)
    m=mask.reshape(n-1,2).sum(1)
    # Half a native displacement acts on each half step. Unloaded intervals
    # absorb the displacement needed to preserve both ends of the route.
    drift=(slips(v,ix)*mask[:,None]).reshape(n-1,2,3).sum(1)*2/np.maximum(m,1)[:,None]
    weighted=np.where(m>0,.5*m,.002)
    A=np.zeros((3,n))
    A[0]=.00003
    A[0,locks]+=1e9
    A[0,1:]+=weighted;A[0,:-1]+=weighted
    A[1,:-1]=-weighted
    A[0,2:]+=k;A[0,1:-1]+=4*k;A[0,:-2]+=k
    A[1,1:-1]-=2*k;A[1,:-2]-=2*k;A[2,:-2]+=k
    rhs=np.zeros((n,3))
    rhs[:-1]+=drift*weighted[:,None];rhs[1:]-=drift*weighted[:,None]
    d=solveh_banded(A,rhs,lower=True);d[locks]=0
    return norm_limit(d,cap)


from support_j import travel

def plant(x,f,p,j,locks,k,cap=.32):
    delta=weighted_plant(f,locks,cap,k)
    y=copy7(x);q=y[1]
    hip=p[:,j-2];tip=p[:,j]
    goal=tip+delta
    hint=hip+mul(aim(tip-hip,goal-hip),p[:,j-1]-hip)
    leg(q,j-2,hip,goal,hint)
    frozen=locks|(norm(delta)<1e-7)
    q[frozen,j-2:j]=x[1][frozen,j-2:j]
    return y
def excursion(p,j):
    d=np.diff(p[:,j-1:j+1],axis=0)
    return np.array([norm(np.diff(d,axis=0,n=i)).max()*1000 for i in (0,1,2)])
if __name__=='__main__':
    w=config('axe_2h');x,e=read(w,'evade',True)
    p=points(x);f=footprint(*dense(x)[:2])[1]
    locks=np.zeros(len(p),bool);locks[:2]=locks[83:85]=locks[-2:]=True
    print('I/J',excursion(p,32).round(2),np.round(travel(f,f),4))
    for k in [.05,.25,.5,1.,2.,4.,8.,16.]:
        y=plant(x,f,p,32,locks,k)
        t=travel(footprint(*dense(y)[:2])[1],f)
        print(k,excursion(points(y),32).round(2),(np.array(t)*1000).round(2),collisions(w,y))
