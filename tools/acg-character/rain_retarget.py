"""Fit the archived Amemori skeleton and retarget verified ACCAD motion in Y-up coordinates."""
import hashlib
import json
from pathlib import Path
import numpy as np

LIB = Path(__file__).resolve().parents[2]/'Art/_incoming/humanoid_motion_library'
CAT = json.loads((LIB/'catalog.json').read_bytes())
ROEN_HEAD_DROP = .033
PROFILES = {
    # shoulder, arm height, elbow, wrist, hip width/2, hip, knee, ankle, foot width/2, head pivot
    'roen': (.163,1.347,.342,.506,.091,.871,.492,.142,.109,1.484-ROEN_HEAD_DROP),
    'yeh_chengxi': (.148,1.323,.327,.508,.094,.883,.487,.148,.147,1.419),
    'amemori_sumiha': (.137,1.325,.321,.509,.082,.873,.491,.143,.101,1.433),
}

def unit(v):
    return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)

def axes(x,y):
    z=unit(np.cross(x,y))
    return np.stack((unit(x),unit(np.cross(z,x)),z),-1)

def tr(m):
    return m.swapaxes(-1,-2)

def rotation(index,a):
    m=np.tile(np.eye(3),(len(a),1,1))
    i,j=(index+1)%3,(index+2)%3
    m[:,i,i]=m[:,j,j]=np.cos(a)
    m[:,i,j]=-np.sin(a)
    m[:,j,i]=np.sin(a)
    return m

def capture(motion,actor='male_01'):
    clip=next(c for c in CAT['clips'] if c['actor_id']==actor and c['motion_id']==motion)
    raw=(LIB/clip['path']).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=clip['sha256'] or CAT['actors'][actor]['source_sex_label']!='male':
        raise ValueError(clip['id'])
    header,body=raw.decode().split('MOTION')
    frames=body.strip().splitlines()
    arr=np.loadtxt(frames[2:],ndmin=2)
    assert len(arr)==clip['frames'] and np.isfinite(arr).all()
    pos,rot={},{}
    stack=[]
    col=0
    for line in header.splitlines():
        t=line.strip().split()
        if not t:continue
        if t[0] in ('ROOT','JOINT','End'):name=t[1]
        if t[0]=='{':stack.append(name)
        if t[0]=='}':stack.pop()
        if t[0]=='OFFSET':offset=np.array(t[1:],float)
        if t[0]!='CHANNELS':continue
        if len(stack)>1:
            parent=stack[-2]
            pos[name]=pos[parent]+rot[parent]@offset
            m=rot[parent]
        else:
            assert t[2:5]==['Xposition','Yposition','Zposition']
            pos[name]=arr[:,:3]
            m=np.eye(3)
        for channel in t[2:]:
            if channel.endswith('rotation'):
                m=m@rotation('XYZ'.index(channel[0]),np.deg2rad(arr[:,col]))
            col+=1
        rot[name]=m
    assert col==arr.shape[1]
    return pos,rot,clip

def quat(R):
    # Extract from the largest component for stability through 180 degrees.
    xx,yy,zz=R[:,0,0],R[:,1,1],R[:,2,2]
    xy,xz,yz=R[:,0,1]+R[:,1,0],R[:,0,2]+R[:,2,0],R[:,1,2]+R[:,2,1]
    x,y,z=R[:,2,1]-R[:,1,2],R[:,0,2]-R[:,2,0],R[:,1,0]-R[:,0,1]
    D=np.array([[1+xx-yy-zz,xy,xz,x],[xy,1-xx+yy-zz,yz,y],
                [xz,yz,1-xx-yy+zz,z],[x,y,z,1+xx+yy+zz]]).transpose(2,0,1)
    q=unit(D[np.arange(len(R)),np.argmax(np.diagonal(D,axis1=1,axis2=2),axis=1)])
    q[1:]*=np.cumprod(np.where((q[1:]*q[:-1]).sum(1)<0,-1,1))[:,None]
    return q.astype('<f4')

