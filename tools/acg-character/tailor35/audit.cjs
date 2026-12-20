// Reuse the existing isolated room session. Never start the browser here.
const fs=require('node:fs'),path=require('node:path');
const port=Number(process.env.ROOM_CDP_PORT);
if(!Number.isInteger(port)||port<1||port>65535)throw Error('Set ROOM_CDP_PORT');
process.chdir(__dirname);
if(process.argv[2]!=='detail')throw Error('Expected detail');
const base='http://127.0.0.1:18377/';
const roles=process.argv.slice(3);
if(!roles.length||roles.some(r=>!['roen','yeh_chengxi','amemori_sumiha'].includes(r)))throw Error('Expected fitting role(s)');
const api="http://127.0.0.1:"+port+"/json/";
(async()=>{
 const served={};
 for(const name of ['studio.js',...roles.map(r=>r+'-astra_fit.glb')]){
  const hash=b=>require('node:crypto').createHash('sha256').update(b).digest('hex');
  const response=await fetch(base+name);
  const digest=hash(Buffer.from(await response.arrayBuffer()));
  if(!response.ok||digest!==hash(fs.readFileSync(path.join(__dirname,'.',name.replace('-astra_fit','')))))throw Error('Input mismatch '+name);
  served[name]=digest;
 }
 fs.writeFileSync(process.env.OUT+'/served.json',JSON.stringify(served,null,2));
 const tab=await(await fetch(api+"new?about:blank",{method:"PUT"})).json();
 const ws=new WebSocket(tab.webSocketDebuggerUrl);
 await new Promise(r=>ws.onopen=r);
 const ops=new Map();let id=0,failure;
 ws.onmessage=e=>{const v=JSON.parse(e.data);if(v.id)ops.get(v.id)(v.result);if(v.id)ops.delete(v.id);if(v.method==='Runtime.exceptionThrown')failure??=new Error(v.params.exceptionDetails.exception?.description?.slice(0,350))};
 const send=(method,params={})=>new Promise(r=>{ops.set(++id,r);ws.send(JSON.stringify({id,method,params}))});
 const ev=async expression=>{if(failure)throw failure;const v=await send("Runtime.evaluate",{expression,returnByValue:true,awaitPromise:true});if(v.exceptionDetails)throw Error(v.result.description||JSON.stringify(v.exceptionDetails));return v.result.value};
 try{
 await send('Runtime.enable');await send('Emulation.setDeviceMetricsOverride',{width:1160,height:820,deviceScaleFactor:1,mobile:false});
 for(const r of roles){
 await send("Page.navigate",{url:base+'character-skill-demo.html?character=chr_protagonist_'+r+'&version=local:chr_protagonist_'+r+':astra_fit'});
 for(let retry=0;retry<120;retry++){
  await new Promise(resolve=>setTimeout(resolve,150));
  if(await ev("typeof asset!=='undefined' && asset?.actualClips.size===158 && currentKey.endsWith(':chr_protagonist_"+r+":astra_fit') && views[0]?.bones.size===276 && $('studioProp')?.options.length===15"))break;
  if(retry===119)throw Error('Fitting mount failed: '+r);
 }
 console.log(await ev("[$('modelMessage').hidden,currentKey,asset?.actualClips.size,views[0]?.bones?.size,$('wardrobeSlot').options.length,$('version').value]"));


 await new Promise(resolve=>setTimeout(resolve,550));
 fs.writeFileSync(process.env.OUT+'/'+r+'-ui.jpg',Buffer.from((await send('Page.captureScreenshot',{format:'jpeg'})).data,'base64'));
 console.log(await ev("[character.selectedOptions[0].textContent,document.getElementById('sourceNote').textContent,version.selectedOptions[0].textContent,THREE.REVISION,$('paintPreview')?.outerHTML,$('paintPreview')?.getBoundingClientRect().width]"));
 await ev(fs.readFileSync('audit.js','utf8'));
 const cat=await ev("catalog");
 if(cat.length!==158)throw Error('Incomplete catalog');
 const out=process.env.OUT;
 fs.writeFileSync(out+'/'+r+'.json',JSON.stringify(cat));
 const order=cat.map((a,i)=>i).sort((i,j)=>Number(cat[j][1]==='chr_run')-Number(cat[i][1]==='chr_run'));
 for(const index of order.slice(0,Number(process.env.LIMIT||158)))for(const style of ['original','alternate']){
  const key=r+'-'+style+'-'+index;
  console.log('start',key);
  const row=await ev('audit('+JSON.stringify(style)+','+index+',30)');
  if(row.clip!==cat[index][1]||row.index!==index||row.role!==r||row.style!==style)throw Error(key);
  for(const [i,url] of row.tex.entries())fs.writeFileSync(out+'/'+key+'-'+i+'.jpg',Buffer.from(url.split(',')[1],'base64'));
  delete row.tex;row.key=key;
  if(index===order[0]){
   const second=await ev('audit('+JSON.stringify(style)+','+index+',60)');
   delete second.tex;row.fine=second;
  }
  fs.appendFileSync(out+'/rows.jsonl',JSON.stringify(row)+'\n');
  console.log('done',key,row.peak,row.tail,row.names);
 }
 }
 if(failure)throw failure;

 }finally{ws.close();await fetch(api+"close/"+tab.id)}
})().catch(e=>{console.error(e);process.exitCode=1})
