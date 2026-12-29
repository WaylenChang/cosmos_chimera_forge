"""Test a material-path optimization on identical measured browser inputs."""
from cloth205 import room
from cloth203 import here
from profile205 import instrument
from replay161 import build_replay
import json
import subprocess


def optimize(code):
    a=code.index("   const g=direction[f].setScalar(0);")
    b=code.index("  }\n  if(Math.max(Math.abs(error",a)
    z=code.index("  const cross=.04*direction",b)
    # Skip projection work once both material errors are inside tolerance.
    code=code[:a]+code[b:z]+"  for(let f=0;f<2;f++){\n   const dir=edges[f];\n"+code[a:b]+"  }\n"+code[z:]
    a=code.index(' const original166=modes.map')
    z=code.index('  for(let c=0;c<W;c++){',a)
    code=code[:a]+""" const bases=[false,true].map(hinge=>modes.map(m=>{
  const weight=m.weight.map((v,r)=>v*(hinge?smooth26(11,19,r):1));
  const difference=weight.map((v,r)=>r?v-weight[r-1]:0);
  return {weight,difference,force:m.force,inv:m.inv};
 }));
 const slope=unit.map((v,r)=>r?v-unit[r-1]:0);
 let active=bases[0];
 return (hinge=false,selection=null)=>{
  active=bases[+hinge];
"""+code[z:]
    a=code.index(' function lengthStep(c,')
    z=code.index(' const error=[0,0]',a)
    snippet=code[a:z].replace('of modes','of active').replace('m.weight[r]-m.weight[r-1]','m.difference[r]').replace('unit[r]-unit[r-1]','slope[r]')
    return code[:a]+snippet+code[z:]


if __name__=='__main__':
    src=build_replay(room,'surface166.cjs')
    for name,program in [('fast',optimize(src)),('reference',src)]:
        result=subprocess.run(['node',here/'browserReplay200.cjs',room/'bowShots/result.json'],
            input=instrument(program).encode(),check=True,stdout=subprocess.PIPE,timeout=360)
        report=json.loads(result.stdout)
        assert len(report['samples'])==13 and report['peakMM']<1e-5
        print(name,report['peakMM'],sum(r['timings205']['paths']['ms'] for r in report['samples'])/13,flush=True)
        (room/(name+'Paths.json')).write_text(json.dumps(report,indent=2))
