"""Test partial sliding on the identical incoming material and support history."""
from cloth266 import room,shoulder,change
from check236 import check
from tempfile import TemporaryDirectory
from pathlib import Path
import json


def probe(fraction):
    with TemporaryDirectory(dir=room) as tmp:
        d=Path(tmp)
        code=change((room/'studio.js').read_text(encoding='utf8'),'1-slip201*Math.min(.95,inset/span)',f'1-{fraction}*slip201*Math.min(.95,inset/span)')
        (d/'studio.js').write_bytes(code.encode())
        check(d,shoulder,'bend266',3,diagnostic=True)
        data=json.loads((d/'spread.json').read_bytes())
        for s in data['samples']:
            rows=s['timings205']
            print('partial',fraction,s['motion'],sum(s['after']),*[round(r['now'],1) for r in rows[:2]],
                  *[sum(r['after'][key] for r in rows) for key in ('thin','reversed','opposed')],
                  *[round(max(r['history'][key] for r in rows[:2]),1) for key in ('peak','rms')],flush=True)
        (room/f'partial{fraction}.json').write_bytes((d/'spread.json').read_bytes())


if __name__=='__main__':
    for x in (1,.5,.75,.25):probe(x)
