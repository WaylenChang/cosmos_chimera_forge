"""Independent rest-cut estimate on GLB pleats, before any runtime fittings."""
import json,struct,numpy as np
from survey323 import base,root
def read():
    data=(base.room/'amemori_sumiha.glb').read_bytes()
    size=struct.unpack_from('<I',data,12)[0]
    obj=json.loads(data[20:20+size])
    for m in obj['meshes']:
        if not m.get('name','').startswith('Knife pleat'):continue
        a=obj['accessors'][m['primitives'][0]['attributes']['POSITION']]
        view=obj['bufferViews'][a['bufferView']]
        assert a['count']==570 and a['componentType']==5126 and view.get('byteStride',12)==12
        yield np.frombuffer(data,'<f4',1710,28+size+view.get('byteOffset',0)+a.get('byteOffset',0)).reshape(2,19,15,3).astype(float)
def smooth(t):
    t=np.clip(t,0,1)
    return t*t*(3-2*t)
def fit(src,k,red):
    p=src.copy()
    x,y,z=np.moveaxis(p,-1,0)
    d=np.maximum(0,1.071-y)
    r=np.hypot(x,z)
    u,v=x/r,z/r
    fall=d*smooth(d/.105)
    dx,dz=.082*u*fall,.171*v*fall
    down=np.sqrt(d*d+(.29*u*d)**2+(.31*v*d)**2-(.29*u*d-dx)**2-(.31*v*d-dz)**2)
    y[:]=np.where(d>0,1.071-down,y)
    x-=dx
    z-=dz
    before=p.copy()
    x,y,z=np.moveaxis(p[:,0],-1,0)
    d=np.maximum(0,1.071-y)
    d[:,0]=0
    r=np.hypot(x,z)
    t=smooth(d/.1)*d/.27
    radial=t*(.013 if red else .019) if k in 'AC' else t*0
    fold=t*.01*np.sin(np.pi*np.minimum(np.arange(15),6)/6) if k in 'BC' and not red else 0
    lift=d-np.sqrt(d*d-2*(.208*(x/r)**2+.139*(z/r)**2)*d*radial-radial**2)
    p+=np.stack([x/r*(radial+fold),lift,z/r*(radial+fold)],axis=-1)[:,None]
    assert np.array_equal(p[:,:,0],before[:,:,0]) and np.allclose(p[:,0]-p[:,1],before[:,0]-before[:,1])
    return p[:,0]
def measure(p):
    norm=lambda v:np.linalg.norm(v,axis=-1)
    a,b,c,d=p[:,:-1,:-1],p[:,:-1,1:],p[:,1:,:-1],p[:,1:,1:]
    area=(norm(np.cross(b-a,c-a))+norm(np.cross(c-b,d-b))).sum()/2
    return np.array([area,norm(np.diff(p[:,-1],axis=1)).sum(),np.ptp(p[:,-1,:,0]),np.ptp(p[:,-1,:,2])])
if __name__=='__main__':
    p=np.stack(list(read()))
    print(p.shape)
    assert len(p)==84
    p=p[:42]
    names=list(json.loads((root/'focus322_relative/result.json').read_bytes())[0]['rows'][0]['extra'].items())
    for red in [True,False]:
        ids=[int(name[11:] or '0') for name,v in names if name.startswith('Knife_pleat') and (v['part']=='Red skirt')==red]
        ref=measure(fit(p[ids],'0',red))
        for k in 'ABC':print(red,k,((measure(fit(p[ids],k,red))/ref-1)*100).round(2))
