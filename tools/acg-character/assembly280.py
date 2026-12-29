"""Check binding bend forces during membrane assembly on the same arm histories."""
from cloth278 import room as base,trial,change
from cloth199 import embed_kernel
from tempfile import TemporaryDirectory
from pathlib import Path
import json


def kernel(folder,condition):
    code=(base/'studio.js').read_text(encoding='utf8')
    k=(base/'weave.c').read_text()
    marker='   warp182[i]=tangent182(warp182[i],i);'
    block="""   // Add the binding's internal bend force to the membrane assembly.
   // Neighbour reactions cancel before projection onto the moving support.
   if(i%W>=W-5){
    V lo=sub(p[i],p[i-W]),hi=sub(p[i+W],p[i]);
    double l=length(lo),h=length(hi);
    if(l>1e-7&&h>1e-7){
     lo=scale(lo,1/l);hi=scale(hi,1/h);
     double cosine=dot(lo,hi),k=WEIGHT*l*l*h*h/(l*l+h*h);
     V a=scale(sub(scale(lo,cosine),hi),k/l);
     V b=scale(sub(lo,scale(hi,cosine)),k/h);
     if(i>=2*W)delta[i-W]=add(delta[i-W],a);
     if(i<N-2*W)delta[i+W]=add(delta[i+W],b);
     delta[i]=sub(delta[i],add(a,b));
    }
   }
  }
  for(int i=W;i<N-W;i++){
""".replace('WEIGHT',str(condition))
    k=change(k,marker,block+marker)
    return embed_kernel(base,folder,code,k,strip_debug=True)


if __name__=='__main__':
    for label,condition in [('light',.03),('medium',.12),('firm',.35)]:
        with TemporaryDirectory(dir=base) as scratch:
            d=Path(scratch)
            (d/'studio.js').write_bytes(kernel(d,condition).encode())
            trial(d,'impact246')
            raw=(d/'impact246.json').read_bytes()
            result=json.loads(raw)
            print(label,[[round(r['edge']['turn'],2) for r in s['timings205']] for s in result['samples']])
            (base/f'assembly280_{label}.json').write_bytes(raw)
