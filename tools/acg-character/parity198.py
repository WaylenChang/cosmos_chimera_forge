"""Verify serial dispatch on fixed-step material output, excluding elapsed wall time."""
from cloth198 import room,base,digest
from review167 import load
from travel185 import run
import sys,json


def verify(tag,expected):
    data=[]
    for d in [base,room]:
        record=load(d/tag,'served.json')
        assert record['studio.js']==digest(d/'studio.js')
        assert record['amemori_sumiha-astra_fit.glb']==digest(base/'amemori_sumiha.glb')
        assert load(d/tag,'mount.json')==load(base/tag,'mount.json')
        clips=load(d/tag,'result.json')
        assert len(clips)==3 and sum(len(a['rows']) for a in clips)==expected
        for clip in clips:
            for r in clip['rows']:
                del r['fitMs']
        data.append(clips)
    if data[0]!=data[1]:
        for a,b in zip(*data,strict=True):
            for x,y in zip(a['rows'],b['rows'],strict=True):
                if x!=y:raise ValueError((a['name'],x['t'],[k for k in x if x[k]!=y[k]]))
        raise ValueError('Clip mismatch')
    print(tag,expected,'exact material records, timing excluded',flush=True)


if __name__=='__main__':
    if '--run' in sys.argv:
        run(room,'challenge')
        run(room,'faces',['chr_atk_sling_whirl','chr_run','chr_interact_pickup'])
    assert (room/'coverage.js').read_bytes()==(room/'travel185.js').read_bytes()
    verify('challenge',84)
    verify('faces',78)
    (room/'parity.json').write_text(json.dumps(dict(source=digest(base/'studio.js'),serial=digest(room/'studio.js'),probe=digest(room/'coverage.js'),poses=162),indent=2))
