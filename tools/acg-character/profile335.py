"""Attribute nested sleeve refinement work on identical recorded inputs."""
from replay333 import solver
from perf333 import room, release
import subprocess
import sys

js=solver(room)
names=['select206','contact201','route185','wrap161','turn163','slit166','compression170','strip183',
       'transport181','slide188','support172','resolve196','evaluate185','refine285','rim208','settle210',
       'relax212','spread238','spread239','finish254','shell210','fold212','span270','tape278','crown208']
bind=''.join(f'{n}=profile("{n}",{n});' for n in names)
js=js.replace('trace163("surface");select206();',bind+'trace163("surface");select206();')
js=js.replace('const weave=weave158','let weave=weave158')
js=js.replace(bind,"weave=profile('weave',weave);paths=profile('paths',paths);"+bind)
driver="""
const THREE=require('./vendor/three.min.js'),V=THREE.Vector3;globalThis.window={};
const smooth26=(a,b,x)=>THREE.MathUtils.smoothstep(x,a,b);
const fs=require('fs');
const {results,tri,meshIds}=JSON.parse(fs.readFileSync(process.argv[2]));
let records={},spent=0;
function profile(name,fn){
 return (...args)=>{
  const group=name==='weave'?name+':'+String(args[0]):name;
  const row=records[group]??={total:0,calls:0};
  const child=spent,start=performance.now();
  const result=fn(...args);
  const elapsed=performance.now()-start;
  row.calls++;row.total+=elapsed-(spent-child);spent=child+elapsed;
  return result;
 }
}
const trial=TRIAL;
for(const [index,sample] of results.slice(0,Number(process.argv[3])).entries()){
 const t=performance.now();
 for(const state of sample.material)trial({...state,sample});
 records.other={total:performance.now()-t-spent,calls:1};
 console.log(index,sample.motion,Object.entries(records).sort((a,b)=>b[1].total-a[1].total).slice(0,10)
   .map(([name,row])=>name+'='+row.total.toFixed(1)+'/'+row.calls).join(' '));
 records={};spent=0;
}
"""
subprocess.run(['node','-',release.BASE/'rain82cloth293/bowShots/result.json',sys.argv[1] if len(sys.argv)>1 else '13'],
               input=driver.replace('TRIAL',js).encode(),check=True,
               creationflags=getattr(subprocess,'BELOW_NORMAL_PRIORITY_CLASS',0))
