// Record actual submissions from the first physical pose. Never warm a live test by seeking.
const fs=require("node:fs"),path=require("node:path"),assert=require("node:assert/strict");
const tag=process.argv[2]||'812f',preset=process.argv[3]||'',n=Number(process.argv[4]||726);
assert(/^(811|812[a-z]?)$/.test(tag));
const home=path.resolve(__dirname,'../../Art/_incoming'),dir=path.join(home,'astraArt18/fitting/motion'+tag);
const {port}=JSON.parse(fs.readFileSync(path.join(dir,'stage.json')));
const out=path.join(home,'motion812',tag,'check-'+Date.now());
fs.mkdirSync(out,{recursive:true});
const save=(k,v)=>fs.writeFileSync(path.join(out,k+'.json'),JSON.stringify(v));
const api="http://127.0.0.1:19383/json/";
const delay=ms=>new Promise(ok=>setTimeout(ok,ms));
const base='http://127.0.0.1:'+port+'/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait='+(process.env.GAIT812||'adv_sword_2h_walk');
function hook(diagnostic){
 const rows=window.rows812=[];
 Object.defineProperty(window,'playback96',{configurable:true,set(p){
  Object.defineProperty(window,'playback96',{writable:true,configurable:true,value:p});
  let last;
  Object.defineProperty(p,'presented806',{configurable:true,get(){return last},set(q){
   last=q;
   if(!window.boot810||boot810.phase==='preparing'&&boot810.prepared==null)return;
   const workers=diagnostic?Object.fromEntries(Object.entries(live415).map(([k,v])=>[k,[v.work,v.wait,...v.phases]])):undefined;
   rows.push({...q,workers,paints:p.stats.paints,initial:p.stats.initial,tri:renderer.info.render.triangles,
    calls:renderer.info.render.calls,blend:!!views[0].sequenceMix,heap:performance.memory.usedJSHeapSize});
  }});
 }});
}
function summary(rows){
 const first=rows[0],last=rows.at(-1),dt=(last.stamp-first.stamp)/1000;
 const ms=rows.slice(1).map((r,i)=>r.stamp-rows[i].stamp);
 const at=ms.indexOf(Math.max(...ms))+1;
 const sorted=ms.slice().sort((a,b)=>a-b);
 const ordered=rows.every((r,i)=>r.steps===first.steps+i&&r.paints===first.paints+i&&r.body===first.body+i&&r.initial===first.initial&&r.tri>0&&Math.abs(r.time-first.time-i/30)<1e-5&&r.done810.length===3&&r.done810.every((k,j)=>k===first.done810[j]+i));
 const fps=ms.length/dt;
 return {dt,ordered,fps,pass:dt>=20&&ordered&&fps>=30&&fps<30.09&&Math.max(last.debt,first.debt)<1/30&&last.debt-first.debt<=.001,
  first:ms[0],median:sorted[Math.floor(ms.length/2)],p95:sorted[Math.floor(.95*ms.length)],worst:sorted.at(-1),at:rows[at]?.steps,clip:rows[at]?.clip,late:ms.filter(x=>x>2000/30).length,
  entry:first.debt*1000,peak:1000*Math.max(...rows.map(r=>r.debt)),end:last.debt*1000};
}
async function main(){
 console.log(out);
 const tab=await fetch(api+'new?about:blank',{method:'PUT'}).then(r=>r.json());
 const socket=new WebSocket(tab.webSocketDebuggerUrl),pending=new Map(),errors=[];
 let id=0;
 try{
  await new Promise((ok,fail)=>{socket.onopen=ok;socket.onerror=fail});
  socket.onmessage=({data})=>{
   const {id,result,error,method,params}=JSON.parse(data);
   if(id&&pending.has(id))pending.get(id)(result,error);
   if(method==='Runtime.exceptionThrown')errors.push(params.exceptionDetails.exception?.description||params.exceptionDetails.text);
   if(method==='Network.responseReceived'&&params.response.status>=400)errors.push(params.response.url+' '+params.response.status);
  };
  function send(method,params={}){
   return new Promise((resolve,reject)=>{
    const key=++id;
    const timer=setTimeout(()=>reject(Error('Timed out '+method)),175000);
    pending.set(key,(result,error)=>{
     clearTimeout(timer);pending.delete(key);
     if(error)reject(Error(JSON.stringify(error)));else resolve(result);
    });
    socket.send(JSON.stringify({id:key,method,params}));
   });
  }
  async function ev(expression){
   if(errors.length)throw Error(errors.join('\n'));
   const r=await send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});
   if(r.exceptionDetails)throw Error(r.result.description||r.exceptionDetails.text);
   return r.result.value;
  }
  await send('Page.enable');await send('Runtime.enable');await send('Network.enable');
  await send('Page.bringToFront');
  await send('Network.setCacheDisabled',{cacheDisabled:true});
  await send('Emulation.setDeviceMetricsOverride',{width:1160,height:820,deviceScaleFactor:1,mobile:false});
  await send('Page.addScriptToEvaluateOnNewDocument',{source:'('+hook.toString()+')('+!!process.env.TRACE812+')'});
  if(process.env.PARITY812)await send('Page.addScriptToEvaluateOnNewDocument',{source:'window.freeze=true'});
  await send('Page.navigate',{url:base});
  for(let j=0;!(await ev("['ready','paused'].includes(window.boot810?.phase)&&views[0]?.bones.size===276&&!!views[0].bendBands"));j++){
   if(j>250)throw Error('Mount timeout');await delay(150);
  }
  const m=await ev("({boot:boot810,clip:views[0].clip.name,count:asset.actualClips.size,role:asset.model.userData.rainProfile,layer:state.layer,outfit:Object.fromEntries(asset.outfit),rate:$('playRate').value,visible:!document.hidden})");
  save('mount',m);assert(m.role==='amemori_sumiha'&&m.layer==='dressed'&&m.rate==='1'&&m.visible);
  for(const slot of ['pack','middle','bottoms','hat','footwear','hands','ear'])assert.equal(m.outfit[slot],'original');
  console.log('Ready',m.boot.ready,m.clip,m.count);
  if(preset)await ev("(()=>{ $('roomTab2').click();document.querySelector('[data-preset=\""+preset+"\"]').click();if($('comboPlay').disabled)throw Error('Invalid preset');$('comboPlay').click();return true})()");
  if(process.env.PARITY812)return await require('./motion812_parity.cjs')({ev,save});
  if(process.env.SHOTS812)return await require('./motion812_views.cjs')({send,ev,out,delay,save});
  const data=await ev("new Promise((ok,no)=>{let j=0;const wait=()=>{if(rows812.length>"+n+")ok({raw:rows812,lanes:live415,freeze:window.freeze,hidden:document.hidden});else if(j++>650)no(Error('Stopped at '+rows812.length));else setTimeout(wait,180)};wait()})");
  save('data',data);
  const rows=data.raw.slice(0,n+1);
  const rec={cold:summary(rows),warm:summary(rows.slice(96)),names:[...new Set(rows.map(r=>r.clip))],errors:Object.values(data.lanes).map(x=>x.errors)};
  rec.resets=Object.values(data.lanes).map(x=>x.resets808);
  rec.load=m.boot.ready;
  rec.continuous=rec.cold.pass&&rec.warm.pass&&rec.cold.late===0&&!rec.errors.some(Boolean);
  save('summary',rec);console.log(rec);
  assert(!data.hidden&&!data.freeze&&!rec.errors.some(Boolean));
  if(errors.length)throw Error(errors.join('\n'));
 }finally{save('errors',errors);socket.close();await fetch(api+'close/'+tab.id)}
}
main().catch(e=>{console.error(e);process.exitCode=1});
