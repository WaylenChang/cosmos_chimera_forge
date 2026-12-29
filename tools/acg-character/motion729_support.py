"""Reconstruct the supporting leg from fitted 723 foot contacts and original CMU timing."""

from pathlib import Path
import csv
import json
import sys
from hashlib import sha256
import numpy as np
from motion720_support import ROOT, BONES, h, tracks, soles, slip, norm, align, basis, local, matrix, ang, R, contacts, order_all, points, groups, hits
from motion702_body import token
from motion430_stage import require

SRC = ROOT / "astraArt18/fitting/motion723/amemori_sumiha.glb"
OUT = ROOT / "motion729"

def setup():
    raw,d,a=h.read(SRC)
    require(sha256(raw).hexdigest()==json.loads((SRC.parent/"723.json").read_bytes())["inputs"][SRC.name],"723")
    order,inv,_=h.rig(d,a)
    order_all(d,order)
    cases={}
    for f in sorted((ROOT/"motion720/body").glob("*.npz")):
        k=f.stem
        t,q=tracks(d,a,k)
        cases[k]=(t,q)
    require(len(cases)==5,"roll set")
    def pose(q):
        return h.pose(d["nodes"],order,q,len(q["RightFoot","rotation"]))
    return pose,inv,cases,contacts(d,a)

def smooth(u):
    u=np.clip(u,0,1)
    return u*u*(3-2*u)

def leg(m,q,target,G,t):
    A,B,C=[m[k][:,:3,3] for k in BONES]
    ma,mb=[matrix(m[k]) for k in BONES[:2]]
    L,K=norm(B-A),norm(C-B)
    r=norm(target-A)
    require((r-L-K)[t:].max()<-0.004,"leg reach")
    ray=(target-A)/r[:,None]
    d=(L**2+r**2-K**2)/(2*r)
    pole=align(C-A,target-A).apply(B-A)
    pole-=ray*np.sum(ray*pole,axis=1)[:,None]
    knee=A+ray*d[:,None]+pole/norm(pole)[:,None]*np.sqrt(np.maximum(0,L**2-d**2))[:,None]
    W=basis(knee-A,target-knee)*basis(B-A,C-B).inv()*ma
    V=basis(target-knee,knee-A)*basis(C-B,B-A).inv()*mb
    out={}
    for k,prev,now in [(BONES[0],matrix(m["Hips"]),W),(BONES[1],W,V),(BONES[2],V,G)]:
        key=(k,"rotation")
        out[key]=local(prev,now,q[key])
        out[key][:t]=q[key][:t]
    return out

def fit(m,q,inv,x,k,start,weight,lean,cap,lock=0.0,goal=None,bank=0):
    U=soles(m,inv,x)["Right"]
    n=len(U)
    f=np.arange(n)
    a=66 if n==81 else 52
    t=a-start
    C=m["RightFoot"][:,:3,3]
    # Reduce toe loading only during late recovery, in the shoe frame.
    G=matrix(m["RightFoot"])
    ref=R.from_matrix(inv["RightFoot"][:3,:3])
    change=smooth((f-a)/(n-a-1))
    G=G*ref*R.from_euler("x",-lean*change[:,None],degrees=True)*R.from_euler("z",bank*change[:,None],degrees=True)*ref.inv()
    shift=(G*matrix(m["RightFoot"]).inv()).as_matrix()
    V=(U-C[:,None,:])@shift.transpose(0,2,1)+C[:,None,:]
    floor=V[:,:,1].min(1)
    target=C.copy()
    target[:,1]+=U[:,:,1].min(1)-floor
    # Follow the same material point through a support interval even while pivoting.
    S=np.eye(n)[:,t+1:]
    D=np.diff(S,axis=0)
    H=np.diff(D,axis=0)
    y=U[:,:,1].min(1)
    contact=smooth((f[1:]-t)/(start-5))*np.clip((.048-np.minimum(y[1:],y[:-1]))/.032,0,1)
    lag=slip(V)
    A=[D*contact[:,None],S*weight,H*1.38,np.diff(H,axis=0)*.65,S[-1:]*lock]
    Z=[-lag*contact[:,None]]+[np.zeros((len(b),2)) for b in A[1:]]
    if goal is not None:
        Z[-1][0]=np.array(goal)*lock
    delta=S@np.linalg.lstsq(np.vstack(A),np.vstack(Z),rcond=None)[0]
    delta*=min(1,cap/norm(delta).max())
    target[:,[0,2]]+=delta
    return leg(m,q,target,G,t+1)

def stats(m,inv,x,a):
    u=soles(m,inv,x)["Right"]
    vel=norm(slip(u))*1000
    y=u[:,:,1].min(1)*1000
    return {"load":float(vel[a:].sum()),"transfer":float(vel[a-8:a].sum()),"low":float(y[a-8:].min()),"peak":float(vel[a:].max()*.12),"floor_path":float(vel[a-15:][np.minimum(y[a-15:-1],y[a-14:])<10].sum())}

def run():
    pose,inv,cases,x=setup()
    for k,(t,q) in cases.items():
        m=pose(q)
        a=66 if len(t)==81 else 52
        print(k,flush=True)
        for j,(weight,lean,cap) in enumerate([(.06,0,.16),(.035,12,.19),(.04,18,.22),(.065,10,.15)]):
            if "crouch" in k:lean=-lean*.5
            try:
                out=fit(m,q,inv,x,k,12 if a==66 else 17,weight,lean,cap)
            except (RuntimeError,ValueError,AssertionError) as e:
                print(e)
                continue
            r=pose(q|out)
            data=stats(r,inv,x,a)
            print(j,*np.array(list(data.values())).round(1),*[round(max(ang(q[b],out[b])),1) for b in out],flush=True)
if __name__=="__main__": run()
