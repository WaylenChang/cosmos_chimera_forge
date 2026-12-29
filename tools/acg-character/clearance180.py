"""Compare sampled line-to-skin distances with overlapping capsule projections."""
import numpy as np
import json
from cloth180 import room,base


def dot(a,b):
    return np.sum(a*b,axis=-1)


def distance(x,mesh):
    a,b,c=mesh.transpose(1,0,2)
    n=np.cross(b-a,c-a)
    inside=np.ones(len(a),bool)
    d2=np.full(len(a),np.inf)
    for p,q in [(a,b),(b,c),(c,a)]:
        v=q-p
        u=x-p
        t=np.clip(dot(u,v)/np.maximum(dot(v,v),1e-24),0,1)
        diff=u-t[:,None]*v
        d2=np.minimum(d2,dot(diff,diff))
        inside&=dot(np.cross(v,u),n)>=0
    valid=inside&(dot(n,n)>1e-24)
    d2[valid]=dot(x-a,n)[valid]**2/dot(n,n)[valid]
    return float(np.sqrt(d2.min()))


def inspect(folder):
    data=json.loads((folder/'surface/result.json').read_text())
    f=next(r for r in data['results'] if r['motion']=='chr_run_21')
    vertices={i:p for i,*p in f['body']}
    mesh=np.array([[vertices[i] for i in tri['t']] for tri in data['tri']])
    p=np.array(f['panels'][0]['points'])[:2337].reshape(41,57,3)
    out=[]
    for i,j,k,l in [(10,20,11,20),(2,41,2,42)]:
        a,b=p[i,j],p[k,l]
        samples=[1000*distance(x,mesh) for x in np.linspace(a,b,17)]
        out.append(dict(start=[i,j],end=[k,l],lengthMm=1000*np.linalg.norm(b-a),skinMm=samples))
        print(folder.name,i,j,out[-1]['lengthMm'],min(samples))
    return out


if __name__=='__main__':
    tri=np.array([[[0.,0,0],[1,0,0],[0,1,0]]])
    for pt,d in [([.2,.2,.3],.3),([.5,-.1,0],.1),([-3,-4,0],5),([1,1,0],.5**.5)]:
        assert abs(distance(pt,tri)-d)<1e-10
    result={f.name:inspect(f) for f in (base,room)}
    (room/'faces/clearance.json').write_text(json.dumps(result,indent=2))
