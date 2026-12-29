"""New two-handed alchemy motion from the 428 inverse binds and 459 cauldron observations."""
import csv
import json
import hashlib
import numpy as np
from scipy.spatial.transform import Rotation as R
import motion429_hands as h
from motion429_rig import require
from motion431_legs import profile
from motion433_guard import unit,axis,bend,degrees,rot
from motion430_fist import hand_pose
from motion433_grip import grip
from motion436_gloves import THUMB
from motion465_body import continuous
from human_deformation import read
from motion479_prop import motion,CAULDRON,UPPER,YAW

OUT=h.BASE/'motion479/body'
NAME='chr_craft_mix_alchemy'
COUNT=167
SOURCE=h.SRC/'amemori_sumiha.glb'


def calibration(doc,arr):
    B=profile(doc,arr)
    p={k:v[:3,3] for k,v in B.items()}
    rig=json.loads((h.BASE/'motion429/rig.json').read_bytes())
    for k in rig['core']:
        require(np.linalg.norm(p[k]-rig['bones'][k]['origin_m'])<1e-6,'Bind mismatch')
    inv={k:np.linalg.inv(v) for k,v in B.items()}
    hands={side:grip(side,inv) for side in h.SIDES}
    for side in h.SIDES:
        imposed=hand_pose(side,inv,thumb=THUMB)
        for link in h.LINKS:
            k=side+'Thumb'+link
            hands[side][2][k]=imposed[k]
    return B,p,{k:v['parent'] for k,v in rig['bones'].items()},hands

def path(t):
    phase=2*np.pi*3*t
    theta=phase+.17*np.sin(phase)-.11*np.cos(phase)
    dx,dz=-np.cos(theta),np.sin(theta)
    # The lower end sweeps farther than the hands. A shallow inward lean changes with the arc.
    origin=CAULDRON+np.array([.046*dx,1.079+.006*np.sin(theta*2),-.033+.045*dz])
    up=unit([-.112*dx,1.,-.099*dz-.075])
    tool=axis(up,np.array([0.,0.,1.]))[:,[2,0,1]]
    return origin,tool,theta

def frame(config,t):
    B,p,parent,hands=config
    origin,tool,theta=path(t)
    dx,dz=-np.cos(theta),np.sin(theta)
    pos={'Root':np.zeros(3),'Hips':np.array([.014*dx,.812-.006*dz,.006+.014*dz])}
    D={'Root':np.eye(3),'Hips':rot(-2+3*dx,3+dz)}
    report={}
    def place(k,q):
        par=parent[k]
        pos[k]=pos[par]+D[par]@(p[k]-p[par])
        D[k]=q
    for side,s in [('Left',1),('Right',-1)]:
        up,lo,ft,toe=[side+n for n in ['UpperLeg','LowerLeg','Foot','Toes']]
        place(up,np.eye(3))
        ankle=np.array([s*.169,.14315,s*.073-.020])
        pole=rot(s*14)[:,2]
        knee,n=bend(pos[up],ankle,np.linalg.norm(p[lo]-p[up]),np.linalg.norm(p[ft]-p[lo]),pole)
        original=p[lo]-p[up]
        base=unit(p[ft]-p[up])
        original-=base*(original@base)
        D[up]=axis(knee-pos[up],n)@axis(p[lo]-p[up],original).T
        place(lo,axis(ankle-knee,n)@axis(p[ft]-p[lo],original).T)
        place(ft,rot(s*14))
        place(toe,D[ft])
        report[side]={'knee':degrees(pos[up]-knee,ankle-knee)}
    for k,w in [('Spine',.4),('Chest',.77),('UpperChest',1)]:
        place(k,rot(-2+(3+5*w)*dx,4+(10+5*dz)*w,-2*dx*w))
    place('Neck',rot(-3+6*dx,21+3*dz))
    place('Head',rot(-3+4*dx,33+3*dz))
    mounts={}
    for side,s in [('Left',1),('Right',-1)]:
        shoulder,up,lo,hand=[side+n for n in ['Shoulder','UpperArm','LowerArm','Hand']]
        place(shoulder,D['UpperChest']@rot(-s*9,0,s*(-3 if s==1 else 3)))
        place(up,np.eye(3))
        # Each grip has its own azimuth on a shared shaft. The palm cannot slide.
        length=0 if s==1 else UPPER
        yaw=YAW[side]
        frame,center,fingers,mount=hands[side]
        basis=rot(yaw)
        A=pos[up]
        W=origin+tool@(basis@center+[0,length,0])
        pole=np.array([s*(.95 if s==1 else 1.55),-1.,-.35])
        elbow,n=bend(A,W,np.linalg.norm(p[lo]-p[up]),np.linalg.norm(p[hand]-p[lo]),pole)
        u=unit(elbow-A)
        f=unit(W-elbow)
        X=u*s
        Y=unit(np.cross(f,X))
        D[up]=np.column_stack([X,Y,np.cross(X,Y)])
        palm=tool@basis@frame
        v=palm@unit(p[hand]-p[lo])
        align=R.from_quat(np.r_[np.cross(v,f),1+v@f])
        place(lo,align.as_matrix()@palm)
        place(hand,palm)
        require(np.linalg.norm(pos[hand]-W)<2e-6,'Wrist drift')
        report[side].update(elbow=degrees(-u,f),wrist=np.degrees(align.magnitude()),
            twist=np.degrees(np.arctan2(D[lo][:,2]@Y,D[lo][:,2]@np.cross(f,Y)*s)))
        adjust=np.eye(4)
        adjust[:3,:3]=basis
        adjust[1,3]=length
        mounts[side]=mount@np.linalg.inv(adjust)
    q={}
    for k,d in D.items():
        par=parent[k]
        r=D[par]@B[par][:3,:3] if par else np.eye(3)
        q[k]=R.from_matrix(r.T@d@B[k][:3,:3]).as_quat()
    for side in h.SIDES:
        q.update(hands[side][2])
    return pos,q,report,mounts

