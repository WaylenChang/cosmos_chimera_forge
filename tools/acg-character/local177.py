"""Separate cancellation of local deformation from conservation of total area."""
from cloth177 import room
from cloth175 import room as control
from review167 import load
import json
import numpy as np


def local(folder):
    data=load(folder/'surface','result.json')
    samples=[]
    for frame in data['results']:
        for j,panel in enumerate(frame['panels']):
            ids=np.array(sum(data['meshIds'][j],[])).reshape(-1,3)
            ids=ids[ids.max(axis=1)<2337]
            expected=np.array([(i,i+1,i+58) for i in range(2280) if i%57<56]+
                              [(i,i+57,i+58) for i in range(2280) if i%57<56])
            if sorted(map(tuple,np.sort(ids,axis=1)))!=sorted(map(tuple,expected)):
                raise ValueError('Solver topology differs from asset')
            p=np.array(panel['points'])[:2337]
            cut=np.array(frame['source'][j]).reshape(-1,3)[:2337]
            def edges(points):
                a,b,c=points[ids].transpose(1,0,2)
                return np.stack((b-a,c-a),axis=2)
            ref=edges(cut)
            deformed=edges(p)
            metric=ref.transpose(0,2,1)@ref
            L=np.linalg.cholesky(metric)
            weights=np.linalg.det(L)
            gradient=deformed@np.linalg.inv(L.transpose(0,2,1))
            stretch=np.linalg.svd(gradient,compute_uv=False)
            area=stretch.prod(axis=1)
            if not np.isfinite(stretch).all():
                raise ValueError('Invalid material strain')
            samples.append(dict(motion=frame['motion'],panel=j,
                areaPct=100*float(np.average(area-1,weights=weights)),
                localPct=100*float(np.average(abs(area-1),weights=weights)),
                p95Stretch=float(np.percentile(stretch[:,0],95)),
                maxStretch=float(stretch[:,0].max()),
                p05Compression=float(np.percentile(stretch[:,1],5))))
    for s,n in zip(samples,load(folder/'surface','normal.json'),strict=True):
        assert (s['motion'],s['panel'])==(n['motion'],n['panel'])
        assert abs(s['areaPct']-n['areaPct'])<1e-7
    print(folder.name, max(samples,key=lambda s:s['localPct']))
    print('Mean local error',np.mean([s['localPct'] for s in samples]))
    return samples


if __name__=='__main__':
    a,b=local(control),local(room)
    for key in ['localPct','p95Stretch','maxStretch']:
        delta=[(y[key]-x[key],y['motion'],y['panel']) for x,y in zip(a,b,strict=True)]
        print(key,len([d for d in delta if d[0]>1e-6]),max(delta),min(delta))
    (room/'faces/local.json').write_text(json.dumps({'175':a,'177':b},indent=2))
