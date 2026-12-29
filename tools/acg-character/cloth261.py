"""Use the sewn binding region for the composite strip response."""
from cloth260 import base,ROOT,digest,publish,wasm97,hold,material
from check236 import check
from tempfile import TemporaryDirectory
from pathlib import Path
import sys,json
room=ROOT/'rain82cloth261'


def stage():
    room.mkdir(exist_ok=True)
    publish(base,room,material(room,2,3,binding=True),19058,19061)


def audit(folder,tag,count):
    check(folder,base,tag,count,diagnostic=True,output=tag+'261.json')
    samples=json.loads((folder/(tag+'261.json')).read_bytes())['samples']
    for s in samples:
        rows=s['timings205']
        print('audit',s['motion'],sum(s['after']),*[round(max(r[key] for r in rows),2) for key in ('old','now')],
            *[round(r['edge']['turn'],1) for r in rows[::2]],flush=True)
    for phase in ('before','after'):
        print('audit',phase,*[sum(r[phase][key] for s in samples for r in s['timings205']) for key in ('thin','reversed','opposed')])


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    elif '--hold' in sys.argv:hold(room)
    elif '--audit' in sys.argv:
        audit(room,'impact246',3)
        audit(room,'bowShots',13)
    else:stage()
