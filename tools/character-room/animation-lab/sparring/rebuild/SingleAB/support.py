"""Resolve trailing support inside changed bridges. Never move the upper rig."""
from movement import *
def adjust(x,rate):
    z=x.astype(float);h=z[:,:3]
    l=matrix(z[:,3:215].reshape(-1,N,4))
    q=world(l);p=fk(q,h)
    n=len(q);u=np.arange(n)
    envelope=smoothstep((np.minimum(u,n-1-u)/rate-1)/4)
    out=x.copy()
    def speed(v):
        return np.rad2deg(np.arccos(((np.trace(v[1:]@transpose(v[:-1]),axis1=2,axis2=3)-1)/2).clip(-1,1))).max()
    for j in [9,32]:
        y,d=shoes(p,q,j)
        on=np.maximum(y[:-1],y[1:])<.012
        def slip(d):return norm(d[on][:,[0,2]]).sum()
        if slip(d)<.0007:continue
        offset=slip_correct(p,q,j)*envelope[:,None]
        offset=gauss(offset,rate*.70,axis=0,mode='nearest')*envelope[:,None]
        # Use only the ankle residual. Bound correction torque at the hip
        # and leave the crop tangents and every prop sample untouched.
        offset*=np.minimum(1.,.024/np.maximum(1e-10,norm(offset)))[:,None]
        a=speed(l[:,j-2:j+1])
        for k in [.95,.57,.30]:
            r=q.copy();swivel(r,p,j-2,p[:,j]+k*offset)
            ids=norm(offset)<1e-8
            r[ids,j-2:j]=q[ids,j-2:j]
            new=fk(r,h);b,v=shoes(new,r,j)
            if b.min()<min(.00065,y.min()-.00002) or slip(v)>=slip(d)*.98:continue
            local=unpack_q(r)[:,j-2:j+1]
            if speed(local)>a+.8/rate:continue
            if norm(np.diff(new[::rate,j-1]-p[::rate,j-1],n=2,axis=0)).max()>.007:continue
            first=3+4*(j-2)
            prev=x[~ids,first:first+12].reshape(-1,3,4)
            turn=quat(local[~ids])
            turn*=np.where((turn*prev).sum(-1,keepdims=True)<0,-1,1)
            out[~ids,first:first+12]=turn.reshape(-1,12)
            break
    return out
