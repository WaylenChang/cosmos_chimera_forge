"""741 from the 428 rest skeleton, 620 projected observations and a balanced new tool."""
import os
os.environ["OMP_NUM_THREADS"]="1"
os.environ["OPENBLAS_NUM_THREADS"]="1"
from hashlib import sha256
import json
import numpy as np
import torch as t
import motion631_body as linkage
from motion712_melee import elbow_cost
from motion434_screen import fk
import motion741_prop as prop
import types

K=prop.REAP
OUT=linkage.BASE/"motion741"
def fresh():
    # Independent design controls, measured in metres and degrees.
    neutral=[-.057,1.151,.247,-9,-43,-5,1,12,.805,.025,-.002,4,4]
    return {K:{
        0:neutral,
        4:[-.093,1.129,.219,-25,-49,-5,-11,14,.799,.017,-.020,5,5],
        8:[-.143,1.151,.201,-47,-61,-8,-23,15,.788,.012,-.036,6,9],
        11:[-.114,1.096,.236,-51,-85,-6,-16,22,.761,.021,-.035,10,8],
        14:[-.043,1.007,.285,-38,-102,-3,4,30,.699,.105,-.016,13,5],
        17:[.019,.984,.363,-16,-107,2,26,32,.684,.149,.010,15,3],
        19:[.066,.991,.337,5,-104,2,34,28,.702,.140,.029,12,3],
        22:[.096,1.026,.287,24,-87,4,36,23,.760,.091,.042,9,3],
        25:[.067,1.112,.243,24,-66,2,35,16,.781,.068,.026,6,5],
        29:[-.019,1.163,.245,2,-42,-2,13,12,.795,.043,.012,4,6],
        33:neutral}}
def inputs():
    evidence=json.loads((linkage.BASE/'motion620/landmarks.json').read_bytes())
    phases={s["phase"]:{r["frame"]:r["points"]for r in s["observations"]}for s in evidence["events"][K]}
    load=phases["sweep"]
    dy=load[120]["near_wrist"]["xy"][1]-load[116]["near_wrist"]["xy"][1]
    assert dy>0 and evidence["catalog"][K]["game"]["frames"]==34
    return dy

def setup():
    raw,d,a=linkage.read(linkage.SRC/"amemori_sumiha.glb")
    assert sha256(raw).hexdigest()==linkage.MODEL
    linkage.OUT=OUT/"body"
    linkage.prop=prop
    linkage.KEY=fresh()
    # Reach with a planted lead foot and a rising rear heel.
    linkage.stride=lambda k,f,s:(f*0+(.026 if s<0 else .153),f*0)
    for i,dz in [(11,.039),(14,.102),(17,.120),(19,.112),(22,.053)]:
        linkage.KEY[K][i][9]+=dz
    dy=inputs()
    linkage.KEY[K][11][1]=linkage.KEY[K][8][1]-dy*.001
    return d,a

def contact():
    return json.loads((linkage.BASE/'motion631/body/events.json').read_bytes())[K]["contact"]

def run():
    d,a=setup()
    c=contact()
    def edge(o,M):
        path=o+M@o.new_tensor(linkage.rot('y',90)@c['local_m'])
        dt=t.arange(-4,5,dtype=o.dtype)[:,None]/120
        err=path[64:73]-o.new_tensor(c["point_m"])-dt*o.new_tensor(c["velocity_m_s"])
        return 470000*err.square().sum()+2500000*err[4].square().sum()
    def arms(A,E,W,H,s):
        norm=t.nn.functional.normalize
        f=norm(W-E)
        u=norm(E-A)
        mid=norm(t.linalg.cross(f,u))
        S=lambda v:(v*f).sum(1,keepdim=True)
        inner=norm(-u+f*S(u))
        palm_axis=H[:,:,0]*s*.99951-H[:,:,1]*.0313
        thumb=H[:,:,2]-(palm_axis+f)*S(H[:,:,2])/(1+S(palm_axis)).clamp_min(.1)
        c=(inner*thumb).sum(1)
        cost=5*elbow_cost(A,E,W,H,s)+68000*t.relu(.105-c).square().sum()
        for item in (mid,u,f,H[:,:,2]):
            speed=t.linalg.vector_norm(item.diff(dim=0),dim=1)
            cost=cost+10000*t.relu(speed-.052).square().sum()+900*item.diff(n=2,dim=0).square().sum()
        return cost
    arms.edge=edge
    arms.iterations=620
    linkage.solve(d,a,arms)
    q=dict(np.load(OUT/"body"/(K+"_133.npz")))
    m,delta=fk(d,a,q)
    local=np.array(c['local_m'])
    path=q["origin"]+q["rotation"]@local
    stats=dict(event=17,old_target_m=c["point_m"],local_m=c['local_m'],point_m=path[68].tolist(),
        error_mm=1000*np.linalg.norm(path[68]-c["point_m"]),velocity_m_s=((path[69]-path[67])*60).tolist(),
        peak_step_deg=max(float(np.degrees((linkage.R.from_quat(v[1:])*linkage.R.from_quat(v[:-1]).inv()).magnitude().max()))for v in q.values() if v.shape==(133,4)))
    for side,s in [("Left",1),("Right",-1)]:
        A,E,W=[m[side+u][:,:3,3] for u in ('UpperArm','LowerArm','Hand')]
        f=linkage.unit(W-E)
        radial=linkage.unit(A-E-((A-E)*f).sum(1)[:,None]*f)
        thumb=delta[side+"LowerArm"][:,:3,2]
        plane=np.degrees(np.arctan2((np.cross(radial,thumb)*f).sum(1)*s,(radial*thumb).sum(1)))
        p,H=prop.palm(s)
        y=prop.seat(side)
        actual=W+delta[side+"Hand"][:,:3,:3]@(H.T@([0,y,0]-p))
        drift=np.linalg.norm(actual-q["origin"]-q["rotation"][:,:,1]*y,axis=1)
        stats[side]=dict(plane=[plane.min(),plane.max()],grip_error_mm=max(drift)*1e3)
    print(stats,flush=True)
    (OUT/"solve.json").write_text(json.dumps(stats,indent=2))
    (OUT/"balance.json").write_text(json.dumps(dict(original=prop.original(),balanced=prop.weigh(prop.parts()),rear=prop.LEFT,front=prop.RIGHT),indent=2))
if __name__=="__main__":run()
