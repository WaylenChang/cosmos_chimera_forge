"""New 428 body controls and contact paths. Reuse bind/IK math and static handle interfaces only."""
import json,re,sys
from unittest.mock import patch
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation as R
import torch as t
from human_deformation import unit
import motion495_body as ik
from motion495_body import tr,mv,rot,basis,continuous
from motion787_fit import OUT,bind,dual,hammer,m,STAGE
t.set_num_threads(1)
OLD=OUT.with_name('motion786')
SPEC={}
for a in json.loads((OLD/'game-adapter.json').read_bytes())['clips']:
 k=a['clip']
 if not re.search(r'sword_2h|axe_hammer_2h_(front|sweep|idle)|atk_dash($|_[lr])|atk_melee_(front|sweep)',k):continue
 branch=a['branches'][0]
 ev=re.search(r'ev_hit@(\d+)',branch['events'])
 SPEC[k]=('dual' if k.endswith(('_r','_l')) else 'sword' if 'sword' in k else 'hammer',branch['frames']-1,int(ev[1]) if ev else None)
assert len(SPEC)==17
def ramp(u,a,b):
 v=np.clip((u-a)/(b-a),0,1)
 return v*v*(3-2*v)
def plan(k):
 kind,n,e=SPEC[k]
 dash='dash' in k
 sweep='sweep' in k
 idle='idle' in k
 twin=kind=='dual'
 mallet=kind=='hammer'
 fast=k in ['chr_atk_melee_front','chr_atk_melee_sweep']
 ref='dual' if twin else 'guard' if 'block' in k else 'sweep' if sweep else 'slam' if mallet else 'sword'
 obs=fit['signals'][ref]['samples']
 def lean(i):return abs(obs[str(i)]['lean'])
 def drop(i):return obs[str(i)]['LowerArm'][1]/fit['length']['LeftHand']
 t0=np.arange(4*n+1)/4
 # x,y,z, chest turn, fold, bank, clavicle lift, then tool or two independent arms
 side=1 if k.endswith('_l') else -1
 lead=side if twin else 1
 travel=(.39 if twin else .46 if mallet else .42) if dash else 0
 step=e or n*.5
 front=ramp(t0,.14*step,step*1.16)
 back=ramp(t0,step*1.08,n*.88)
 stride=travel*(.5*front+.5*back)
 def keys(*rows):
    a=np.array(rows)
    return PchipInterpolator(a[:,0],a[:,1:])(t0)
 if twin:
    # Arm controls are upper yaw/elevation, lower yaw/elevation, roll, wrist pitch.
    rest=[38,-61,9,-18,-15,22]
    load=[76,-24,-2,31,-12,14]
    hit=[16,-25,-24,-12,-6,31]
    tail=[4,-40,-37,-39,-5,20]
    brace=[54,-48,10,-20,-24,18]
    if sweep:
        load=[87,-33,59,-4,-30,24]
        hit=[11,-41,-30,4,-48,32]
        tail=[-8,-44,-55,1,-47,24]
    if dash:
        load=[97,-55,11,0,-31,23]
        hit=[22,-44,-21,-5,-37,35]
        tail=[11,-30,-23,-7,-35,32]
    def row(i,x,y,z,turn,pitch,tilt,lift,act,other):
        return [i,side*x,y,z,side*turn,pitch,side*tilt,lift,*act,*other]
    def ready(i):return row(i,0,.787,0,0,11,0,1,rest,rest)
    swing=lean(24)+8 if sweep else lean(19)+3
    fold=12+7*drop(1)
    X=keys(ready(0),row(e*.44,-.032,.763,-.04,swing,fold,4,6,load,brace),
       row(e,.027,.741 if dash else .762,.024,-swing*.82,23 if dash else 15,-4,7,hit,[78,-61,35,-25,-34,17]),
       row(e+(n-e)*.25,.039,.741,.044,-swing*1.28,22,-7,3,tail,brace),
       row(n*.84,.009,.772,.012,-9,16,-2,1,[32,-58,-8,-27,-17,20],rest),ready(n))
 else:
    # The shaft is +Y and the working edge/face is +Z. Hammer reach uses the
    # full two-hand span, with the right shoulder leading.
    ready=[0,.792,0,19,10,0,3,-.043,1.13,.27,-24,49,-23,0] if mallet else [0,.8,0,6,8,0,2,-.054,1.099,.337,-14,38,-7,2]
    if idle:
        X=keys([0,*ready],[n*.42,*np.add(ready,[.008,.008,.004,3,-2,1,1,0,.014,0,3,-3,1,1])],[n*.81,*np.add(ready,[-.004,-.006,0,-1,1,0,-1,.002,-.008,0,-1,2,0,0])],[n,*ready])
    elif ref=='guard':
        guard=[-.014,.767,.015,-18,12,3,6,.115,1.262,.351,15,18,50+lean(26),-10]
        X=keys([0,*ready],[10,*guard],[16,*np.add(guard,[0,-.024,-.035,5,5,1,1,0,-.042,-.047,0,3,1,0])],[21,*guard],[n,*ready])
    else:
        if sweep:
            h=1.15 if mallet else 1.123
            a=[-.04,.768,-.04,-24-lean(28),14,7,4,-.225,h+.055,.223,-74,65,-13,72]
            b=[.003,.752,.025,38 if mallet else 9,16,2,5,-.055 if mallet else 0,h,.33 if mallet else .435,5,85,-3,88]
            c=[.046,.746,.045,61 if mallet else 48,19,-6,3,.19,h-.025,.39,36,86,12,96]
        elif mallet:
            a=[-.036,.795,-.031,7,5,6,16,-.135,1.326,.26,-12,-lean(57),-34,-4]
            b=[.016,.756,.023,34,12+lean(60)*.53,-5,7,-.025,1.21,.415,10,67,-10,2]
            c=[.039,.731,.056,43,33,-6,4,-.025,1.025,.445,5,96,-10,1]
        else:
            a=[-.032,.808,-.035,-lean(34),4,5,15,-.169,1.475,.295,-25,-13,-24,1]
            b=[.01,.753,.034,8,19 if dash else 14,-2,9,-.002,1.211,.46,6,64,-3,1]
            c=[.024,.73,.046,26,31+3*drop(2),-4,3,.073,.95,.435,9,108,1,2]
        if fast or (mallet and sweep):
            a=np.array(a)*.86+np.array(ready)*.14
            c=np.array(c)*.89+np.array(b)*.11
        X=keys([0,*ready],[e*.52,*a],[e*.72,*np.add(.76*np.array(a)+.24*np.array(b),[.008,.006,.009,6,0,0,1,.016,.043,.03,0,0,0,0])],[e,*b],[e+(n-e)*.26,*c],[n*.83,*np.add(.35*np.array(c)+.65*np.array(ready),[.016,-.018,0,6,4,0,0,.02,-.025,.014,0,0,0,0])],[n,*ready])
 return X,t0,lead,travel,front,back,stride,ref
