"""Decode pinned 67-node Mesh2Motion tracks. No previous combat pose input."""
from poles_d import DR,FAMILIES
from poles_c import *
from scipy.interpolate import PchipInterpolator
ER=WORKP/'E'
CACHE=ROOT/'Art/_incoming/astraArt18/fitting/drive83/cache'
CLIPS=dict(rest='spear_2h_idle',stab='spear_2h_thrust',combo='staff_2h_combo',spin='staff_2h_spin',
    run='atk_spear_2h_dash',walk='walk',sneak='sneak_move',crouch='sneak_idle',roll='roll_dodge',
    leap='jump_forward',block='weapon_block',brace='wpn_unarmed_fist_block',hit='hit_react',
    left='roll_dodge_left',right='roll_dodge_right',back='dodge_back',cast='atk_ranged_cone',
    enter='summon',exit='sup_ally',jab='atk_melee_front_l',punch='atk_unarmed_fist_dash')
NAMES=['root','pelvis','spine_01','spine_02','spine_03','neck_01','head']
for side in ('l','r'):
    NAMES.extend([s+'_'+side for s in ['thigh','calf','foot','ball','clavicle','upperarm','lowerarm','hand']])
    NAMES.extend([f'{s}_0{j}_{side}' for s in ('thumb','index','middle','ring','pinky') for j in (1,2,3)])
@lru_cache(None)
def tracks(key):
    files=list(CACHE.glob('Batch*CC0/chr_'+CLIPS[key]+'.glb'))
    assert len(files)==1,(key,files)
    f=files[0];buf=f.read_bytes()
    doc=load(f)
    assert len(doc['nodes'])==67 and len(doc['animations'])==1 and not doc.get('extensionsRequired')
    animation=doc['animations'][0]
    at=28+struct.unpack_from('<I',buf,12)[0]
    def arr(i):
        a=doc['accessors'][i];b=doc['bufferViews'][a['bufferView']]
        dtype=np.dtype({5126:'<f4',5122:'<i2',5121:'u1',5123:'<u2',5120:'i1'}[a['componentType']])
        dim={'SCALAR':1,'VEC4':4,'VEC3':3}[a['type']]
        v=np.ndarray((a['count'],dim),dtype,buf,offset=at+b.get('byteOffset',0)+a.get('byteOffset',0),
             strides=(b.get('byteStride',dim*dtype.itemsize),dtype.itemsize)).astype(float)
        if a.get('normalized'):v=np.maximum(-1,v/np.iinfo(dtype).max)
        return v
    channels={};duration=0
    for c in animation['channels']:
        s=animation['samplers'][c['sampler']]
        assert s.get('interpolation','LINEAR') in ('STEP','LINEAR')
        t=arr(s['input']).ravel();v=arr(s['output'])
        channels[c['target']['node'],c['target']['path']]=(t,v,s.get('interpolation'))
        duration=max(duration,t[-1])
    meta=dict(name=animation['name'],file=f.relative_to(CACHE).as_posix(),sha256=sha(f),seconds=float(duration),
        license='CC0-1.0',pack='Mesh2Motion',url='https://github.com/Mesh2Motion/mesh2motion-app')
    return doc['nodes'],channels,meta
def world(key,u=None):
    nodes,channels,meta=tracks(key)
    times=np.array([0]) if u is None else np.clip(u,0,1)*meta['seconds']
    frame={}
    for i in reversed(range(len(nodes))):
        node=nodes[i]
        def sample(field,default):
            if u is None or (i,field) not in channels:return np.broadcast_to(node.get(field,default),(len(times),len(default)))
            t,v,interp=channels[i,field]
            if interp=='STEP':return v[np.maximum(0,np.searchsorted(t,times,side='right')-1)]
            if len(t)==1:return np.repeat(v,len(times),axis=0)
            if field=='rotation':return Slerp(t,R.from_quat(v))(times.clip(t[0],t[-1])).as_quat()
            return np.stack([np.interp(times,t,col) for col in v.T],axis=1)
        q=matrix(sample('rotation',[0,0,0,1]))
        v=sample('translation',[0,0,0])
        scale=sample('scale',[1,1,1])
        if i in frame:
            p,r,s=frame[i];v=p+mul(r,v*s);q=r@q;scale=scale*s
        frame[node['name']]=(v,q)
        for ch in node.get('children',[]):
            assert ch<i
            frame[ch]=(v,q,scale)
    return tuple(np.stack([frame[k][index] for k in NAMES],axis=1) for index in (0,1))

