"""Isolated timing diagnostics. These deliberately incomplete frames are never live evidence."""
import json
from profile340 import analyze
from measure328 import run
import stage414

probe="""(async()=>{
 const v=views[0],engine=playback96,gl=renderer.getContext();
 const device=gl.getParameter(gl.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL);
 const wait=()=>new Promise(r=>requestAnimationFrame(r));
 while(engine.stats.steps<10)await wait();
 const output={device};
 async function measure(key,n){
  const start=performance.now(),before={...window.phases105},a=engine.stats.steps;
  while(engine.stats.steps-a<n)await wait();
  const elapsed=performance.now()-start,count=engine.stats.steps-a;
  output[key]={elapsed,count,ms:elapsed/count,phases:Object.fromEntries(Object.entries(phases105)
    .map(([k,v])=>[k,+((v-(before[k]||0))/count).toFixed(3)]).filter(x=>x[1]))};
 }
 await measure("full",8);
 const f=v.fabric26;
 f.tailor.finish=()=>v.join103?.();
 await measure("accessories",50);
 f.swing85.draw=()=>{};
 await measure("bodyHair",80);
 window.fitFrame=()=>{};
 await measure("render",65);
 return output;
})()"""

def diagnostic(code,_,out):
    return code[:code.index(' const result=await ev')]+"""
 await send('Profiler.enable');
 await send('Profiler.start');
 const result=await ev("""+json.dumps(probe)+""");
 const {profile}=await send('Profiler.stop');
 fs.writeFileSync(process.env.OUT+'/cpu.json',JSON.stringify(profile));
 fs.writeFileSync(process.env.OUT+'/diagnostic.json',JSON.stringify(result));
 console.log(process.env.OUT,JSON.stringify(result));
 }
"""+code[code.index(' }finally{ws.close()'):]

if __name__=='__main__':
    analyze(run(True,False,stage414.ROOM,False,diagnostic))
