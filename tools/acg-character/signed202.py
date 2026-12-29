"""Separate transverse stretch and compression using the mounted browser grids."""
from audit202 import stick,room,series
import json


def signed(key, room=room, stick=stick):
    records=[]
    for a,b in zip(series(stick,key),series(room,key),strict=True):
        assert a['name']==b['name']
        for i,(x,y) in enumerate(zip(a['rows'],b['rows'],strict=True)):
            def split(r):
                return [(max(0,s[1]),max(0,-s[0])) for s in r['strain']]
            for j,(u,v) in enumerate(zip(split(x),split(y),strict=True)):
                records.append(dict(motion=a['name'],step=i,panel=j,tensionBefore=u[0],
                    tensionAfter=v[0],compressionBefore=u[1],compressionAfter=v[1],
                    tensionDelta=v[0]-u[0],compressionDelta=v[1]-u[1],
                    thinDelta=y['walls'][j]['thin']-x['walls'][j]['thin']))
    return records


if __name__=='__main__':
    rows=signed('challenge')+signed('faces')
    assert len(rows)==648
    for field in ['tensionDelta','compressionDelta']:
        print(field,sum(r[field]>1e-6 for r in rows),max(rows,key=lambda r:r[field]))
    (room/'signed.json').write_text(json.dumps(rows,indent=2))
