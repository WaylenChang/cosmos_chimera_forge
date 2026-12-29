"""Independent in-place shield deflection for Amemori. Designed directly on bind joints."""
import json
import hashlib
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation as R

from human_deformation import read
import motion429_hands as h
from motion433_grip import OUT, SOURCE, SOURCE_DIGEST, grip, payload as payload
from motion429_rig import require

NAME='chr_perfect_block'
COUNT=22


def unit(v):
    length=np.linalg.norm(v)
    require(length>1e-8,"Degenerate axis")
    return v/length


def axis(a,b):
    x=unit(a)
    z=unit(np.cross(x,b))
    return np.column_stack((x,np.cross(z,x),z))


def bend(a,target,u,v,pole):
    vec=target-a
    d=np.linalg.norm(vec)
    require(abs(u-v)<d<u+v,"Impossible reach")
    ray=vec/d
    along=(u*u-v*v+d*d)/(2*d)
    pole=unit(pole-ray*(ray@pole))
    return a+ray*along+pole*np.sqrt(u*u-along*along),pole


def rot(y=0,x=0,z=0):
    return R.from_euler("YXZ",[y,x,z],degrees=True).as_matrix()


def degrees(x,y):
    return float(np.rad2deg(np.arccos(np.clip(unit(x)@unit(y),-1,1))))


def plan():
    # 431 observed an off-axis projectile, a lowering sword and an elevated shield.
    # The original AGC response uses the contract's event grid and independent displacement.
    ref=json.loads((OUT.parent/'motion431/video/observations.json').read_bytes())
    event,=[r for r in ref['events'] if r['candidate']==NAME]
    tx,ty=np.subtract(event['target_xy'],event['shield_region_xy'])
    require(tx>0 and ty<0 and event['blade_projection_deg']<0,"Revisit guard direction")
    # Position, pelvic yaw, thorax yaw/lean, shield wrist from shoulder,
    # sword wrist from shoulder, radial sword roll and controlled wrist depression.
    keys={
     0: [ 0,.821, .000,-10,-15, 3, .010,-.103,.249, -.071,-.154,.254, 12,18],
     2: [-.012,.804,-.013,-7,-9, 5, .025,-.095,.232, -.081,-.160,.240, 20,18],
     4: [ .003,.791, .006,-13,-20, 8, -.014,-.061,.290, -.102,-.201,.223, 48,23],
     6: [ .028,.784, .025,-19,-29,11, -.068,-.041,.339, -.121,-.281,.158, 78,27],
     7: [ .033,.781, .026,-20,-31,10, -.077,-.046,.342, -.123,-.290,.143, 81,27],
     9: [ .019,.789, .014,-17,-24, 8, -.050,-.064,.299, -.109,-.261,.170, 72,26],
    12: [ .002,.805,-.004,-11,-15, 6, -.007,-.078,.255, -.097,-.206,.211, 45,23],
    16: [-.005,.823,-.006, -9,-13, 2,  .016,-.104,.245, -.068,-.152,.244, 10,17],
    19: [-.002,.822,-.002,-10,-15, 3,  .012,-.104,.248, -.071,-.154,.253, 12,18],
    21: [ 0,.821, .000,-10,-15, 3, .010,-.103,.249, -.071,-.154,.254, 12,18],
    }
    return PchipInterpolator(list(keys),list(keys.values()))(np.arange(COUNT))