def limit(A,E,W,H,s):
 L=t.nn.functional.normalize(W-E)
 U=t.nn.functional.normalize(E-A)
 normal=t.nn.functional.normalize(t.linalg.cross(L,U)*s)
 radial=t.linalg.cross(L,normal)*s
 # Keep the thumb on the inner elbow side of a neutral grip.
 twist=(radial*H[:,:,2]).sum(1)
 return (1500*t.relu(.18-twist)**2+250*t.relu(.137-s*E[:,0])**2+30*t.relu((U*L).sum(1)-.93)**2).sum()
def solve(k, *, path_cost=None, footwork=None, heading=None):
 kind,n,event=SPEC[k]
 X,f,lead,travel,front,back,stride,ref=plan(k)
 x,y,z,turn,fold,tilt,rise=X[:,:7].T
 N=len(f)
 sides=[('Left',1),('Right',-1)]
 pos={'Root':np.zeros((N,3)),'Hips':np.c_[x,y,z+stride]}
 D={'Root':np.tile(np.eye(3),(N,1,1)),'Hips':rot('y',turn*.47)@rot('x',fold*.18)}
 def off(k):return B[k][:3,3]-B[par[k]][:3,3]
 def loc(k):return pos[par[k]]+mv(D[par[k]],off(k))
 def put(k,r):
    pos[k]=loc(k)
    D[k]=r
 norm=lambda v:np.linalg.norm(v,axis=-1)
 q={}
 audit={}
 for side,s in sides:
    a,b,foot,toe=[side+j for j in ('UpperLeg','LowerLeg','Foot','Toes')]
    step=front if s==lead else back
    ankle=np.c_[0*f+s*.149,B[foot][1,3]+.002+(.06 if travel else 0)*4*step*(1-step),s*lead*(.069 if travel else .114)+travel*step]
    shoe=rot('y',s*17+0*f)
    if footwork is not None:
        ankle,shoe=footwork(s,ankle,shoe)
    hip=loc(a)
    ray=unit(ankle-hip)
    d=norm(ankle-hip)
    l,u=norm(off(b)),norm(off(foot))
    assert max(d)<l+u,(k,side,max(d),l+u)
    pole=rot('y',s*18+.26*turn)[:,:,2]
    bend=unit(pole-ray*(ray*pole).sum(1)[:,None])
    h=(d*d+l*l-u*u)/(2*d)
    knee=hip+h[:,None]*ray+np.sqrt(l*l-h*h)[:,None]*bend
    refdir=unit(off(b)+off(foot))
    axis=off(b)-refdir*(refdir@off(b))
    put(a,basis(knee-hip,bend)@basis(off(b),axis).T)
    put(b,basis(ankle-knee,bend)@basis(off(foot),axis).T)
    put(foot,shoe@rot('x',(step-step**2)*41))
    put(toe,shoe)
    assert max(norm(pos[foot]-ankle))<1e-6
 for name,w in [('Spine',.31),('Chest',.68),('UpperChest',1),('Neck',.53),('Head',.14)]:
    yaw=turn*(.47+.53*w if name not in ('Head','Neck') else w)
    put(name,rot('y',yaw)@rot('x',fold*(.18+.82*w))@rot('z',tilt*w))
 A={};dims={};arms={}
 for side,s in sides:
    put(side+'Shoulder',D['UpperChest']@rot('y',-s*(16+rise*.3))@rot('z',s*(rise-2)))
    A[s]=loc(side+'UpperArm')
    dims[s]=(norm(off(side+'LowerArm')),norm(off(side+'Hand')))
 if kind!='dual':
    def palm(s,_):
        g=fit['grips'][kind]['Left' if s==1 else 'Right']
        return np.array(g['center']),np.array(g['frame'])
    X[:,9]+=stride
    controls=np.c_[X[:,7:14],turn,fold,y,z,x,tilt,rise]
    def maintain(A,E,W,H,s):
        loss=limit(A,E,W,H,s)
        if k=='chr_atk_axe_hammer_2h_sweep':
            normal=t.nn.functional.normalize(t.linalg.cross(W-E,s*(E-A)))
            axis=(normal*H[:,:,2]).sum(1)
            loss=loss+(2*(1-axis)**2+125*t.relu(.30-axis)**2).sum()
        hip=t.tensor(pos['Hips'])
        core=t.tensor(pos['Chest'])
        for p in [E,W,(E+W)*.5]:
            for center in [core,(hip+core)/2,hip]:
                loss=loss+8e4*t.relu(.187-t.linalg.vector_norm(p-center,dim=1)).square().sum()
        if kind=='hammer' and s==1:
            center=W-.044*H[:,:,1]+.0665*H[:,:,0]
            tail=center-.136*H[:,:,2]
            for p in [tail,W,center]:
                for b in [hip,hip+t.tensor([.105,-.075,.038]),hip+t.tensor([.13,-.175,.102]),(hip+core)/2]:
                    loss=loss+2e5*t.relu(.168-t.linalg.vector_norm(p-b,dim=1)).square().sum()
            loss=loss+1e4*t.relu(hip[:,2]+.11-tail[:,2]).square().sum()
        return loss
    with patch.object(ik.prop,'palm',palm):
        o,M,arms=ik.arms(controls,A,dims,False,maintain,steps=4,path_cost=path_cost)
    q.update(origin=o,rotation=M)
 for side,s in sides:
    arm,lo,hand=[side+j for j in ('UpperArm','LowerArm','Hand')]
    grip=fit['grips'][kind][side]
    if kind=='dual':
        j=7 if s==lead else 13
        ua,ue,fa,fe,roll,push=X[:,j:j+6].T
        E=A[s]+dims[s][0]*(rot('y',ua*s)@rot('x',-ue))[:,:,2]
        fore=rot('y',fa*s)@rot('x',-fe)
        W=E+dims[s][1]*fore[:,:,2]
        ray=fore[:,:,2]
        neutral=unit(A[s]-E-ray*((A[s]-E)*ray).sum(1)[:,None])
        baseAngle=np.degrees(np.arctan2(s*(np.cross(neutral,fore[:,:,1])*ray).sum(1),(neutral*fore[:,:,1]).sum(1)))
        roll=np.maximum(roll,-80-baseAngle)
        M=fore@rot('z',roll*s)@rot('x',push)
        H=M@np.array(grip['frame'])
        prefix='left_' if s>0 else ''
        q[prefix+'rotation']=M
        q[prefix+'origin']=W-M@np.array(grip['center'])
        q[prefix+'mount']=dual.spec(side,inv)[3]
    else:W,E,H=arms[s]
    U=unit(E-A[s])*s
    L=unit(W-E)
    Y=unit(np.cross(L,U))
    put(arm,np.stack([U,Y,np.cross(U,Y)],axis=2))
    aim=mv(H,unit(off(hand)))
    theta=np.arccos((aim*L).sum(1).clip(-1,1))
    put(lo,R.from_rotvec(unit(np.cross(aim,L))*theta[:,None]).as_matrix()@H)
    put(hand,H)
    radial=np.cross(L,Y)*s
    twist=np.degrees(np.arctan2((D[lo][:,:,2]*Y).sum(1),(D[lo][:,:,2]*radial).sum(1)))
    elbow=np.degrees(np.arccos((s*U*L).sum(1).clip(-1,1)))
    audit[side]=[round(float(v),2) for v in (elbow.min(),elbow.max(),np.degrees(theta.max()),abs(twist).max(),max(norm(pos[hand]-W))*1000)]
    for name,val in grip['digits'].items():q[name]=np.tile(val,(N,1))
 if heading is not None:
    pos["Hips"]=mv(heading,pos["Hips"])
    for name in D:
        if name!="Root":D[name]=heading@D[name]
    q["origin"]=mv(heading,q["origin"])
    q["rotation"]=heading@q["rotation"]
 for name,r in D.items():
    p=par[name]
    world=r@B[name][:3,:3]
    if p:world=tr(D[p]@B[p][:3,:3])@world
    q[name]=continuous(R.from_matrix(world).as_quat())
 assert set(core)<=set(q)
 jumps={b:np.degrees(2*np.arccos(np.clip(abs((q[b][1:]*q[b][:-1]).sum(1)),0,1))).max() for b in core}
 b=max(jumps,key=jumps.get)
 q.update(hip=pos['Hips'],time=f/30)
 audit.update(peak=[b,round(jumps[b],2)],reference=ref,travel=travel)
 if event:
    j=event*4
    p='left_' if k.endswith('_l') else ''
    mat=q[p+'rotation']
    local=hammer.mark('chr_atk_melee_front') if kind=='hammer' else [0,.76 if kind=='sword' else .3797,0]
    point=q[p+'origin']+mat@local
    vel=60*(point[j+1]-point[j-1])
    audit.update(hit=point[j].tolist(),velocity=vel.tolist(),edge=float(unit(vel)@mat[j,:,2]))
 print(k,audit['Left'],audit['Right'],b,round(jumps[b],1),np.round(audit.get('hit',[]),2),np.round(audit.get('velocity',[]),1),round(audit.get('edge',0),2),flush=True)
 np.savez(OUT/(k+'.npz'),**q)
 (OUT/(k+'.metrics.json')).write_text(json.dumps(audit,indent=1))
if __name__=='__main__':
 fit=json.loads((OUT/'fit.json').read_bytes())
 assert fit['model']==m.digest(STAGE/m.MODEL)
 B,inv,par,core=bind()
 for k in SPEC:
    if len(sys.argv)==1 or any(w in k for w in sys.argv[1:]):solve(k)