SHOW=[1,2,4,6,7,8,9,10,12,13,14,30,31,32,33,35,36,37]
MIRROR=[*range(7),*range(30,53),*range(7,30)]
def evaluate_source(name,u,mirror=True):
    p,q=world(name,u);bind,rest=world(name)
    q=q@transpose(rest)
    # Preserve measured bone directions even when the bind pose is not a T.
    for j in (7,8,30,31,12,13,35,36):
        segment=unit(p[:,j+1]-p[:,j])
        q[:,j]=aim(mul(q[:,j],unit(POS[j+1]-POS[j])),segment)@q[:,j]
    h=p[:,1].copy()
    p=(p-h[:,None])*.846
    h=(h-h[:1])*.843
    if mirror:
        s=np.diag([-1.,1.,1.])
        q=s@q[:,MIRROR]@s;p=p[:,MIRROR]@s;h=h@s
    return h,q,p

# Only the listed unobscured phases enter the fit. Depth is a weak-perspective
# estimate. The signed difference of the wrists is not a reliable blade axis.
SEGMENTS={'refn65':(53,61),'nio18':(9,15),'nio19':(19,33),'refn53':(19,31)}
@lru_cache(None)
def measured(k):
    raw=np.load(ER/(k+'-study.npz'))
    a,b=SEGMENTS[k];f=np.arange(a,b+1)
    assert sha(ROOT/'.local/pose-lab'/(k+'.mp4'))==str(raw['sha'])
    joints=raw['xyz'][f].copy()
    t=raw['times'][f];mask=raw['mask'][f]
    # Require two supported observations on either side of any interpolated joint.
    groups=[]
    for j in (11,12,13,14,15,16):
        keep=((mask>>j)&1).astype(bool)
        assert keep.sum()>=3,(k,j)
        groups.append(f[keep].tolist())
        for axis in range(3):
            joints[:,j,axis]=np.interp(t,t[keep],joints[keep,j,axis])
    assert np.isfinite(joints).all()
    joints*=[-1.53,-1.53,1.53]
    meta=dict(clip=k,frameRange=[a,b],seconds=t[[0,-1]].tolist(),sha256=str(raw['sha']),model='RTMW3D-x',
        visibleArmFrames=groups,channels='right and left elbow, height and extension of hand midpoint relative to shoulders',
        license='Local motion research only. Original footage and tracked survey stay outside the release.')
    return joints,meta
def source_plan(f,k):
    if k in ('adv_idle','adv_watch','wpn_idle'):return 'rest'
    if k in ('adv_walk','adv_run','adv_sneak','adv_crouch'):return k[4:]
    if k.startswith('adv_roll'):return 'roll'
    if k.startswith('adv_jump'):return 'leap'
    if k.startswith('hit_'):return 'hit'
    if k in ('def_guard','wpn_block','def_block','def_parry'):return 'block' if k!='def_parry' else 'brace'
    if 'whirlwind' in k:return 'spin'
    if f=='staff':return 'jab' if k in ('atk_rise','atk_sneak_rise') else 'combo'
    if f=='scythe':return 'combo' if k in ('atk_reap','atk_dash','atk_sweep','atk_roll','atk_jump') else 'spin'
    if k.startswith('atk_sweep'):return 'combo' if f=='spear' else 'spin'
    return 'stab'
def capture_plan(f,k):
    if f=='scythe' and k in ('atk_reap','atk_whirlwind_finish','atk_whirlwind','atk_sweep','atk_dash'):return 'refn65'
    if f in ('spear','banner'):
        if k=='atk_dash':return 'refn53'
        if k.startswith('atk_sweep') or 'whirlwind' in k:return 'nio18'
        if k.startswith('atk_jump') or k.endswith('rise'):return 'nio19'
    return None

