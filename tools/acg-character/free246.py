"""Test the corner load on the same incoming world-space cloth and solid arm."""
from cloth242 import room,digest
from check236 import check
from probe214 import change
from tempfile import TemporaryDirectory
from pathlib import Path
import json,shutil


def trial(code,label,source=room,tag='impact246',count=3):
    with TemporaryDirectory(dir=room) as tmp:
        d=Path(tmp)
        (d/'studio.js').write_bytes(code.encode())
        check(d,source,tag,count,diagnostic=True)
        out=room/(label+'.json')
        shutil.copyfile(d/'spread.json',out)
    data=json.loads(out.read_bytes())['samples']
    for s in data:
        rows=s['timings205']
        print(s['motion'],s['after'],round(max(r['residual'] for r in rows),3),'drop/rise/turn/total',
              [[round(r['edge'][k],1) for k in ['drop','rise','turn','total']] for r in rows[::2]],flush=True)


if __name__=='__main__':
    code=(room/'studio.js').read_text(encoding='utf8')
    trial(change(code,'turn163(draw154,.20);',''),'free246')