def frame(a,bind,parent,hands):
    p={k:m[:3,3] for k,m in bind.items()}
    pos={'Root':np.zeros(3),'Hips':a[:3]}
    D={'Root':np.eye(3),'Hips':rot(a[3])}
    report={}
    def place(k,q):
        par=parent[k]
        pos[k]=pos[par]+D[par]@(p[k]-p[par])
        D[k]=q
    for side,s in [('Left',1),('Right',-1)]:
        up,lo,ft,toe=[side+n for n in ['UpperLeg','LowerLeg','Foot','Toes']]
        place(up,np.eye(3))
        ankle=np.array([s*.172,p[ft][1],.125*s])
        yaw=10 if s==1 else -19
        pole=rot(yaw)[:,2]
        knee,n=bend(pos[up],ankle,np.linalg.norm(p[lo]-p[up]),np.linalg.norm(p[ft]-p[lo]),pole)
        base_ray=unit(p[ft]-p[up])
        orig=p[lo]-p[up]
        orig-=base_ray*(orig@base_ray)
        D[up]=axis(knee-pos[up],n)@axis(p[lo]-p[up],orig).T
        place(lo,axis(ankle-knee,n)@axis(p[ft]-p[lo],orig).T)
        place(ft,rot(yaw))
        place(toe,rot(yaw))
        require(np.linalg.norm(pos[ft]-ankle)<1e-6,"Foot drift")
        report[side]={'knee':degrees(pos[up]-knee,ankle-knee)}
    for k,w in [('Spine',.31),('Chest',.68),('UpperChest',1)]:
        place(k,rot(a[3]+(a[4]-a[3])*w,a[5]*w,(-a[0]*75)*w))
    place('Neck',rot(.41*a[4],a[5]*.5))
    place('Head',rot(-5,1,-a[0]*25))
    props={}
    for side,s in [('Left',1),('Right',-1)]:
        shoulder,upper,lower,hand=[side+n for n in ['Shoulder','UpperArm','LowerArm','Hand']]
        place(shoulder,D['UpperChest']@rot(-s*(13 if s==1 else 6),0,s*(4 if s==1 else -2)))
        place(upper,np.eye(3))
        A=pos[upper]
        W=A+(a[6:9] if s==1 else a[9:12])
        elbow,pole=bend(A,W,np.linalg.norm(p[lower]-p[upper]),np.linalg.norm(p[hand]-p[lower]),np.array([s*(.55 if s==1 else .26),-1,-.44]))
        u=unit(elbow-A)
        f=unit(W-elbow)
        X=u*s
        Y=unit(np.cross(f,X))
        D[upper]=np.column_stack([X,Y,np.cross(X,Y)])
        # Z follows the forearm. Y aims toward the thumb edge.
        up=np.array([0.,1.,0.])
        ex=unit(np.cross(up,f))
        arm=np.column_stack([ex,np.cross(f,ex),f])
        if s==1:
            # The off hand maintains a shield plane tipped slightly into the incoming ray.
            normal=unit(.75*np.array([-.095,.089,1])+.25*f)
            ex=unit(np.cross(up,normal))
            tool=np.column_stack([ex,np.cross(normal,ex),normal])@rot(0,0,-6)
        else:
            tool=arm@rot(0,0,a[12])@rot(0,a[13],0)
        palm=tool@hands[side][0]
        neutral=unit(p[hand]-p[lower])
        v=palm@neutral
        align=R.from_quat(np.r_[np.cross(v,f),1+v@f])
        place(lower,align.as_matrix()@palm)
        place(hand,palm)
        require(np.linalg.norm(pos[hand]-W)<2e-6,"Wrist drift")
        props[side]=np.eye(4)
        props[side][:3,:3]=tool
        props[side][:3,3]=W-tool@hands[side][1]
        report[side].update(elbow=degrees(-u,f),wrist=float(np.degrees(align.magnitude())),
            hinge=Y.tolist(),twist=float(np.degrees(np.arctan2(D[lower][:,2]@Y,D[lower][:,2]@np.cross(f,Y)*s))))
    q={}
    for k,d in D.items():
        par=parent[k]
        r=D[par]@bind[par][:3,:3] if par else np.eye(3)
        q[k]=R.from_matrix(r.T@d@bind[k][:3,:3]).as_quat()
    for side in hands:
        q.update(hands[side][2])
    return pos,q,props,report


def solve(doc,arr):
    _,inv,_=h.rig(doc,arr)
    bind={k:np.linalg.inv(m) for k,m in inv.items()}
    profile=json.loads((OUT.parent/'motion429/rig.json').read_bytes())
    parent={k:v['parent'] for k,v in profile['bones'].items()}
    for k in profile['core']:
        require(np.linalg.norm(bind[k][:3,3]-profile['bones'][k]['origin_m'])<1e-6,'Bind mismatch')
    hands={side:grip(side,inv) for side in h.SIDES}
    solved=[frame(a,bind,parent,hands) for a in plan()]
    positions,quats,props,records=zip(*solved)
    require(set(quats[0])==set(profile['core']),'Missing channels')
    t=np.arange(COUNT,dtype='<f4')/30
    hips=np.array([p['Hips'] for p in positions],dtype='<f4')
    rotations={}
    steps={}
    for k in profile['core']:
        q=np.array([r[k] for r in quats])
        sign=np.cumprod(np.r_[1,np.where((q[1:]*q[:-1]).sum(axis=1)<0,-1,1)])
        rotations[k]=(q*sign[:,None]).astype('<f4')
        r=R.from_quat(q)
        steps[k]=float(np.degrees((r[1:]*r[:-1].inv()).magnitude()).max())
    OUT.mkdir(exist_ok=True,parents=True)
    data=dict(name=NAME,body={k:[p[k].tolist() for p in positions] for k in positions[0]},
              props={k:[r[k].tolist() for r in props] for k in h.SIDES},joints=records,max_steps=steps)
    (OUT/'kinematics.json').write_text(json.dumps(data,indent=1,allow_nan=False),encoding='utf8')
    return {NAME:(t,hips,rotations)}


if __name__=="__main__":
    raw,doc,arr=read(SOURCE)
    require(hashlib.sha256(raw).hexdigest()==SOURCE_DIGEST,"430 drift")
    t,hips,q=solve(doc,arr)[NAME]
    data=json.loads((OUT/'kinematics.json').read_bytes())
    print(sorted(data['max_steps'].items(),key=lambda a:-a[1])[:7])
    for side in h.SIDES:
        for k in ['elbow','wrist','knee','twist']:
            a=[r[side][k] for r in data['joints']]
            print(side,k,np.round([min(a),max(a)],2))
        prop=np.array(data['props'][side])
        print(side,prop[[0,6],:3,3],prop[[0,6],:3,2 if side=='Left' else 1])
