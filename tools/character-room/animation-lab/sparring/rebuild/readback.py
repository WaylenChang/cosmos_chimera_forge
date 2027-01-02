"""Independent readback at all glTF sampling instants."""
from pose import *
@lru_cache(4)
def filedata(version,stem):
    path=(LEGACY/version[-1] if version in ('oldA','oldB') else OUT/version)/(stem+'.glb')
    d=load(path);b=path.read_bytes()
    return d,b,28+struct.unpack_from('<I',b,12)[0]
def get(version,stem,role):
    d,b,off=filedata(version,stem)
    def arr(i):
        a=d['accessors'][i];buf=d['bufferViews'][a['bufferView']];assert a['componentType']==5126
        v=np.frombuffer(b,'<f4',buf['byteLength']//4,off+buf['byteOffset']).astype(float).reshape(a['count'],-1)
        assert np.isfinite(v).all()
        return v
    a=next(a for a in d['animations'] if a['name']==role);meta=a['extras']
    channel={};t=None
    for c in a['channels']:
        j=c['target']['node'];path=c['target']['path'];s=a['samplers'][c['sampler']]
        u=arr(s['input']).ravel();v=arr(s['output'])
        assert np.all(np.diff(u)>0) and len(u)==len(v) and u[0]==0
        if len(u)>1:
            if t is None:t=u
            else:assert np.array_equal(t,u)
        if path=='rotation':assert np.allclose(norm(v),1,atol=1e-5)
        channel[j,path]=v
    assert t is not None and abs(t[-1]-meta['duration'])<1e-5 and len(t)==meta['frames']
    p=np.zeros((len(t),N,3));q=np.zeros((len(t),N,3,3))
    for j,parent in enumerate(PARENTS):
        pp=channel[j,'translation'];qq=matrix(channel[j,'rotation'])
        assert d['nodes'][j]['name']==BONES[j]
        if parent<0:p[:,j]=pp;q[:,j]=qq
        else:
            assert version.startswith('old') or j==1 or np.allclose(pp,LOCAL[j,:3,3],atol=.000002)
            p[:,j]=p[:,parent]+mul(q[:,parent],pp)
            q[:,j]=q[:,parent]@qq
    items={}
    if version.startswith('old'):
        return t,p,q,items,meta
    for j,name in enumerate(d['asset']['extras']['props'],N+1):
        items[name]=np.column_stack([np.broadcast_to(channel[j,k],(len(t),n)) for k,n in [('translation',3),('rotation',4),('scale',3)]])
    return t,p,q,items,meta
def evidence(version,stem,role):
    t,p,q,it,m=get(version,stem,role)
    dd=q[1:]@q[:-1].swapaxes(-1,-2)
    angle=np.rad2deg(np.arccos(np.clip((np.trace(dd,axis1=-2,axis2=-1)-1)/2,-1,1)))
    r={}
    for name,v in it.items():
        g=PROPS.get(name)
        if g is None:continue
        points=floats(g['vertices']).reshape(-1,3)
        y=(matrix(v[:,3:7])[:,1]*v[:,7:10])@(points.T)+v[:,1,None]
        r[name.split('-')[0]]=float(y.min())
    return dict(foot=float(floor(q,p).min()),angle=float(angle.max()),bone=BONES[int(np.argmax(angle.max(0)))],
                shift=float(norm(np.diff(p[:,[14,37]],axis=0)).max()),tool=min(r.values(),default=1.),
                grip=m['gripError'],n=len(t))

