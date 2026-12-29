"""Check binding mobility during nonlinear pitch restoration on the same arm histories."""
from cloth278 import room as base,trial,change
from cloth199 import embed_kernel
from tempfile import TemporaryDirectory
from pathlib import Path
import json


def kernel(folder,condition):
    code=(base/'studio.js').read_text(encoding='utf8')
    k=(base/'weave.c').read_text()
    marker='    if(k==8){for(int i=c+W;i<N-W;i+=W)p[i]=old182[i];break;}'
    k=change(k,marker,marker+'\n    if(c>=tape&&('+condition+'))den=response260(c,tmp,tmp);')
    return embed_kernel(base,folder,code,k,strip_debug=True)


if __name__=='__main__':
    for label,condition in [('extend','error>0'),('both','1'),('shorten','error<0')]:
        with TemporaryDirectory(dir=base) as scratch:
            d=Path(scratch)
            (d/'studio.js').write_bytes(kernel(d,condition).encode())
            trial(d,'impact246')
            raw=(d/'impact246.json').read_bytes()
            result=json.loads(raw)
            print(label,[[round(r['edge']['turn'],2) for r in s['timings205']] for s in result['samples']])
            (base/f'retract279_{label}.json').write_bytes(raw)
