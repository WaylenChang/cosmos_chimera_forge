"""Inspect post-skinning longitudinal, transverse, gauge and triangle errors in mm."""
from lower289 import room,digest
import gzip,json
import numpy as np


def norm(x):return np.linalg.norm(x,axis=-1)


def metrics(cut,p):
    def lengths(x,axis):return norm(np.diff(x,axis=axis)).sum(axis=axis)
    warp=1000*(lengths(p,1)-lengths(cut,1))
    weft=1000*(lengths(p,2)-lengths(cut,2))
    gap=1000*(norm(p[1]-p[0])-norm(cut[1]-cut[0]))
    def area(x):
        a,b,c,d=x[:,:-1,:-1],x[:,:-1,1:],x[:,1:,:-1],x[:,1:,1:]
        return (norm(np.cross(b-a,d-a))+norm(np.cross(d-a,c-a))).sum(axis=(1,2))
    return [*abs(warp).max(axis=1),*abs(weft).max(axis=1),abs(gap).max(),*(100*(area(p)/area(cut)-1))]


def report(folder=room,clip='chr_run'):
    d=folder/'lower289'/clip
    data=json.loads(gzip.decompress((d/'walls.json.gz').read_bytes()))
    assert data['served']['studio.js']==digest(folder/'studio.js')
    out={}
    for s in data['results']:
        vals={}
        assert data['cuts'].keys()==s['walls'].keys()
        for name,info in data['cuts'].items():
            shape=(2,-1,info['width'],3)
            cut=np.array(info['rest']).reshape(shape)
            p=np.array(s['walls'][name]).reshape(shape)
            vals[name]=metrics(cut,p)
            assert np.isfinite(vals[name]).all()
        out[s['j']]=vals
    for name in data['cuts']:
        print(name, np.max(np.abs([r[name] for r in out.values()]),axis=0).round(4))
    (d/'metrics.json').write_text(json.dumps(out,allow_nan=False))


if __name__=='__main__':report()