class RainRig:
    def __init__(self,doc,blob,role):
        self.role=role
        skin=doc['skins'][0]
        self.joints=skin['joints']
        a=doc['accessors'][skin['inverseBindMatrices']]
        v=doc['bufferViews'][a['bufferView']]
        mat=np.frombuffer(blob,'<f4',16*a['count'],v.get('byteOffset',0)+a.get('byteOffset',0))
        bind=np.linalg.inv(tr(mat.reshape(-1,4,4)).astype(float))
        nodes=doc['nodes']
        self.ids={nodes[i]['name']:i for i in self.joints}
        self.parent={j:i for i in self.joints for j in nodes[i].get('children',[]) if j in self.joints}
        self.rest={i:T for i,T in zip(self.joints,bind)}
        self.shift={}
        shoulder,arm,elbow,wrist,hip,h,knee,ankle,foot,head=PROFILES[role]
        targets={'Hips':[0,h,0],'Neck':[0,head-.06,0],'Head':[0,head,0]}
        for side,s in [('Left',1),('Right',-1)]:
            for key,x,y,z in [('Shoulder',.038,arm,0),('UpperArm',shoulder,arm,0),
                ('LowerArm',elbow,arm,0),('Hand',wrist,arm-.006,0),
                ('UpperLeg',hip,h,0),('LowerLeg',(hip+foot)/2,knee,.012),
                ('Foot',foot,ankle,0),('Toes',foot,.058,.079)]:
                targets[side+key]=[s*x,y,z]
        for key,y in [('Spine',.974),('Chest',1.09),('UpperChest',1.197)]:
            targets[key]=[0,h+(y-.855)*(arm-h)/(.423),0]
        if role=='roen' and 'LeftShoulderSection264' in self.ids:
            targets.update(Neck=[0,arm+.039,-.008],Head=[0,head,0])
        if 'LeftShoulderSection264' in self.ids:
            from fitting_digits import targets as digit_targets
            for side,sign in [('Left',1),('Right',-1)]:
                targets.update(digit_targets(role,side,sign,wrist,arm))
        orig=bind.copy()
        for k,i in enumerate(self.joints):
            name=nodes[i]['name']
            if 'ShoulderSection' in name:
                sign=1 if name.startswith('Left') else -1
                targets[name]=orig[k,:3,3]+[sign*(shoulder-.1194),arm-1.2782,0]
        for k,i in enumerate(self.joints):
            if i not in self.parent:continue
            node=nodes[i]
            pi=self.parent[i]
            par=self.rest[pi]
            pos=targets.get(node['name'])
            if pos is None:
                bind[k,:3,3]+=par[:3,3]-orig[self.joints.index(pi),:3,3]
            else:bind[k,:3,3]=pos
            t=np.linalg.solve(par[:3,:3],bind[k,:3,3]-par[:3,3])
            self.shift[i]=t-np.array(node.get('translation',[0,0,0]))
            node['translation']=t.tolist()
        self.ibm=tr(np.linalg.inv(bind)).astype('<f4')
        self.origins={name:self.rest[i][:3,3] for name,i in self.ids.items()}
        self.ledger={}
        self.plan={}
        if role=='roen':
            self.plan={
              'chr_walk':('walk_forward',44,77,True),
              'chr_run':('run_forward',2,21,True),
              'chr_idle':('stand',20,114,True),
              'chr_idle_long':('sway',15,223,True),
              'chr_jump':('walk_leap_walk',95,141,False),
              'chr_jump_forward':('run_jump_walk',20,66,False),
              'chr_interact_pickup':('pick_up',0,-1,False),
              'chr_block':('block_middle',0,-1,False),
              'chr_victory':('victory_two',0,-1,False),
              'chr_sneak_idle':('crouch',79,105,True),
            }

    def motion(self,name):
        motion,start,end,loop=self.plan[name]
        actor='male_02' if motion in ('block_middle','victory_one','victory_two') else 'male_01'
        P,R,clip=capture(motion,actor)
        if end<0:end=len(P['Hips'])-1
        span=slice(start,end+1)
        self.ledger[name]=dict(source=clip['id'],sha256=clip['sha256'],frames=[start,end],loop=loop)
        # Align the actor's left axis to +X, preserving heading changes within the take.
        left=(P['LeftUpLeg']-P['RightUpLeg'])[span].mean(0)
        left[1]=0
        orient=axes(left,np.array([0.,1.,0.])).T
        p={k:v[span]@orient.T for k,v in P.items()}
        count=len(p['Hips'])
        up=np.array([0.,1.,0.])

        chest=axes(p['LeftArm']-p['RightArm'],p['Neck']-p['Spine1'])
        pelvis=axes(p['LeftUpLeg']-p['RightUpLeg'],p['Spine']-p['Hips'])
        # The BVH root landmark lies forward of the lumbar line.
        pelvis=axes(pelvis[:,:,0],up+.16*(pelvis[:,:,1]-up))
        world={'Root':np.tile(np.eye(3),(count,1,1)),'Hips':pelvis,
               'Spine':axes(pelvis[:,:,0]+chest[:,:,0],p['Spine1']-p['Spine']),
               'Chest':chest,'UpperChest':chest,'Neck':chest}
        baseR=capture('stand',actor)[1]
        def relative(k):
            return orient@R[k][span]@baseR[k][0].T
        world['Head']=relative('Head')
        orig=self.origins
        # Use the measured bone directions in character space and transport roll
        # from the actor's wrist and ankle instead of copying BVH local axes.
        floor=[]
        for side,s in [('Left',1),('Right',-1)]:
            def seg(a,b):return unit(p[side+b]-p[side+a])
            world[side+'Shoulder']=axes(.8*chest[:,:,0]+.2*s*seg('Shoulder','Arm'),chest[:,:,1])
            arm=seg('Arm','ForeArm')
            fore=seg('ForeArm','Hand')
            for key,vec in [('UpperArm',arm),('LowerArm',fore)]:
                # Stable swing from the relaxed arm with its dorsal side out.
                source=side+('Arm' if key=='UpperArm' else 'ForeArm')
                roll=relative(source)[:,:,0]*s
                world[side+key]=axes(s*vec,roll)
            hand=relative(side+'Hand')
            world[side+'Hand']=axes(s*fore,world[side+'LowerArm'][:,:,1]+s*.35*hand[:,:,0])
            thigh=seg('UpLeg','Leg')
            shin=seg('Leg','Foot')
            lat=pelvis[:,:,0]
            for key,child,vec in [('UpperLeg','LowerLeg',thigh),('LowerLeg','Foot',shin)]:
                bind=orig[side+key]-orig[side+child]
                def vertical(y,x):
                    z=unit(np.cross(x,y))
                    return np.stack((np.cross(y,z),y,z),-1)
                world[side+key]=vertical(-vec,lat)@vertical(unit(bind),np.array([1.,0.,0.])).T
            world[side+'Foot']=relative(side+'Foot')
            world[side+'Toes']=world[side+'Foot']
            foot=pelvis@(orig[side+'UpperLeg']-orig['Hips'])
            for key,child in [('UpperLeg','LowerLeg'),('LowerLeg','Foot')]:
                foot+=world[side+key]@(orig[side+child]-orig[side+key])
            floor.append(foot[:,1]-orig[side+'Foot'][1])
        hips=p['Hips'].copy()
        hips-=(hips[0]+np.linspace(0,1,count)[:,None]*(hips[-1]-hips[0]))
        hips*=.0083
        heights=np.min([p[s+'Foot'][:,1] for s in ('Left','Right')],axis=0)
        air=np.maximum(0,heights-np.percentile(heights,15)-3)*.007 if 'jump' in name or name=='chr_run' else 0
        hips[:,1]=-np.minimum(*floor)+air
        if loop:
            hips-=np.linspace(0,1,count)[:,None]*(hips[-1]-hips[0])
        tracks=[(self.ids['Hips'],'translation',hips.astype('<f4'))]
        for key,w in world.items():
            i=self.ids[key]
            if i not in self.parent:continue
            pi=self.parent[i]
            parent=next(n for n,j in self.ids.items() if j==pi)
            local=tr(world[parent]@self.rest[pi][:3,:3])@(w@self.rest[i][:3,:3])
            q=quat(local)
            if loop:
                q[-1]=q[0] if q[0]@q[-2]>0 else -q[0]
            tracks.append((i,'rotation',q))
        return np.arange(count,dtype='<f4')*clip['frame_time_seconds'],tracks

