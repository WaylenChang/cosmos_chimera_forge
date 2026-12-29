"""Exercise a compiled path step without mutating the served player."""
from cloth206 import room as base, here
from cloth199 import embed_kernel
from replay161 import build_replay
from profile205 import instrument
from tempfile import TemporaryDirectory
from pathlib import Path
import subprocess
import json
import sys


def compile_player(tmp):
    code=(base/'studio.js').read_text(encoding='utf8')
    kernel=(base/'weave.c').read_text()+'\n'+(here/'path207.c').read_text()+'\n'+(here/'pair207.c').read_text()
    code=embed_kernel(base,tmp,code,kernel)
    for old,new in [
        ('function sleevePaths(rest,faces,clear){','function sleevePaths(rest,faces,clear,weave){'),
        ('const paths=sleevePaths(rest,draw154,clear),weave=weave158(rest,draw154,clear,planes162,segments,panels);',
         'const weave=weave158(rest,draw154,clear,planes162,segments,panels),paths=sleevePaths(rest,draw154,clear,weave);'),
        ('if(refresh)upload169();','''if(refresh)upload169();
  if(balance==='line207')return {api,solve169};'''),
        ('  active=bases[+hinge];','''  active=bases[+hinge];
  const {api,solve169}=weave('line207',true);
  const buf=new Float64Array(api.memory.buffer,api.pathBuffer207(),8*41+7+3*W);
  buf.set(unit);
  for(let m=0;m<7;m++){
   buf.set(active[m].weight,(m+1)*41);
   buf[8*41+m]=active[m].inv;
  }
  for(let f=0;f<2;f++)buf.set(lengths[f],8*41+7+f*W);
  for(let c=0;c<W;c++)buf[8*41+7+2*W+c]=.0045+.002*(1-smooth26(0,6,c));'''),
    ]:
        if code.count(old)!=1:
            raise ValueError(old)
        code=code.replace(old,new)
    a=code.index("   for(const [f,face] of faces.entries()){",code.index("  const {api,solve169}=weave("))
    z=code.index("  }\n };",a)
    code=code[:a]+"""   for(let f=0;f<2;f++)for(let i=c;i<=end;i+=W)faces[f][i].toArray(solve169[f].buf,i*3);
   api.pair207(c,+hinge);
   for(let f=0;f<2;f++)for(let i=c;i<=end;i+=W)faces[f][i].fromArray(solve169[f].buf,i*3);
"""+code[z:]
    a=code.index(' const edges=faces.map',code.index('function sleevePaths('))
    z=code.index(' const bases=[false,true].map',a)
    code=code[:a]+""" const modes=Array.from({length:7},(_,k)=>({
  weight:Array.from({length:41},(_,r)=>Math.sin((k+1)*Math.PI*r/40)),inv:1/(20*(1+.2*k*k))
 }));
 const unit=Array.from({length:41},(_,r)=>smooth26(0,40,r));
"""+code[z:]
    code=code.replace("  const difference=weight.map((v,r)=>r?v-weight[r-1]:0);\n  return {weight,difference,force:m.force,inv:m.inv};","  return {weight,inv:m.inv};").replace(" const slope=unit.map((v,r)=>r?v-unit[r-1]:0);\n","")
    (tmp/'studio.js').write_bytes(code.encode())
    return code


def measure(folder,inputs):
    code=build_replay(folder,'surface166.cjs')
    code=instrument(code)
    p=subprocess.run(['node',here/'browserReplay200.cjs',inputs],input=code.encode(),
                     check=True,stdout=subprocess.PIPE,timeout=360)
    report=json.loads(p.stdout)
    assert report['peakMM']<1e-5
    print(report['peakMM'],sum(r['timings205']['paths']['ms'] for r in report['samples'])/len(report['samples']),flush=True)
    return report


if __name__=='__main__':
    with TemporaryDirectory(dir=base) as path:
        tmp=Path(path)
        compile_player(tmp)
        for name,d in [('compiled',tmp),('original',base)]:
            report=measure(d,base/'bowShots/result.json')
            (base/(name+'Pair207.json')).write_text(json.dumps(report,indent=2))
