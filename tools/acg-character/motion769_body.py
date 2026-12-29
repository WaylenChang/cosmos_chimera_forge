"""769. Derive independent equipment-state designs from 646 projections and 428 bind."""
import csv,json,os
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np
from pathlib import Path
from hashlib import sha256
from functools import lru_cache
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation as R
from motion616_body import (SRC,h,read,DRAW,STOW,profile,rot,unit,bend,axis,degrees,
    ease,spec,right,shape,DRAW_DISTANCE,require,continuous)
from motion434_screen import skin_mesh
BASE=h.BASE
OUT=BASE/'motion769'
OUT.mkdir(exist_ok=True)
@lru_cache(None)
def evidence():
    db=json.loads((BASE/'motion616/landmarks.json').read_bytes())
    assert db['actor']==h.MODEL
    with open(BASE/'motion646/observations.csv',encoding='utf-8-sig') as src:
        rows=list(csv.DictReader(src))
    inputs={}
    for k in (DRAW,STOW):
        r=db['catalog'][k]
        assert r['hand']=='right' and r['frames']==18 and not r['root_motion']
        assert [x['frame']for x in r['events']]==([6]if k==DRAW else [])
        film=db['events'][k]
        track={z['frame']:z for z in film['observations']}
        seq={}
        for row in rows:
            if row['clip']!=k:continue
            i=int(row['frame30'])
            assert row['source_sha256']==track[i]['sha256'] and row['url']==film['url']
            joints={row[key+'_side'][0]+j:list(map(float,row[key+'_'+j].split()))
                    for key in 'AB'for j in 'SEW'if row[key+'_'+j]}
            seq[i]=dict(**joints,head=list(map(float,row['head'].split())),
                    belt=list(map(float,row['belt'].split())),lean_deg=float(row['belt_head_deg'])-90,
                    context=row['context'],sha256=row['source_sha256'])
        assert len(seq)==len(track)
        inputs[k]=dict(url=film['url'],samples=seq)
    (OUT/'inputs.json').write_text(json.dumps(inputs,indent=2))
    return inputs

def controls(k):
    # X,Y,Z, hip yaw, chest yaw/pitch/list, support upper-arm yaw/elevation,
    # forearm yaw/elevation and roll, wrist fold, finger closure.
    d=evidence()[k]['samples']
    def angle(i,s):
        p=d[i]
        dx,dy=np.subtract(p[s+'W'],p[s+'E'])
        return np.rad2deg(np.arctan2(-dy,-dx))
    def elbow(i,s):
        p=d[i]
        return degrees(np.subtract(p[s+'S'],p[s+'E']),np.subtract(p[s+'W'],p[s+'E']))
    loose=[0,.821,0,0,0,2,0,76,-76,15,-56,44,4,.47]
    armed=[.016,.769,.059,-5,-18,11,2,57,-53,20,-15,33,-3,.63]
    if k==DRAW:
        delta=elbow(7,'R')-elbow(8,'R')
        lean=d[8]['lean_deg']
        flare=d[9]['LE'][0]-d[9]['LS'][0]
        swing=angle(12,'L')
        # The later attack in the film is omitted. The support arm settles again.
        plan={0:loose,
              2:[-.005,.814,.002,1,5,3,-1,85,-70,20,-48,40,5,.51],
              4:[-.019,.797,.015,3,13,7,-2,95,-62,31,-41,36,5,.57],
              6:[-.029,.781,.021,5,13,lean*.54,1,106,-56,43,-32,27,8,.52],
              8:[-.036,.768,.029,5,12,lean*.76,3,111,-46,54,-23,27,8,.48],
              10:[-.023,.76,.044,3,9+delta*.07,12,5,107+flare*.75,-38,52,-18,25,6,.43],
              11:[-.003,.756,.053,2,7,14,5,108,-40,49,-19,29,7,.44],
              14:[.026,.757,.068,-4,-8,13,4,85,-48,32,-22+.055*swing,33,4,.55],
              17:armed}
    else:
        compress=elbow(50,'R')-elbow(40,'R')
        release=angle(62,'L')
        fore=d[58]['RW'][1]-d[54]['RW'][1]
        plan={0:armed,
              2:[.025,.763,.064,-3,-10,12,4,69,-48,23,-19,32,4,.50],
              5:[.003,.77,.049,2,8,d[50]['lean_deg']*.60,3,99,-43,53,-22,30,6,.49],
              8:[-.025,.769,.041,3,11+compress*.04,10,3,106,-47,56,-24,31,6,.49],
              11:[-.023,.779-fore*.001,.023,3,12,d[58]['lean_deg']*.40,1,101,-56,44,-33,35,5,.57],
              13:[-.018,.788,.018,2,9,7,-2,91,-64,33,-39,40,4,.55],
              15:[-.007,.807,.009,1,5,4,-2,81,-71,26,-41+.06*release,43,4,.52],
              17:loose}
    return PchipInterpolator(list(plan),list(plan.values()))(np.arange(69)/4)

