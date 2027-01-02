"""Couple the two palms around the existing rigid handle. Keep impact and cut tangents."""
from common_l import *
from solver_k import d3fit

def carry(x,lo,hi,strength,turn=1.,bias=.5,weight=0.):
    p=points(x)
    y=copy7(x)
    h,q,o,m=y
    mask=(np.arange(len(h))>=lo)&(np.arange(len(h))<=hi)
    ref=m[(lo+hi)//2]
    rot=R.from_matrix(m@ref.T).as_rotvec()
    m[mask]=(R.from_rotvec(rot+turn*d3fit(rot,mask,strength)).as_matrix()@ref)[mask]
    # The parry and rear roll carry the weapon on a rapidly turning chest.
    # Constrain its local motion as well as the world-space path.
    if weight:
        c=p[:,4];v=x[1][:,4];u=transpose(v)
        local=u@x[3];rest=local[(lo+hi)//2]
        axis=R.from_matrix(local@rest.T).as_rotvec()
        bv=v@R.from_rotvec(axis+turn*d3fit(axis,mask,strength)).as_matrix()@rest
        m[mask]=(R.from_rotvec(weight*R.from_matrix(bv@transpose(m)).as_rotvec()).as_matrix()@m)[mask]
    spin=m@transpose(x[3])
    anchor=p[:,14]+bias*(p[:,37]-p[:,14])
    shift=d3fit(anchor,mask,strength)
    if weight:shift=(1-weight)*shift+weight*mul(v,d3fit(mul(u,anchor-c),mask,strength))
    def moved(v):return anchor+shift+mul(spin,v-anchor)
    o[:]=moved(x[2])
    for j,s in HANDS:
        goal=moved(p[:,j])
        assert norm(goal-p[:,j-2])[mask].max()<.46298
        restore_bend(q,p,j,s,goal,0,None,p)
        q[:,j:j+16]=spin[:,None]@x[1][:,j:j+16]
    for v,t in zip(y,x):v[~mask]=t[~mask]
    return y

def wrist(x,j,lo,hi,target):
    # The forearm's axial freedom can distribute pronation without rotating the
    # hand on the shaft. Use minimal deviations from the original twist speed.
    from scipy.optimize import minimize
    y=copy7(x);q=y[1];n=hi-lo+1
    rel=transpose(q[lo-1:hi+2,j-1])@q[lo-1:hi+2,j]
    vel=np.degrees(omega(rel))/120
    v=vel[:,0]
    print('wrist components',np.round(vel[norm(vel).argmax()],3),round(norm(vel).max(),3),flush=True)
    A=np.diff(np.vstack([np.zeros(n),np.eye(n),np.zeros(n)]),axis=0)
    bound=np.sqrt(np.maximum(.00001,target**2-dot(vel[:,1:],vel[:,1:])))
    M=.13*np.eye(n)+A.T@A+4*np.diff(A,axis=0).T@np.diff(A,axis=0)
    from scipy.optimize import LinearConstraint
    fit=minimize(lambda z:z@M@z,np.zeros(n),jac=lambda z:2*M@z,
       constraints=[LinearConstraint(A,v-bound,v+bound)],method='SLSQP',options={'ftol':1e-10})
    if not fit.success:raise ValueError(fit.message)
    degrees=fit.x
    print('roll degrees',round(abs(degrees).max(),4))
    q[lo:hi+1,j-1]=q[lo:hi+1,j-1]@R.from_rotvec(np.deg2rad(degrees)[:,None]*[1.,0,0]).as_matrix()
    return y

def swivel(x,j,center,amplitude,radius):
    y=copy7(x)
    t=np.arange(size(x))
    a=np.deg2rad(amplitude)*quint(1.-np.abs(t-center)/radius)
    bend(y,j,a)
    for v,u in zip(y,x):v[a==0]=u[a==0]
    return y

def wrist_peak(x,j):
    return np.degrees(norm(omega(transpose(x[1][:,j-1])@x[1][:,j]))).max()/120

def stats(w,z,e,t):
    a,_=measure(w,z,e)
    tt=slice(t-4,t+4);v=np.diff(w.tip(z),axis=0)*120
    return np.round([a['armJerkMm'],spikes(z)[t-5:t+3].max(),a['step'],a['elbow'],a['halfGripMm'],a['crossings'],a['velocity'],
                     norm(v[tt]).max(),norm(np.diff(v[tt],axis=0)).max(),a.get('angle',0)],3)

def distribute(x,j,lo,hi,target):
    # Split transverse rotation and pronation, holding both wrist transforms.
    from scipy.optimize import minimize
    n=hi-lo+1
    p=points(x);q=x[1]
    idx=slice(lo-1,hi+2)
    u=unit(p[idx,j]-p[idx,j-2])
    fore=q[idx,j-1]
    def rotations(d):
        ang=np.deg2rad(np.pad(d.reshape(2,n),((0,0),(1,1)))).T
        return R.from_rotvec(u*ang[:,0,None]).as_matrix()@fore@R.from_rotvec(ang[:,1,None]*[1.,0,0]).as_matrix()
    def condition(d):
        v=transpose(rotations(d))@q[idx,j]
        return target-np.degrees(norm(omega(v)))/120
    I=np.eye(n);A=np.diff(np.vstack([np.zeros((2,n)),I,np.zeros((2,n))]),axis=0)
    C=np.diff(A,axis=0);D=np.diff(C,axis=0)
    M=.04*I+A.T@A+1.5*C.T@C+8*D.T@D
    M=np.kron(np.diag([2,1]),M)
    res=minimize(lambda z:z@M@z,np.zeros(2*n),jac=lambda z:2*M@z,
        constraints=[dict(type='ineq',fun=condition)],method='SLSQP',bounds=[(-2,2)]*(2*n),options={'ftol':1e-9,'maxiter':80})
    if not res.success:raise ValueError(res.message)
    a,b=res.x.reshape(2,n)
    print('elbow and roll corrections',np.max(abs(a)),np.max(abs(b)),flush=True)
    y=copy7(x);t=slice(lo,hi+1)
    y[1][t,j-2]=R.from_rotvec(u[1:-1]*np.deg2rad(a[:,None])).as_matrix()@q[t,j-2]
    y[1][t,j-1]=rotations(res.x)[1:-1]
    assert norm(points(y)[:,j]-p[:,j]).max()<1e-7
    return y
