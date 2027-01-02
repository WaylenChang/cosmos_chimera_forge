from kay import *

tools=['499sword','510hammer','618axe','516spear','516banner','572staff','627scythe','627sickle','613right','560sword','548sword','542axe','605dagger','605sidearm','605revolver','limbs','limbs','limbs','546boomerang','609lmg','609double','609mortar','609smg','609sniper','609marksman','609rocket','612left','612right','612left','612right','612left','612right','619rifle','619scatter','619grenade','619burst','628tube','633handle','633gun','']
families='great hammer axe spear banner staff scythe chain dual shield sword hatchet knife pistol revolver bow bow bow boom lmg shotgun mortar smg sniper marksman rocket pistols pistols pistols pistols pistols pistols rifle scatter grenade burst blow sling harpoon fist'.split()
assert len(families)==len(tools)==len(actors)
heavy=set('great hammer axe spear banner staff scythe'.split())
one={'shield','sword','hatchet','knife','dual'}
sidearm={'pistol','revolver','pistols'}
guns=set(families[19:36])-sidearm|{'harpoon'}
throws={'sling','chain','boom'}
shields={'shield','sword','hatchet'}
ranged=sidearm|guns|{'bow','blow'}
ids=('idle','attack','follow','guard','block','parry','evade','hit','run')
labels='持械待機 主動攻擊 跨步追擊 防禦架勢 格擋卸力 彈開反制 後撤閃避 受擊回穩 持械跑步'.split()
def classify(i):
    f=families[i]
    if f in heavy:
        first,second={'great':('Slice','Chop'),'hammer':('Chop','Slice'),'axe':('Chop','Slice'),'spear':('Stab','Stab'),'staff':('Slice','Stab'),'banner':('Slice','Stab'),'scythe':('Slice','Slice')}[f]
        return ['Melee_2H_Attack_'+m for m in (first,second)]
    if f in one:
        first,second={'dual':('Slice','Stab'),'shield':('Slice_Diagonal','Stab'),'sword':('Slice_Horizontal','Slice_Diagonal'),'hatchet':('Chop','Slice_Diagonal'),'knife':('Stab','Slice_Horizontal')}[f]
        return [('Melee_Dualwield_Attack_' if f=='dual' else 'Melee_1H_Attack_')+m for m in (first,second)]
    if f in throws:return ['Throw']*2
    if f in sidearm:return ['Ranged_1H_Shoot']*2
    if f=='bow':return ['Ranged_Bow_Draw'+('_Up' if i==17 else '')]*2
    if f=='fist':return ['Melee_Unarmed_Attack_Punch_A']*2
    return ['Ranged_2H_Shoot']*2
def schedule(i,role):
    f=families[i]
    carry=('Melee_2H_Idle' if f in heavy else 'Ranged_Bow_Idle' if f=='bow' else 'Ranged_2H_Aiming' if f in guns else 'Melee_Unarmed_Idle' if f=='fist' else 'Idle_A')
    run='Running_HoldingBow' if f=='bow' else 'Running_HoldingRifle' if f in guns else 'Running_A' if f in heavy or f=='shield' else 'Running_B'
    action=classify(i)[int(role=='follow')]
    k=dict(idle=carry,attack=action,follow=action,guard='Melee_Blocking',block='Melee_Block_Hit',parry='Melee_Block_Attack',evade='Dodge_Backward',hit='Hit_B' if f in heavy else 'Hit_A',run=run)[role]
    clips=[k]
    if role in ('attack','follow') and f=='bow':clips.append(k.replace('Draw','Release'))
    if role=='follow':clips.insert(0,run)
    return clips
def weight(f):
    return {'great':1.27,'hammer':1.36,'axe':1.19,'spear':1.06,'banner':1.21,'staff':1.09,'scythe':1.18,'shield':1.08,'knife':.76,'dual':.87,'lmg':1.12,'rocket':1.29,'sniper':1.23,'mortar':1.14,'smg':.84,'fist':.86,'bow':1.12,'revolver':1.06,'harpoon':1.24}.get(f,1.)
def cycle(i,role):
    f=families[i];sources=schedule(i,role);m=weight(f)
    if role in ['attack','follow']:
        d=sum(duration(s) for s in sources if not s.startswith('Running'))
        d=np.clip(d,.74,1.85)*m+.24
        return d+(max(.54,d*.43) if role=='follow' else 0)
    return dict(idle=2.,guard=1.8,block=1.28,parry=1.19,hit=1.34,evade=1.04*m+.2,run=duration(sources[0]))[role]