def wrist(t,clip,pos,D,c):
    # Keep the equipment fixture and slot unchanged while the hips move.
    shaft=unit(np.array([.6,-.29,-.76]));normal=unit(np.array([.76,0,.6]))
    root=D['Hips']@np.column_stack([np.cross(shaft,normal),shaft,normal])@rot(12)
    seat=pos['Hips']+D['Hips']@[.024,.145,.24]
    draw=clip==DRAW
    distance=DRAW_DISTANCE*(ease(t,6,11)if draw else 1-ease(t,5,11))
    carrier=seat-root[:,1]*distance
    opening=1-ease(t,3.8,6)if draw else ease(t,11,13.2)
    retreat=1-ease(t,2.75,5.6)if draw else ease(t,11.4,14.25)
    hand=carrier+root@(c-[.073*retreat,0,0])
    released=1-ease(t,0,3.85)if draw else ease(t,13.1,17)
    move=ease(t,11,17)if draw else 1-ease(t,0,5)
    if released:
        Q=rot(16,49,-43)
        hand=hand*(1-released)+np.array([-.185,.968,.126])*released+np.sin(np.pi*released)*np.array([-.014,.044,.022])
        tool=R.from_rotvec(R.from_matrix(Q@root.T).as_rotvec()*released).as_matrix()@root
    elif move:
        Q=rot(9,27,-4)
        tool=R.from_rotvec(R.from_matrix(Q@root.T).as_rotvec()*move).as_matrix()@root
        h=evidence()[clip]['samples']
        if draw:
            swing=h[9]['RW'][0]-h[9]['RE'][0]
            via=np.array([-.066,.044,.046-swing*.002])
        else:
            swing=h[44]['RW'][1]-h[44]['RE'][1]
            via=np.array([-.044,.035-swing*.002,.065])
        hand=hand*(1-move)+np.array([-.232,1.022,.299])*move+np.sin(np.pi*move)*via
        carrier=hand-tool@c
    else:tool=root
    return hand,tool,opening,dict(left_origin=seat,left_rotation=root,origin=carrier,rotation=tool if move else root,closed=float(t>=6 if draw else t<=11))

