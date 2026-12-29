"""Audit wall defects against the actual winding and world-space triangles."""
from cloth209 import base,room
from pathlib import Path
import json
import numpy as np


def read(folder):
    data=json.loads((folder/'bowShots/result.json').read_bytes())
    names=[r['motion'] for r in data['results']]
    pos=np.array([[a['points'][:4674] for a in r['panels']] for r in data['results']])
    outside,inside=np.split(pos,2,axis=2)
    return names,outside,inside-outside,data['meshIds']


def lengths(x):
    return np.linalg.norm(x,axis=-1)


def surfaces(p,d,ids):
    stats=[]
    for f,pieces in enumerate(ids):
        tri=np.vstack([np.asarray(a).reshape(-1,3) for a in pieces])
        tri=tri[np.max(tri,axis=1)<2337]
        if tri.shape!=(4480,3):
            raise ValueError('Unexpected topology')
        def normals(x):
            a,b,c=np.moveaxis(x[:,f,tri],2,0)
            return np.cross(b-a,c-a)
        surface=normals(p)
        lining=normals(p+d)
        gauge=d[:,f,tri]
        projection=-np.sum(surface*gauge.sum(axis=2),axis=-1)/(lengths(surface)*lengths(gauge).sum(axis=2))
        orientation=np.sum(surface*lining,axis=-1)/lengths(surface)**2
        stats.append(dict(thin=projection<.5,reversed=projection<0,opposed=orientation<0,
                          row=tri.min(axis=1)//57,projection=projection,orientation=orientation))
    return stats


def audit(old,new):
    names,p,d,ids=read(old)
    more,q,e,other=read(new)
    if names!=more or ids!=other:
        raise ValueError('Unmatched samples')
    delta=lengths(p-q)*1000
    error=np.abs(lengths(d)-lengths(e))*1000
    cosine=np.sum(d*e,axis=-1)/(lengths(d)*lengths(e))
    report=dict(outerMM=float(delta.max()),gaugeDeltaMM=float(error.max()),
                turnDegrees=float(np.degrees(np.arccos(cosine.clip(-1,1))).max()))
    before=surfaces(p,d,ids)
    after=surfaces(q,e,ids)
    for key in ['thin','opposed','reversed']:
        a,b=(np.stack([s[key] for s in u],axis=1) for u in (before,after))
        report[key]=dict(before=int(a.sum()),after=int(b.sum()),added=int((b&~a).sum()),
                         recovered=int((a&~b).sum()))
        report[key]['addedByPose']={
            name:[int(panel.sum()) for panel in new_hits]
            for name,new_hits in zip(names,b&~a,strict=True) if new_hits.any()
        }
        report[key]['byRow']=sum(np.bincount(s['row'],weights=s[key].sum(axis=0),minlength=40)
                                 for s in after).astype(int).tolist()
    return report


if __name__=='__main__':
    report=audit(base,room)
    print(report)
    if report['outerMM']>1e-5 or report['gaugeDeltaMM']>.001:
        raise ValueError('Outer surface or thickness changed')
    (room/'wallAudit.json').write_text(json.dumps(report,indent=2))
