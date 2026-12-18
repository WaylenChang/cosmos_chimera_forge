"""Audit fitted GLBs independently of the room. Run after building all roles."""
import json
import numpy as np
from build_static_fitting import read,art,donor
from rain_retarget import PROFILES

def audit(role):
    g,b=read(art/'fitting'/(role+'.glb'))
    d,_=read(donor)
    def array(i):
        a=g['accessors'][i]
        v=g['bufferViews'][a['bufferView']]
        dim={'MAT4':16,'VEC3':3,'SCALAR':1,'VEC4':4}[a['type']]
        dt={5121:'u1',5126:'<f4'}[a['componentType']]
        arr=np.frombuffer(b,dt,dim*a['count'],v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,dim)
        assert np.isfinite(arr).all()
        return arr
    def topology(doc):
        j=doc['skins'][0]['joints']
        return {doc['nodes'][i]['name']:[doc['nodes'][k]['name'] for k in doc['nodes'][i].get('children',[]) if k in j] for i in j}
    assert topology(g)==topology(d)
    skin=g['skins'][0]
    joints=skin['joints']
    ibm=array(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    world={}
    for i in joints:
        n=g['nodes'][i]
        x,y,z,w=n.get('rotation',[0,0,0,1])
        cross=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
        m=np.eye(4)
        m[:3,:3]=(np.eye(3)+2*w*cross+2*cross@cross)*n.get('scale',[1,1,1])
        m[:3,3]=n.get('translation',[0,0,0])
        world[i]=world.get(i,np.eye(4))@m
        for k in n.get('children',[]):world[k]=world[i]
    error=np.max(np.abs(np.array([world[i] for i in joints])@ibm-np.eye(4)))
    assert error<1.e-4,error
    for m in g['meshes']:
        for pr in m['primitives']:
            a=pr['attributes']
            weights=array(a['WEIGHTS_0'])
            assert weights.min()>=0 and np.allclose(weights.sum(1),1)
            assert array(a['JOINTS_0']).max()<len(joints)
    assert {a['name'] for a in g['animations']}=={a['name'] for a in d['animations'] if a['name'].startswith('chr_')}
    male=g['asset']['extras']['maleRetarget']
    assert len(male)==(10 if role=='roen' else 0)
    for clip in g['animations']:
        for c in clip['channels']:
            assert c['target']['node'] in joints
            v=clip['samplers'][c['sampler']]
            t=array(v['input']).ravel()
            values=array(v['output'])
            assert len(t)==len(values) and (np.diff(t)>0).all()
            if c['target']['path']=='rotation':
                assert np.allclose(np.linalg.norm(values,axis=1),1,atol=1e-4)
    return dict(role=role,joints=len(joints),bind_error=float(error),clips=len(g['animations']),male=male)
if __name__=='__main__':
    print(json.dumps([audit(r) for r in PROFILES],indent=2))