def pole(A,W,H,a,b,chest,side):
    # Scan the circular elbow locus once per target. Score wrist and elbow plane jointly.
    d=np.linalg.norm(W-A)
    require(abs(a-b)<d<a+b,'Unreachable wrist %.4f > %.4f'%(d,a+b))
    n=(W-A)/d
    h=(a*a+d*d-b*b)/(2*d);l=np.sqrt(a*a-h*h)
    ref=np.array([-1.,-.6,-.19])
    tangent=unit(np.cross(n,ref));zero=np.cross(tangent,n)
    t=np.linspace(-2.6,2.6,321)
    off=np.cos(t[:,None])*zero+np.sin(t[:,None])*tangent
    E=A+h*n+off*l
    f=(W-E)/b
    axis=H@unit(np.array([-.188,-.006,0]))
    thumb=H[:,2]
    dot=f@axis
    transverse=thumb-(axis+f)*((f@thumb)/(1+dot).clip(.01))[:,None]
    radial=A-E
    radial-=f*(radial*f).sum(1)[:,None]
    radial/=np.linalg.norm(radial,axis=1)[:,None]
    inner=(transverse*radial).sum(1)
    spread=(E-chest)@side
    score=27000*np.maximum(spread+.187,0)**2+80*(1-dot)+80*np.maximum(.15-inner,0)**2+.7*t*t+650*np.maximum(E[:,0]+.148,0)**2
    j=np.argmin(score)
    shift=0
    if 0<j<len(t)-1:
        x,y,z=score[j-1:j+2];shift=.5*(x-z)/max(x-2*y+z,.000001)
    angle=t[j]+shift*(t[1]-t[0])
    return zero*np.cos(angle)+tangent*np.sin(angle)

