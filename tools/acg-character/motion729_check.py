"""Screen recoveries against the measured 428 skin and both idle transitions."""
import json
from motion729_support import setup,OUT,SRC,fit,stats,ang,token
from motion720_support import points,groups,hits,tracks,h,BONES,R,soles,slip,norm
import numpy as np
from scipy.spatial.transform import Slerp
import sys

def transition(source,trial,target,nodes,pose,inv,x,hold):
    u=np.linspace(0,1,25)
    f=u*u*(3-2*u)
    data={}
    for key,curve in source.items():
        b,p=key
        first=trial.get(key,curve)[-1]
        last=target[key][0] if key in target else nodes[b].get(p,{"rotation":[0,0,0,1],"scale":[1,1,1],"translation":[0,0,0]}[p])
        if b=="Root":
            if hold:last=first
            elif p=="translation":
                last=np.array([first[0],last[1],first[2]])
        if p=="rotation":
            data[key]=Slerp([0,1],R.from_quat([first,last]))(f).as_quat()
        else:data[key]=first*(1-f[:,None])+np.asarray(last)*f[:,None]
    m=pose(data)
    v=soles(m,inv,x)
    y=v["Right"][:,:,1].min(1)*1000
    return dict(travel=round(norm(slip(v["Right"])).sum()*1000,2),floor=round(y.min(),2),end=round(y[-1],2),left=round(v["Left"][:,:,1].min()*1000,2))

def run(label):
    pose,inv,cases,x=setup()
    _,doc,arr=h.read(SRC)
    nodes={n["name"]:n for n in doc["nodes"] if "name" in n}
    blocks,_=groups(x)
    checks=[(s,"RightLeg") for s in ["Left","Right","LeftLeg"]]
    dst=OUT/label
    (dst/"body").mkdir(exist_ok=True,parents=True)
    report={}
    for k,(t,q) in cases.items():
        m=pose(q)
        a=66 if len(t)==81 else 52
        target=tracks(doc,arr,"chr_crouch_idle" if "crouch" in k else "chr_idle")[1]
        if label in ("C","D","E","F"):
            crouch="crouch" in k
            goal=[.015,.018] if crouch else [-.018,.123]
            lean=-14 if crouch else 5 if label=="E" else 21
            if label=="F":
                lean=-14 if crouch else 5
                if not crouch: goal=[-.035,.152]
            out=fit(m,q,inv,x,k,12 if a==66 else 18,.037,lean,.225 if label!="D" else .16,.6,goal,8 if label=="F" and not crouch else 0)
        elif label=="A":
            out=fit(m,q,inv,x,k,12 if a==66 else 17,.04,-9 if "crouch" in k else 18,.22)
        else:
            out=fit(m,q,inv,x,k,12 if a==66 else 17,.06,0,.16)
        r=pose(q|out)
        change=norm(m["RightFoot"][:,:3,3]-r["RightFoot"][:,:3,3])*1000
        data={"base":stats(m,inv,x,a),"proposed":stats(r,inv,x,a),"ankle_end":float(change[-1]),"ankle_max":float(change.max()),"degrees":{b[0]:float(max(ang(q[b],out[b]))) for b in out}}
        for b in out:
            data[b[0]]=[float(max(ang(y[:-1],y[1:]))) for y in (q[b],out[b])]
        for hold in [True,False]:
            data["fixed" if hold else "level"]=[transition(q,u,target,nodes,pose,inv,x,hold) for u in [{},out]]
        print(k,round(data["proposed"]["load"]),round(change[-1]),*[np.round(list(v.values())[:2],1).tolist() for j in ("fixed","level") for v in data[j]],flush=True)
        skin,_=points(r,inv,x)
        data["hits"]={}
        for i in range(a-17,len(t)):
            hit=hits(skin(i),blocks,checks)
            if hit:data["hits"][i]={b:int(v) for b,v in hit.items()}
        print(str(data["hits"])[:240],flush=True)
        report[k]=data
        np.savez(dst/"body"/(k+".npz"),time=t,**{token(b):v for b,v in out.items()})
        (dst/"screen.json").write_text(json.dumps(report,indent=2))
if __name__=="__main__":run(sys.argv[1])