def evidence():
    data=json.loads((h.BASE/'motion459/observations.json').read_bytes())
    shot,=[r for r in data['records'] if r['clip']==NAME and r['shot']=='cauldron']
    observed={}
    for row in shot['observations']:
        v=row['points']
        if 'upper_hand' in v:
            top,low=v['shaft_top'],v['shaft_low']
            require(v['upper_hand'][1]<v['lower_hand'][1] and abs(v['upper_hand'][0]-v['lower_hand'][0])<=2,'Hands not stacked')
            require(v['upper_hand'][0]<v['head'][0],'Facing')
            observed[row['frame']]=float(np.degrees(np.arctan2(low[0]-top[0],low[1]-top[1])))
        else:
            require(v['shaft_at_rim'][0]<v['rim_center'][0],'Mouth position')
    require(len(observed)==4 and 2<min(observed.values())<max(observed.values())<7,'Shaft tilt')
    with (h.BASE/'motion429/expansion/sources/candidates.csv').open(encoding='utf-8-sig') as f:
        row,=[r for r in csv.DictReader(f) if r['clip']==NAME]
    require(int(row['selected_samples'])==COUNT and abs(float(row['duration_s'])-(COUNT-1)/30)<1e-6,'Duration drift')
    return dict(url=shot['url'],shaft_projected_deg=observed,rim_frame=778)

def solve(doc,arr):
    config=calibration(doc,arr)
    ref=evidence()
    grid=np.arange(COUNT)/(COUNT-1)
    time=(np.arange(COUNT)/30).astype('<f4')
    pos,q,reports,mounts=zip(*(frame(config,t) for t in grid))
    points={k:np.array([p[k] for p in pos]) for k in pos[0]}
    hip=points['Hips'].astype('<f4')
    tracks={k:continuous([v[k] for v in q]) for k in q[0]}
    require(len(tracks)==53,'Missing channels')
    props=motion(time,[path(t) for t in grid],mounts[0])
    OUT.mkdir(exist_ok=True,parents=True)
    np.savez(OUT/(NAME+'.npz'),time=time,hip=hip,**props,**tracks)
    np.savez(OUT/'world.npz',**points)
    events=dict(clip=NAME,reference=ref,cycles=3,angular_ranges_deg={})
    for side in h.SIDES:
        events['angular_ranges_deg'][side]={}
        for k in reports[0][side]:
            values=[float(x[side][k]) for x in reports]
            events['angular_ranges_deg'][side][k]=[min(values),max(values)]
    (OUT/'events.json').write_text(json.dumps(events,indent=2),encoding='utf8')
    return {NAME:(time,hip,tracks)}

if __name__=='__main__':
    raw,doc,arr=read(SOURCE)
    require(hashlib.sha256(raw).hexdigest()==h.MODEL,'Wrong control')
    solve(doc,arr)
    print((OUT/'events.json').read_text())