def solve(doc,arr,clip):
    bind=profile(doc,arr)
    p={k:v[:3,3]for k,v in bind.items()}
    rig=json.loads((BASE/'motion429/rig.json').read_bytes())
    parents={k:v['parent']for k,v in rig['bones'].items()}
    assert all(np.linalg.norm(p[k]-rig['bones'][k]['origin_m'])<1e-6 for k in rig['core'])
    inv={k:np.linalg.inv(v)for k,v in bind.items()}
    mount,center,_,socket=spec('Right',inv)
    x=skin_mesh(doc,arr)[1]
    out=OUT/'body'
    out.mkdir(exist_ok=True)
    q={n:[] for n in rig['core']}
    props=[]
    hips=[]
    for i,row in enumerate(controls(clip)):
        t=i/4
        yaw,turn,lean,bank,bearing,alt,az,up,roll,fold,amount=row[3:]
        pos={'Root':np.zeros(3),'Hips':row[:3]}
        hips.append(row[:3])
        D={'Root':np.eye(3),'Hips':rot(yaw,lean*.47,bank*.27)}
        def put(k,m):
            a=parents[k]
            pos[k]=pos[a]+D[a]@(p[k]-p[a])
            D[k]=m
        for side,s in [('Left',1),('Right',-1)]:
            a,b,ft,toe=[side+n for n in ('UpperLeg','LowerLeg','Foot','Toes')]
            put(a,np.eye(3))
            stance=ease(t,4,12) if clip==DRAW else 1-ease(t,5,13)
            if s<0:stance=0
            ankle=np.array([s*.128+.049*stance,p[ft][1]-x[:,1].min()+.047*np.sin(np.pi*stance),.15*stance])
            foot=rot(s*14)
            knee,direction=bend(pos[a],ankle,np.linalg.norm(p[b]-p[a]),np.linalg.norm(p[ft]-p[b]),rot(s*17+.24*yaw)[:,2])
            ray=unit(p[ft]-p[a]);v=p[b]-p[a];v-=ray*(v@ray)
            D[a]=axis(knee-pos[a],direction)@axis(p[b]-p[a],v).T
            put(b,axis(ankle-knee,direction)@axis(p[ft]-p[b],v).T)
            put(ft,foot);put(toe,foot)
        for bone,r in [('Spine',.29),('Chest',.68),('UpperChest',1)]:
            put(bone,rot(yaw+(turn-yaw)*r,lean*(.47+.53*r),bank*(.27+.73*r)))
        put('Neck',rot(turn*.56,lean*.63,bank*.49))
        put('Head',rot(turn*.08+2,lean*.17+5,bank*.17))
        for side,s in [('Left',1),('Right',-1)]:
            sh,u,f,w=[side+z for z in ('Shoulder','UpperArm','LowerArm','Hand')]
            put(sh,D['UpperChest']@(rot(-8,0,np.clip((alt+60)*.23,-3,8))if s>0 else rot(14,0,-1)))
            put(u,np.eye(3))
            if s<0:
                W,tool,curl,info=wrist(t,clip,pos,D,center)
                H=tool@mount
                l=np.linalg.norm(p[f]-p[u]);m=np.linalg.norm(p[w]-p[f])
                E,_=bend(pos[u],W,l,m,pole(pos[u],W,H,l,m,pos["UpperChest"],D["UpperChest"][:,0]))
                upper=unit(E-pos[u]);fore=unit(W-E)
                props.append(info)
            else:
                upper=rot(bearing,-alt)[:,2]
                fore=rot(az,-up)[:,2]
                radial=unit(-upper+fore*(upper@fore))
                thumb=R.from_rotvec(fore*np.deg2rad(roll)).apply(radial)
                H=np.column_stack([fore,np.cross(thumb,fore),thumb])@rot(0,0,fold)
            X=s*upper
            Y=unit(np.cross(fore,X))
            D[u]=np.column_stack([X,Y,np.cross(X,Y)])
            v=H@unit(p[w]-p[f])
            put(f,R.from_quat(np.r_[np.cross(v,fore),1+v@fore]).as_matrix()@H)
            put(w,H)
        poses={j:R.from_matrix((D[parents[j]]@bind[parents[j]][:3,:3]if parents[j]else np.eye(3)).T@d@bind[j][:3,:3]).as_quat()for j,d in D.items()}
        poses.update(right(inv,curl))
        poses.update(shape(inv,amount))
        assert set(poses)==set(q)
        for b in poses:q[b].append(poses[b])
    channels={k:continuous(v)for k,v in q.items()}
    channels.update(hip=np.array(hips,'<f4'),time=np.arange(69,dtype='<f4')/120)
    channels.update({k:np.array([v[k]for v in props])for k in props[0]})
    static=dict(mount=socket)
    if clip==DRAW:static['impact']=channels['origin'][24]
    for step in (1,4):
        z={k:v[::step]for k,v in channels.items()}
        np.savez(out/(clip+f"_{len(z['time'])}.npz"),**z,**static)
    from motion434_screen import fk
    m,d=fk(doc,arr,channels)
    report={}
    for side,s in [('Left',1),('Right',-1)]:
        a,e,w=[m[side+b][:,:3,3] for b in ('UpperArm','LowerArm','Hand')]
        norm=lambda v:v/np.linalg.norm(v,axis=1)[:,None]
        f=norm(w-e);u=norm(e-a)
        radial=norm(-u+f*(u*f).sum(1)[:,None])
        thumb=d[side+'LowerArm'][:,:3,2]
        twist=np.degrees(np.arctan2((np.cross(radial,thumb)*f).sum(1)*s,(radial*thumb).sum(1)))
        wrist_bend=np.degrees((R.from_matrix(d[side+'Hand'][:,:3,:3])*R.from_matrix(d[side+'LowerArm'][:,:3,:3]).inv()).magnitude())
        report[side]=dict(twist_deg=twist.tolist(),bend_deg=wrist_bend.tolist())
        print(clip,side,twist.min(),twist.max(),wrist_bend.max(),int(wrist_bend.argmax()),flush=True)
    steps={k:np.degrees((R.from_quat(v[1:])*R.from_quat(v[:-1]).inv()).magnitude())for k,v in channels.items()if v.shape==(69,4)}
    print(sorted([(round(float(v.max()),2),k,int(v.argmax()))for k,v in steps.items()],reverse=True)[:4],flush=True)
    report['steps_deg']={k:float(v.max())for k,v in steps.items()}
    (OUT/(clip+'_angles.json')).write_text(json.dumps(report,indent=1))
if __name__=='__main__':
    raw,d,a=read(SRC)
    require(sha256(raw).hexdigest()==h.MODEL,'428')
    for k in (DRAW,STOW):solve(d,a,k)
