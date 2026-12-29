"""Compare measured cross-grain work and displacement on matching sleeve panels."""
from cloth199 import room as control
from cloth200 import room as sliding
from cloth201 import room
import json
import numpy as np


def read(d,tag='bowShots'):
    rows=json.loads((d/tag/'result.json').read_bytes())['results']
    def panels(r):
        positions=np.array([p['points'][:2337] for p in r['panels']]).reshape(4,41,57,3)
        pattern=np.array([p[:2337*3] for p in r['source']]).reshape(4,41,57,3)
        length=lambda x:np.linalg.norm(np.diff(x,axis=2),axis=-1)
        error=length(positions)-length(pattern)
        width=error.sum(axis=2)
        energy=(error**2).sum(axis=(1,2))+(width**2).sum(axis=1)/56
        return positions,energy,np.abs(width).max(axis=1),r['body']
    return {r['motion']:panels(r) for r in rows}


if __name__=='__main__':
    a,b,c=map(read,(control,sliding,room))
    assert a.keys()==b.keys()==c.keys()
    data=[]
    for name in a:
        x,e,w,body=a[name]
        y,f,v,other=b[name]
        z,_,_,current=c[name]
        assert body==other==current
        power=((x-y)**2).sum(axis=(1,2,3))
        for j in [0,2]:
            sl=slice(j,j+2)
            dist=lambda t:float(np.linalg.norm(t[sl]-z[sl],axis=-1).max())
            error=min(dist(x),dist(y))
            assert error<1e-7,(name,j,error)
            trial=dist(x)>1e-7
            report=dict(motion=name,panel=j,sliding=trial,
                        relativeEnergy=(f[sl]/e[sl]).tolist(),
                        widthRatio=(v[sl]/w[sl]).tolist(),
                        savings=((e[sl]-f[sl])/np.maximum(power[sl],1e-15)).tolist())
            data.append(report)
            if trial:print(name,j,*[np.round(report[k],4) for k in ['relativeEnergy','widthRatio','savings']])
    (room/'energy.json').write_text(json.dumps(data,indent=2))
