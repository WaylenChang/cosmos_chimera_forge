"""Compare the shared edge pressure with identical contact histories."""
from cloth287 import material,base,source,check,change
from tension284 import subset
from pathlib import Path
from tempfile import TemporaryDirectory
import json


def pressure(code,strength):
    code=material(code)
    code=change(code,'limit,sign,gauge,finished=false){','limit,sign,gauge,finished=false,pressure=0){')
    code=change(code,'inward171,thickness172,finished))break;',f'inward171,thickness172,finished,finished?{strength}:0))break;')
    code=change(code,'   force.fill(0);\n   for(let c=1;c<w;c++){','''   force.fill(0);
   let compression=0;
   if(pressure){
    let now=0;
    for(let c=1;c<w;c++)now+=p[c].distanceTo(p[c-1]);
    compression=pressure*Math.max(0,target-now)/(w-1);
   }
   for(let c=1;c<w;c++){''')
    return change(code,'    d.multiplyScalar((ideal-l)/l);','    d.multiplyScalar((ideal-l+compression)/l);')


if __name__=='__main__':
    with TemporaryDirectory(dir=base) as tmp:
        root=Path(tmp)
        subset(root,source,'width262',['chr_run_0','chr_run_1'])
        for k in [1,3,8]:
            d=root/str(k)
            d.mkdir()
            (d/'studio.js').write_bytes(pressure((base/'studio.js').read_text(encoding='utf8'),k).encode())
            check(d,root,'width262',2,diagnostic=True)
            raw=(d/'spread.json').read_bytes()
            for s in json.loads(raw)['samples']:
                print(k,s['motion'],s['after'],[(round(r['now'],3),round(r['local']['rms'],4),round(r['after']['areaPct'],3)) for r in s['timings205'][:2]],flush=True)
            (base/f'pressure288_{k}.json').write_bytes(raw)
