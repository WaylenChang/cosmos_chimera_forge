"""Transfer load through foot IK without retiming the hips or the strikes."""
from action_ad import *
from scipy.linalg import solveh_banded
from scipy.ndimage import gaussian_filter1d
def measure(p,q,j):
    y,v=shoes(p,q,j)
    return np.sum(norm(v[:,[0,2]])*(np.maximum(y[1:],y[:-1])<.012))
def placed(q,h,j):
    l=signfix(quat(unpack_q(q)))
    z=np.zeros((len(h)*2-1,*l.shape[1:]))
    z[::2]=l;z[1::2]=(l[1:]+l[:-1])/2
    b=np.zeros((len(z),3));b[::2]=h;b[1::2]=(h[1:]+h[:-1])/2
    qs=world(matrix(z))
    p=fk(qs,b)
    return measure(p,qs,j),shoes(p,qs,j)[0].min()
def soften(q,h,j,start,end,r):
    # Rotate the thigh about the support line and let the heel roll
    # progressively onto the ball. Preserve the exact loaded footprint.
    p=fk(q,h);y,step=shoes(p,q,j)
    x=np.arange(len(h));weight=smoothstep((x-start)/12)*smoothstep((end-x)/12)
    local=signfix(quat(unpack_q(q)));b=local[:,j-2:j+2]
    local[:,j-2:j+2]=mix(b,gaussian_filter1d(b,r,axis=0),weight)
    v=world(matrix(local));raw=fk(v,h)
    g=raw[:,j].copy();low,_=shoes(raw,v,j)
    g[:,1]+=y-low
    swivel(v,raw,j-2,g)
    pose=fk(v,h)
    goal=pose[:,j]+slip_correct(pose,v,j)
    swivel(v,pose,j-2,goal)
    return v
def turns(s,q,h,it,c):
    # Preserve the actual AC blade and body paths including waist lead.
    a=c['event']['tick']
    for j in [9,32]:
        base=placed(q,h,j)[0]
        best=base;selected=q
        for r in [1.75,2.8,4.]:
            v=soften(q,h,j,a-82,a+110,r)
            z,low=placed(v,h,j)
            if z<best and low>.0007 and norm(fk(v,h)[:,j-1]-fk(q,h)[:,j-1]).max()<.06:
                selected=v;best=z
        q[:,j-2:j+2]=selected[:,j-2:j+2]

def relax(q,h,j,hz):
    # Solve for a slowly varying foot offset. The derivative fights slip
    # on loaded intervals and relaxes during free swing. Keep seam tangents.
    p=fk(q,h);y,step=shoes(p,q,j)
    n=len(h);a=np.arange(n)
    w=smoothstep((.018-np.maximum(y[1:],y[:-1]))/.007)
    if not w.any():return np.zeros_like(h)
    matrix0=np.zeros((3,n));matrix0[0]=.00005+.00025*(y>.025)
    matrix0[0,np.minimum(a,n-1-a)<=hz]=1e5
    d2=.022*hz**2
    for i,b in enumerate((1,-2,1)):
        for k,e in enumerate((1,-2,1)):
            if i>=k:matrix0[i-k,k:k+n-2]+=b*e*d2
    matrix0[0,:-1]+=w;matrix0[0,1:]+=w;matrix0[1,:-1]-=w
    rhs=np.zeros_like(h);inc=step*w[:,None]*[1,0,1];rhs[:-1]+=inc;rhs[1:]-=inc
    f=solveh_banded(matrix0,rhs,lower=True)
    f[np.minimum(a,n-1-a)<=hz]=0
    return f*np.minimum(1,.038/np.maximum(norm(f),1e-8))[:,None]
def resolve(x,hz):
    h=x[:,:3].astype(float)
    q=world(matrix(x[:,3:215].astype(float).reshape(-1,N,4)))
    p=fk(q,h)
    def maxstep(v):
        return np.degrees(np.arccos(np.clip((np.trace(v[1:]@transpose(v[:-1]),axis1=2,axis2=3)-1)/2,-1,1))).max()
    for j in (9,32):
        prev=measure(p,q,j)
        if prev<.001:continue
        off=relax(q,h,j,hz)
        if norm(off).max()<.0001:continue
        limit=maxstep(unpack_q(q)[:,j-2:j+1])
        for f in (1,.62,.32):
            v=q.copy();swivel(v,p,j-2,p[:,j]+off*f)
            fixed=norm(off)<1e-7
            v[fixed,j-2:j]=q[fixed,j-2:j]
            new=fk(v,h)
            if shoes(new,v,j)[0].min()<.0005 or measure(new,v,j)>=prev*.96:continue
            loc=unpack_q(v)[:,j-2:j+1]
            if maxstep(loc)>limit+1.2/hz:continue
            if norm(np.diff(new[::hz,j-1]-p[::hz,j-1],axis=0,n=2)).max()>.006:continue
            col=3+4*(j-2)
            before=x[:,col:col+12].reshape(-1,3,4)
            joint=quat(loc)
            joint*=np.where((joint*before).sum(-1,keepdims=True)<0,-1,1)
            x[~fixed,col:col+12]=joint[~fixed].reshape(-1,12)
            break
    return x
