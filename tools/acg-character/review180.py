"""Measure deformation of each individual yarn edge, including local regressions."""
from cloth180 import room,base
from review179 import main
from review167 import load
import numpy as np
import json


def measure(folder):
    rows={}
    for frame in load(folder/'surface','result.json')['results']:
        for j,panel in enumerate(frame['panels']):
            p=np.array(panel['points'])[:2337].reshape(41,57,3)
            rest=np.array(frame['source'][j]).reshape(-1,3)[:2337].reshape(41,57,3)
            for axis in [0,1]:
                def lengths(x):
                    return 1000*np.linalg.norm(np.diff(x,axis=axis),axis=2)
                cut=lengths(rest)
                assert np.min(cut)>0
                rows[frame['motion'],j,axis]=(cut,lengths(p))
    return rows


def compare(old,new):
    a,b=measure(old),measure(new)
    assert a.keys()==b.keys() and len(a)==80
    records=[]
    for key,(cut,x) in a.items():
        target,y=b[key]
        np.testing.assert_array_equal(cut,target)
        err=np.abs(x-cut)
        after=np.abs(y-cut)
        names=['warp','weft']
        r=dict(motion=key[0],panel=key[1],direction=names[key[2]],edges=cut.size,
               worse=int(np.sum(after>err+.001)),better=int(np.sum(err>after+.001)))
        for name,data in [('before',x),('after',y)]:
            i,j=np.unravel_index(np.argmax(data/cut),cut.shape)
            r[name]=dict(meanMm=float(np.abs(data-cut).mean()),peakRatio=float((data/cut).max()),
                         peakMm=float(data.max()),overTwice=int(np.sum(data>2*cut)),
                         peakIndex=[int(i),int(j)])
        records.append(r)
    for direction in ['warp','weft']:
        rows=[r for r in records if r['direction']==direction]
        for field in ['before','after']:
            print(direction,field,'over twice',sum(r[field]['overTwice'] for r in rows),
                  'peak ratio',max(r[field]['peakRatio'] for r in rows),
                  'mean mm',np.mean([r[field]['meanMm'] for r in rows]))
    for axis,i,j in [(0,10,20),(1,2,41)]:
        key=('chr_run_21',0,axis)
        print(key,i,j,a[key][0][i,j],a[key][1][i,j],b[key][1][i,j])
    (new/'faces/edges.json').write_text(json.dumps(records,indent=2))


if __name__=='__main__':
    main(room,base)
    compare(base,room)
    page=room/'review.html'
    page.write_text(page.read_text(encoding='utf8').replace('<article>', '<p><a href="faces/edges.json">逐片布邊拉伸和壓縮</a></p><article>',1),encoding='utf8')
