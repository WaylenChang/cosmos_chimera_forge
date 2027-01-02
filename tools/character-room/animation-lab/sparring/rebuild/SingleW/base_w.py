"""Shared skeleton, asset names and immutable controls."""
from pathlib import Path
import sys
HERE_W=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE_W.parent/'SingleQ'))
sys.path.insert(1,str(HERE_W.parent))
from bake import *
W=OUT/'SingleW'
def unpack_q(q):
    out=q.copy()
    out[:,1:]=transpose(q[:,PARENTS[1:]])@q[:,1:]
    return out
def world(l):
    q=l.copy()
    for j in range(1,N):q[:,j]=q[:,PARENTS[j]]@l[:,j]
    return q
def vertices(j):
    return BODY['POSITION'][BODY['JOINTS_0'][:,0]==j]-POS[j]
def signfix(x):
    y=x.copy()
    y[1:]*=np.cumprod(np.where((x[1:]*x[:-1]).sum(-1)<0,-1,1),axis=0)[...,None]
    return y
def unitq(x):return x/np.maximum(1e-9,np.linalg.norm(x,axis=-1,keepdims=True))
def dagger(k):return '605dagger' in k or '613' in k
def seat(sign,key):return [sign*.052,-.041 if dagger(key) else -.026,0.]
def digits_w(q,j,s,f):
    table=lookup(s)
    u=f.clip(0,1)*(len(table)-1);i=np.minimum(u.astype(int),len(table)-2)
    q[:,j+1:j+16]=q[:,j,None]@matrix(mix(table[i],table[i+1],u-i))
@lru_cache(2)
def lookup(s):return np.load(W/('grasp%d.npy'%s))
