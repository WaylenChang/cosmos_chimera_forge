// Probe submit-to-render latency, RAF delivery and worker costs on the mounted actor.
const fs=require("node:fs"),path=require("node:path");
const target=process.env.ROOM808||'807b';
const room=path.resolve(__dirname,'../../Art/_incoming/astraArt18/fitting/motion'+target);
const port=JSON.parse(fs.readFileSync(path.join(room,'stage.json'))).port;
let code=fs.readFileSync(path.join(__dirname,'motion806_check.cjs'),'utf8');
function edit(old,value){
 if(code.split(old).length!==2)throw Error(old);
 code=code.replace(old,()=>value);
}
edit("motion797/room806","motion810/profile/"+target);
edit("19617:19618","19617:"+port);
edit("actualClips.size===694","actualClips.size===774&&window.boot810?.phase==='ready'");
edit(" const paint={},render=renderer.render;",` const paint={},render=renderer.render;
 const log=[],o=phase105,origin=performance.now();
 const track=(k,...args)=>log.push([performance.now(),k,...args]);
 window.phase105=function(k){track(k||'begin');o(k)};
 const gpu=renderer.getContext(),ext=gpu.getExtension('WEBGL_debug_renderer_info');
 const device=ext?gpu.getParameter(ext.UNMASKED_RENDERER_WEBGL):'unavailable';`);
edit("  const result=render.call(this,scene,camera);",`  track('renderer');
  const result=render.call(this,scene,camera);
  track('submitted',clock,engine.debt,performance.memory.usedJSHeapSize,window.body103.stats.bodyWait,...Object.values(live415).flatMap(s=>[s.work,s.wait,...s.phases]));`);
edit("  if(engine.stats.paints===previous)continue;","  track('raf');if(engine.stats.paints===previous)continue;");
edit("  if(!warm||(!start&&frame.debt>=1/30&&now-warm.now<45000))continue;","  if(!warm)continue;");
edit(" const end=snap();renderer.render=render;"," const end=snap();renderer.render=render;window.phase105=o;");
edit("return {summary,marks,start,end,warm};","return {summary,marks,start,end,warm,device,log,origin};");
if(process.env.TRACE808){
 edit(" let id=0;",` let id=0;
 const items=[];
 let finish;
 const traceEnd=new Promise(ok=>finish=ok);`);
 edit("   if(id&&pending.has(id))",`   if(method==='Tracing.dataCollected')for(const e of params.value)if(e.ph==='M'||e.dur>=400||e.name==='TimeStamp')items.push([e.pid,e.tid,e.ts,e.dur,e.name,e.ph==='M'?e.args.name:e.args?.data?.message]);
   if(method==='Tracing.tracingComplete')finish();
   if(id&&pending.has(id))`);
 edit("  await send('Page.navigate'",`  await send('Tracing.start',{categories:'devtools.timeline,v8,v8.execute,blink.user_timing,disabled-by-default-v8.gc,toplevel,gpu',transferMode:'ReportEvents'});
  await send('Page.navigate'`);
 edit("  save('errors',errors);",`  await send('Tracing.end');await traceEnd;save('timeline',items);
  save('errors',errors);`);
 edit("  track('submitted',clock", "  console.timeStamp('tick'+clock);track('submitted',clock");
}
if(process.env.HEAP808){
 edit("  if(mode==='audit')",`  await send('HeapProfiler.startSampling',{samplingInterval:65536,includeObjectsCollectedByMinorGC:true,includeObjectsCollectedByMajorGC:true});
  await send('Profiler.enable');await send('Profiler.start');
  if(mode==='audit')`);
 edit("  save('errors',errors);",`  save('cpu',(await send('Profiler.stop')).profile);
  save('heap',(await send('HeapProfiler.stopSampling')).profile.head);
  save('errors',errors);`);
}
if(process.env.STALL808){
 if(!process.env.TRACE808)throw Error("STALL808 requires TRACE808");
 edit("performance.now()+73500","performance.now()+140000");
 edit("if(now-marks[0].now>=20000)break;",`if(now-marks[0].now>=114000||
   (marks.length>12&&now-frame.draw>150))break;`);
 edit("transferMode:'ReportEvents'","options:'record-continuously',transferMode:'ReportEvents'");
 edit("e.dur>=400","e.dur>=1200");
 edit("v8.execute,blink.user_timing,disabled-by-default-v8.gc,toplevel,gpu","toplevel,gpu,cc");
 edit("  track('raf');", "  console.timeStamp('frame'+clock);track('raf');");
 edit("const log=[],o=phase105",`const heartbeat=[];
 const w=new Worker(URL.createObjectURL(new Blob([
  "let a=performance.now();setInterval(()=>{const t=performance.now();if(t-a>35)postMessage([performance.timeOrigin+t,t-a]);a=t},10)"
 ],{type:"text/javascript"})));
 w.onmessage=e=>heartbeat.push([e.data[0]-performance.timeOrigin,e.data[1]]);
 const log=[],o=phase105`);
 edit("window.phase105=o;", "window.phase105=o;w.terminate();");
 edit("device,log,origin","device,log,origin,heartbeat,epoch:performance.timeOrigin");
}
if(process.env.LIGHT808){
 if(process.env.STALL808 || process.env.TRACE808)throw Error("Use the light probe separately");
 edit("if(now-marks[0].now>=20000)break;","if(now-marks[0].now>=37000)break;");
 edit("const log=[],o=phase105",`const tasks=[];
 const reporter=new PerformanceObserver(entries=>{for(const e of entries.getEntries())tasks.push([e.startTime,e.duration,e.name])});
 reporter.observe({entryTypes:["longtask","long-animation-frame"]});
 const stalls=[];
 let last=performance.now();
 const beat=setInterval(()=>{const t=performance.now();if(t-last>65)stalls.push([last,t]);last=t},20);
 const log=[],o=phase105`);
 edit("window.phase105=o;", "window.phase105=o;clearInterval(beat);reporter.disconnect();");
 edit("device,log,origin","device,log,origin,tasks,stalls");
}
new Function('require','__dirname','process',code)(require,__dirname,process);