def norm(a):return np.linalg.norm(a,axis=-1)
def unit(a):return a/np.maximum(norm(a)[...,None],1e-9)
def dot(a,b):return np.sum(a*b,axis=-1)
def ease(t):
    t=np.clip(t,0,1);return t*t*(3-2*t)
def ramp(t,a,b):return ease((t-a)/(b-a))
def peak(t,a,b,c):return ramp(t,a,b)*(1-ramp(t,b,c))
def mix(a,b,v):
    v=np.asarray(v)
    return a+(b-a)*v.reshape(v.shape+(1,)*(np.ndim(a)-v.ndim))
def spin(x,y,z):
    x,y,z=np.broadcast_arrays(x,y,z)
    return R.from_euler('YXZ',np.stack([y,x,z],-1).reshape(-1,3),degrees=True).as_matrix().reshape(x.shape+(3,3))
def blend(a,b,w):
    diff=b@np.swapaxes(a,-1,-2)
    angles=R.from_matrix(diff.reshape(-1,3,3)).as_rotvec().reshape(diff.shape[:-1])
    return R.from_rotvec(mix(np.zeros_like(angles),angles,w).reshape(-1,3)).as_matrix().reshape(a.shape)@a
def col(*abc):return np.stack(np.broadcast_arrays(*abc),-1)
def axes(y,z):
    y=unit(y);x=unit(np.cross(y,z))
    return np.stack([x,y,np.cross(x,y)],-1)
def aim(a,b):
    a,b=unit(a),unit(b);axis=np.cross(a,b)
    theta=np.arctan2(norm(axis),dot(a,b))
    return R.from_rotvec(unit(axis)*theta[:,None]).as_matrix()

MAP=['root','hips','spine','chest','chest','chest','head']
for side in ['.l','.r']:MAP+=[k+side for k in ['upperleg','lowerleg','foot','toes','chest','upperarm','lowerarm','hand']]+['hand'+side]*15
MAP[11]=MAP[34]='chest'
@lru_cache(190)
def transfer(key,clock,mirror):
    u=np.frombuffer(clock,'<f8')
    a=evaluate(key,u);t=reference(source[key][0])
    def delta(name):return a[name][:,:3,:3]@t[name][0,:3,:3].T
    rot=np.stack([delta(k) for k in MAP],1)
    root=a['hips'][:,:3,3]-t['hips'][0,:3,3]
    root[:,[0,2]]-=root[0,[0,2]]
    if mirror:
        root[:,0]*=-1
        h=np.diag([-1,1,1])
        rot=h@rot[:,list(range(7))+list(range(30,53))+list(range(7,30))]@h
    return rot,root
def donor(name,u,mirror=False):return transfer(name,np.round(u,7).astype('<f8').tobytes(),mirror)
def body_input(i,role,u):
    f=families[i];names=schedule(i,role);follow=role=='follow'
    action=role in ['attack','follow'];k=names[int(follow)]
    wind=.30 if follow else 0
    a=np.clip((u-wind)/(1-wind),0,1)
    phase=a.copy()
    if role=='evade':phase=np.clip((u-.08)/.72,0,1)
    if role in ['block','parry']:phase=np.interp(u,[0,.36,.54,1],[0,.42,.65,1])
    flip=(f=='fist' and follow) or (f=='pistols' and i%2==0)
    if f=='bow' and action:
        q,r=donor(k,np.minimum(1,a/.57))
        q2,r2=donor(names[-1],np.maximum(0,(a-.57)/.43))
        v=ramp(a,.54,.60);q=blend(q,q2,v);r=mix(r,r2,v)
    else:q,r=donor(k,phase,flip)
    if role!='run' and role!='idle':
        base,off=donor(schedule(i,'idle')[0],u)
        v=ramp(u,0,.13)*(1-ramp(u,.85,1))
        q=blend(base,q,v);r=mix(off,r,v)
    if follow:
        start,walk=donor(names[0],np.minimum(1,u/.38))
        v=ramp(u,.245,.36)
        q=blend(start,q,v);r=mix(walk,r,v)
    return q.copy(),r.copy(),a

