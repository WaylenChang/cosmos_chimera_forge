"""Narrower local boxes and an outward shoulder swivel to clear the other weapon."""
import numpy as np
from scipy.ndimage import gaussian_filter1d,maximum_filter1d
from motion import spin
from human import matrix,mul,quat
def parts(key):
    if 'shield' in key:return [(-.28,-.395,.07,.28,.395,.18),(-.025,-.10,-.02,.025,.10,.15)]
    if 'axe' in key:return [(-.021,-.22,-.021,.021,.7,.021),(-.04,.43,-.18,.04,.8,.24)]
    dagger='dagger' in key or '613' in key
    return [(-.025,-.136,-.026,.025,.1,.026),(-.03,.078,-.135,.03,.202,.135),
            (-.022,.18,-.068,.022,.56 if dagger else 1.17,.068)]
def bounds(key,o,m):
    for limits in parts(key):
        a,b=np.array(limits).reshape(2,3)
        yield o+mul(m,(a+b)/2),m,(b-a)/2
def overlap(A,B):
    ca,x,ra=A;cb,y,rb=B
    d=cb-ca
    r=x.swapaxes(1,2)@y
    ar=np.abs(r)+1e-8
    if not len(x):return np.zeros(0,bool)
    near=(np.abs(mul(x.swapaxes(1,2),d))<=ra+ar@rb).all(1)&(np.abs(mul(y.swapaxes(1,2),d))<=rb+ra@ar).all(1)
    if near.any():
        i=np.flatnonzero(near)
        axes=np.concatenate([np.cross(x[i,:,j,None],y[i],axis=1) for j in range(3)],axis=2)
        near[i]=(np.abs(d[i,None,:]@axes)[:,0]<=ra@np.abs(x[i].swapaxes(1,2)@axes)+rb@np.abs(y[i].swapaxes(1,2)@axes)+1e-8).all(1)
    return near
def check(A,B):
    return np.logical_or.reduce([overlap(x,y) for x in A for y in B])
def clear(q,p,items):
    keys=sorted(items)
    if len(keys)!=2:return
    k=next(x for x in keys if 'left' in x or 'shield' in x)
    if items[k][0,7]==0:return
    r=next(x for x in keys if x!=k)
    fixed=list(bounds(r,items[r][:,:3],matrix(items[r][:,3:7])))
    base=p[:,12]
    o=items[k][:,:3].copy();m=matrix(items[k][:,3:7])
    angle=np.zeros(len(q))
    for _ in range(3):
        for step in range(21):
            turn=spin(0,angle,0)
            bad=check(fixed,list(bounds(k,base+mul(turn,o-base),turn@m)))
            if not bad.any():break
            angle[bad]=np.minimum(82,angle[bad]+4)
        if not angle.any():return
        angle=gaussian_filter1d(maximum_filter1d(angle,15),4,mode='nearest')
    turn=spin(0,angle,0)
    q[:,12:30]=turn[:,None]@q[:,12:30]
    items[k][:,:3]=base+mul(turn,o-base)
    items[k][:,3:7]=quat(turn@m)
