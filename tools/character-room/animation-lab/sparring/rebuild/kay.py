"""Direct FK transfer from the CC0 KayKit Rig_Medium animation sets."""
from human import *
origin='https://raw.githubusercontent.com/NoLimitNexus/game-models/d188ebf93ceb3c4b95ba9bc6b1856cd1fd34915d/library/animations/Rig_Medium_'
pins={
'CombatMelee':'2cc84b175da9b1e4351cb53de9752fb068c50bb9b673fe00df9a53a97311e31d',
'CombatRanged':'fc703d17c47b627e4759c08f5f7ff14d212619495e5d06a43d77789aef64a64e',
'General':'aa111549e09ce0cc2a0f0092911ed83d5e4bf91807c2106339b44bde45d163d5',
'MovementAdvanced':'9f068c75f18c3810b8a3f5679b2f7ae189a78a08edd6de341c69c1e377407edf',
'MovementBasic':'f4601166eeac557c84ca50bfa4e24614aae0124c73e2bee488b1a9b4d327ee06'}
files={};source={}
for group,pin in pins.items():
    file=SRC/(group+'.glb')
    assert sha(file)==pin
    raw=file.read_bytes();g=load(file)
    for a in g['animations']:
        name=group if a['name']=='T-Pose' else a['name']
        source[name]=(group,a)
    files[group]=(g,raw,28+struct.unpack_from('<I',raw,12)[0])
def sample(times,v,t,kind):
    if len(times)==1 or np.allclose(v[0],v):return np.broadcast_to(v[0],(len(t),v.shape[-1]))
    if kind=='STEP':return v[np.searchsorted(times,t,'right').clip(1,len(times))-1]
    if v.shape[1]==4:return Slerp(times,R.from_quat(v))(np.clip(t,times[0],times[-1])).as_quat()
    return np.stack([np.interp(t,times,k) for k in v.T],-1)
def duration(name):
    group,a=source[name];doc=files[group][0]
    return max(doc['accessors'][s['input']]['max'][0] for s in a['samplers'])
def evaluate(name,u):
    group,a=source[name];doc,raw,offset=files[group]
    nodes=doc['nodes']
    t=np.clip(u,0.,1.)*duration(name)
    def value(idx):
        acc=doc['accessors'][idx];b=doc['bufferViews'][acc['bufferView']]
        assert acc['componentType']==5126 and 'byteStride' not in b
        return np.frombuffer(raw,'<f',acc['count']*{'SCALAR':1,'VEC3':3,'VEC4':4}[acc['type']],offset+b.get('byteOffset',0)+acc.get('byteOffset',0)).reshape(acc['count'],-1)
    x=np.tile(np.array([trs(n) for n in nodes]),(len(t),1,1,1))
    for c in a['channels']:
        i=c['target']['node'];kind=c['target']['path'];s=a['samplers'][c['sampler']]
        if kind=='scale':
            assert np.allclose(value(s['output']),1,atol=1e-4);continue
        v=sample(value(s['input']).ravel(),value(s['output']),t,s['interpolation'])
        if kind=='translation':x[:,i,:3,3]=v
        elif kind=='rotation':x[:,i,:3,:3]=matrix(v)
    def off(i):
        for j in nodes[i].get('children',[]):
            x[:,j]=x[:,i]@x[:,j];off(j)
    for root in doc['scenes'][0]['nodes']:off(root)
    return {n['name']:x[:,i] for i,n in enumerate(nodes)}
@lru_cache(None)
def reference(group):return evaluate(group,np.zeros(1))

