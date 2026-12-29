// Reuse the existing isolated room session. Never start the browser here.
const fs=require('node:fs'),path=require('node:path');
const port=Number(process.env.ROOM_CDP_PORT);
if(!Number.isInteger(port)||port<1||port>65535)throw Error('Set ROOM_CDP_PORT');
const room=path.resolve(__dirname,'../../Art/_incoming/astraArt18/fitting/rain82body83');
process.chdir(room);
if(!/^[A-Za-z0-9_-]+$/.test(process.env.OUT||''))throw Error('Set OUT to a new study name');
fs.mkdirSync(process.env.OUT);
if(process.argv[2]!=='detail')throw Error('Expected detail');
const base='http://127.0.0.1:18843/';
const roles=['amemori_sumiha'];
const api="http://127.0.0.1:"+port+"/json/";
(async()=>{
 const served={};
 for(const name of ['studio.js',...roles.map(r=>r+'-astra_fit.glb')]){
  const hash=b=>require('node:crypto').createHash('sha256').update(b).digest('hex');
  const response=await fetch(base+name);
  const digest=hash(Buffer.from(await response.arrayBuffer()));
  if(!response.ok||digest!==hash(fs.readFileSync(path.join(room,'.',name.replace('-astra_fit','')))))throw Error('Input mismatch '+name);
  served[name]=digest;
 }
 fs.writeFileSync(process.env.OUT+'/served.json',JSON.stringify(served,null,2));
 const tab=await(await fetch(api+"new?about:blank",{method:"PUT"})).json();
 const ws=new WebSocket(tab.webSocketDebuggerUrl);
 await new Promise(r=>ws.onopen=r);
 const ops=new Map();let id=0,failure;
 ws.onmessage=e=>{const v=JSON.parse(e.data);if(v.id)ops.get(v.id)?.(v.result);if(v.id)ops.delete(v.id);if(v.method==='Runtime.exceptionThrown')failure??=new Error(v.params.exceptionDetails.exception?.description?.slice(0,350))};
 const send=(method,params={})=>new Promise((resolve,reject)=>{
  const key=++id;
  const timer=setTimeout(()=>{ops.delete(key);reject(Error('CDP timeout '+method))},180000);
  ops.set(key,v=>{clearTimeout(timer);if(v===undefined)reject(Error('CDP error '+method));else resolve(v)});
  ws.send(JSON.stringify({id:key,method,params}));
 });
 const ev=async expression=>{if(failure)throw failure;const v=await send("Runtime.evaluate",{expression,returnByValue:true,awaitPromise:true});if(v.exceptionDetails)throw Error(v.result.description||JSON.stringify(v.exceptionDetails));return v.result.value};
 try{
 await send('Network.enable');await send('Network.setCacheDisabled',{cacheDisabled:true});await send('Runtime.enable');await send('Emulation.setDeviceMetricsOverride',{width:1160,height:820,deviceScaleFactor:1,mobile:false});
 for(const r of roles){
 await send("Page.navigate",{url:base+'character-skill-demo.html?character=chr_protagonist_'+r+'&version=local:chr_protagonist_'+r+':astra_fit'});
 for(let retry=0;retry<120;retry++){
  await new Promise(resolve=>setTimeout(resolve,150));
  if(await ev("typeof asset!=='undefined' && asset?.actualClips.size===158 && currentKey.endsWith(':chr_protagonist_"+r+":astra_fit') && views[0]?.bones.size===276 && $('studioProp')?.options.length===15"))break;
  if(retry===119)throw Error('Fitting mount failed: '+r);
 }
 const mount=await ev("({layer:state.layer,outfit:Object.fromEntries(asset.outfit),role:asset.model.userData.rainProfile,bend:!!views[0].bendBands})");
 if(mount.layer!=='dressed'||mount.role!==r||!mount.bend)throw Error('Unexpected initial mount');
 for(const slot of ['pack','middle','bottoms','hat','footwear','hands','ear'])
  if(mount.outfit[slot]!=='original')throw Error('Missing '+slot);
 for(const slot of ['inner','outer','studio_frames'])
  if(mount.outfit[slot]!=='off')throw Error('Unexpected Studio layer '+slot);
 fs.writeFileSync(process.env.OUT+'/mount.json',JSON.stringify(mount));
 const src=fs.readFileSync('studio.js','utf8'),start=src.indexOf(' function relax('),stop=src.indexOf(' const coverage=');
 if(start<0||stop<=start)throw Error('Unexpected motion module');
 await ev(fs.readFileSync(path.join(__dirname,'check_body84.js'),'utf8').replace('// BODY_MOTION',()=>src.slice(start,stop)));
 const cat=await ev("catalog");

 fs.writeFileSync(process.env.OUT+'/cat.json',JSON.stringify(cat))

 const ids=JSON.parse(process.env.IDS||JSON.stringify(cat.map((_,i)=>i)))
 const n=Number(process.env.N||12)
 if(!Number.isInteger(n)||n<1||new Set(ids).size!==ids.length)throw Error('Invalid sample plan');
 const live=process.env.LIVE==='1',batch=live?1:Math.max(1,Math.floor(144/n));
 const phases=process.env.PHASES?JSON.parse(process.env.PHASES):Array.from({length:n},(_,j)=>j/n);
 if(!Array.isArray(ids)||!ids.length||ids.some(i=>!Number.isInteger(i)||i<0||i>=cat.length)||
    !Array.isArray(phases)||!phases.length||phases.some(t=>!Number.isFinite(t)||t<0||t>=1)||
    new Set(phases).size!==phases.length)throw Error('Invalid clip or phase');
 fs.writeFileSync(process.env.OUT+'/plan.json',JSON.stringify({ids,phases,live}));
 for(let at=0;at<ids.length;at+=batch){
 const data=await ev("("+JSON.stringify(ids.slice(at,at+batch)) +").map(i=>audit(i,"+JSON.stringify(phases)+","+live+"))")
 for(const item of data)fs.writeFileSync(process.env.OUT+'/'+item.index+'.json',JSON.stringify(item))
 console.log(new Date().toISOString(),at+data.length,ids.length)
 }
 }
 }finally{ws.close();await fetch(api+"close/"+tab.id)}
})().catch(e=>{console.error(e);process.exitCode=1})
