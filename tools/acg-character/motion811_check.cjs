const fs=require('node:fs'),path=require('node:path');
const root=path.resolve(__dirname,'../../Art/_incoming/motion811');
const api='http://127.0.0.1:19383/json/';
const delay=ms=>new Promise(resolve=>setTimeout(resolve,ms));
async function run(port,task,pageURL){
 const tab=await fetch(api+'new?about:blank',{method:'PUT'}).then(r=>r.json());
 const ws=new WebSocket(tab.webSocketDebuggerUrl);
 const ops=new Map(),errors=[];let id=0;
 const send=(method,params={})=>new Promise((ok,no)=>{
   const key=++id,timer=setTimeout(()=>no(Error('Timeout '+method)),85000);
   ops.set(key,m=>{clearTimeout(timer);ops.delete(key);if(m.error)no(Error(m.error.message));else ok(m.result)});
   ws.send(JSON.stringify({id:key,method,params}));
 });
 const ev=async expression=>{
   if(errors.length)throw Error(errors[0]);
   const r=await send('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});
   if(r.exceptionDetails)throw Error(r.result.description||JSON.stringify(r.exceptionDetails));return r.result.value;
 };
 const shot=async name=>fs.writeFileSync(path.join(folder,name+'.png'),Buffer.from((await send('Page.captureScreenshot')).data,'base64'));
 const size=(width,height)=>send('Emulation.setDeviceMetricsOverride',{width,height,deviceScaleFactor:1,mobile:false});
 const wait=async query=>{for(let i=0;i<300;i++){if(await ev(query))return;await delay(100)}throw Error('Mount timeout '+query)};
 try{
   await new Promise((ok,no)=>{ws.onopen=ok;ws.onerror=no});
   ws.onmessage=e=>{const m=JSON.parse(e.data);if(m.id)ops.get(m.id)?.(m);if(m.method==='Runtime.exceptionThrown')errors.push(m.params.exceptionDetails.exception?.description||m.params.exceptionDetails.text);if(m.method==='Network.responseReceived'&&m.params.response.status>=400&&!m.params.response.url.endsWith('favicon.ico'))errors.push(m.params.response.url)};
   await send('Runtime.enable');await send('Network.enable');await send('Page.bringToFront');await size(1160,820);
   await send('Page.navigate',{url:pageURL||'http://127.0.0.1:'+port+'/'});
   if(pageURL)await wait("document.readyState==='complete'&&document.images.length>=16");
   else await wait("window.boot810?.phase==='ready'&&views[0]?.bones.size===276&&asset.actualClips.size===774");
   await task({ev,send,shot,size,wait});
   if(errors.length)throw Error(errors[0]);
 }finally{ws.close();await fetch(api+'close/'+tab.id)}
}
const assert=require('node:assert/strict');
const data=JSON.parse(fs.readFileSync(path.join(root,'catalog.json')));
const parent=path.join(root,'../astraArt18/fitting/motion811');
const pins=JSON.parse(fs.readFileSync(path.join(parent,'811.json')));
const receipt=process.argv.find(k=>/^checks-\d+$/.test(k));
const folder=path.join(root,receipt||'checks-'+Date.now());
if(!receipt)fs.mkdirSync(folder);
const log=(...a)=>{console.log(...a);fs.appendFileSync(path.join(folder,'progress.log'),new Date().toISOString()+' '+a.join(' ')+'\n')};
const write=(k,d)=>fs.writeFileSync(path.join(folder,k+'.json'),JSON.stringify(d,null,1));
const {createHash}=require('node:crypto');
async function verify(){
 for(const key of ['studio.js','amemori_sumiha.glb']){
  const res=await fetch('http://127.0.0.1:19641/'+key.replace('.glb','-astra_fit.glb'));
  assert.equal(createHash('sha256').update(Buffer.from(await res.arrayBuffer())).digest('hex'),pins.inputs[key]);
 }
 write('pins',pins);log('Verified player and model');
}
async function review({ev,shot,wait,size,send}){
 await wait("views[0].socialPose&&clock>.65&&$('social811').offsetWidth");
 const click=s=>ev('document.querySelector('+JSON.stringify(s)+').click()');
 const choose=(id,value)=>ev("(()=>{const e=$('social-"+id+"');e.value='"+value+"';e.dispatchEvent(new Event('change',{bubbles:true}));return e.value})()");
 const advance=async seconds=>{
  const end=await ev('clock+'+seconds);
  await wait('clock>='+end);
 };
 const mount=await ev("({state,clip:views[0].clip.name,outfit:Object.fromEntries(asset.outfit),face:!!views[0].face811,version:currentKey,boot:window.boot810.phase,speed:$('playRate').value})");
 write('mount',mount);
 assert.equal(mount.state.layer,'dressed');assert.equal(mount.clip,'chr_idle');
 for(const k of ['pack','middle','bottoms','hat','footwear','hands','ear'])assert.equal(mount.outfit[k],'original');
 if(process.argv.includes('--rate'))return timing(ev);
 if(process.argv.includes('--profile')){
  await click('[data-social="bow_thanks"]');
  await advance(1.05);
  await ev("window.freeze=true");
  await delay(230);
  write('bow',await ev(`Object.fromEntries(['Head','UpperChest','Hips','RightHand','LeftHand','RightLowerArm','LeftLowerArm','RightIndexDistal','LeftIndexDistal'].map(name=>[name,views[0].bones.get(name).getWorldPosition(new THREE.Vector3()).toArray()]))`));
  for(const [k,y] of ['0','-.84','1.55'].entries()){
   await ev("yaw="+y+"-.27;window.dispatchEvent(new Event('resize'));true");
   await delay(150);await shot('bow'+k);
  }
  log('Bow samples');return;
 }
 const crop=async (name,x=348,y=240,width=470,height=360)=>{
  const cap=await send('Page.captureScreenshot',{clip:{x,y,width,height,scale:1}});
  fs.writeFileSync(path.join(folder,name+'.png'),Buffer.from(cap.data,'base64'));
 };
 const check=async()=>{
  assert.ok(await ev("!!views[0].face811&&[...views[0].bones.values()].every(b=>b.matrixWorld.elements.every(Number.isFinite))"));
 };
 const controls=await ev("({hands:$('social-handR').length,poses:$('social-pose').length,mouth:$('social-mouth').length,gestures:$('social-gestureL').length,faces:document.querySelectorAll('[data-face]').length,actions:document.querySelectorAll('[data-social]').length})");
 assert.deepEqual(controls,{hands:20,poses:21,mouth:10,gestures:Object.keys(data.gestures).length+1,faces:20,actions:16});
 write('controls',controls);
 if(!process.argv.includes('--switch')){
 log('Face selection');
 await shot('entry');
 await click('#social811 input[type=checkbox]:last-child');
 await click('#social811 details:last-child label:last-child input');
 await ev("window.freeze=true");
 await delay(180);const before=await ev("clock");
 for(const [id,row] of Object.entries(data.states)){
  await click('[data-face="'+id+'"]');
  await wait("document.querySelector('#social811 output').textContent==='"+row.face+"'");
  await delay(120);await check();await crop(id);
 }
 assert.equal(await ev('clock'),before);
 await click('[data-face="awestruck_sparkle"]');
 for(const [index,y] of [-.94,.94].entries()){
  await ev("yaw="+(y-.27)+";window.dispatchEvent(new Event('resize'))");await delay(150);
  await crop('angle'+index,308,100,555,560);
 }
 await ev("yaw=-.27");
 await click('#social811 .top811 button:first-of-type');
 if(await ev("state.part==='head'"))await click('#social811 .top811 button[aria-label="臉部特寫／全身"]');
 log('Scenario presets');
 for(const [id,row] of Object.entries(data.states)){
  await click('[data-face="'+id+'"]');await advance(.57);
  await check();await crop('p-'+id,343,80,480,620);
  assert.equal(await ev("document.querySelector('[data-face="+id+"]').getAttribute('aria-pressed')"),'true');
 }
 await click('[data-face="idle_neutral"]');await advance(.42);
 log('One-shot actions and speech with timed recovery');
 for(const [id,row] of Object.entries(data.actions)){
  const el='[data-social="'+id+'"]';
  await click(el);await advance(row.seconds*(id.startsWith('rps') ? .65:id==='nod_yes' ? .24:.36));
  await check();await crop('a-'+id,343,80,480,620);
  if(id==='talk_lipsync')await click(el);
  await wait("document.querySelector('[data-social="+id+"]').getAttribute('aria-pressed')==='false'");
 }
 log('Independent channels and left-handed playback');
 await choose('dominant','L');await click('[data-social="greet_wave"]');await advance(.85);
 await crop('left-wave',343,80,480,620);await click('[data-social="nod_yes"]');
 await advance(.4);await click('#social811 .top811 button[aria-label="停止疊加動作與說話"]');
 await choose('pose','none');
 for(const [index,[r,l]] of data.pairs.entries()){
  await click('[data-pair="'+index+'"]');await advance(.37);
  assert.equal(await ev("$('social-handR').value+' '+$('social-handL').value"),r+' '+l);
  await check();await crop('pair'+index,343,80,480,620);
 }
 for(const value of Object.keys(data.hands)){
  for(const s of ['R','L'])assert.equal(await choose('hand'+s,value),value);
  await advance(.36);await check();
 }
 for(const s of ['R','L'])await choose('hand'+s,'auto');
 for(const k of Object.keys(data.gestures)){
  for(const s of ['R','L'])assert.equal(await choose('gesture'+s,k),k);
  await advance(.08);await check();
 }
 for(const k of Object.keys(data.mouths)){
  assert.equal(await choose('mouth',k),k);await advance(.09);await check();
 }
 for(const k of Object.keys(data.breaths)){
  assert.equal(await choose('breath',k),k);await advance(.12);await check();
 }
 }
 log('Wardrobe and motion switch');
 await click('#social811 .top811 button:last-of-type');await advance(.34);
 assert.ok(await ev('!views[0].face811&&!views[0].socialPose'));
 await ev("selectMotion([...asset.actualClips].find(([,c])=>c.name==='chr_adv_sword_2h_walk')[0]);window.testActor=views[0];true");
 await advance(.35);await click('[data-face="shy_blush"]');await advance(.35);
 assert.ok(await ev("testActor===views[0]&&views[0].clip.name==='chr_adv_sword_2h_walk'&&views[0].face811&&!views[0].socialPose"));
 await shot('armed');
 await click('[data-social="greet_wave"]');await advance(.56);await check();
 assert.equal(await ev("views[0].clip.name"),'chr_idle');
 for(const k of ['off','original']){
  await ev("(()=>{const field=$('wardrobeSlot');field.value='pack';field.onchange();const style=$('wardrobeStyle');style.value='"+k+"';style.dispatchEvent(new Event('change',{bubbles:true}))})()");
  await advance(.24);assert.equal(await ev("asset.outfit.get('pack')"),k);await check();
 }
 await size(410,860);await delay(600);await shot('mobile');
 await size(1160,820);await delay(350);await check();
 log('PASS');
}
async function timing(ev){
 log('Start 1x live audit');
 const rows=await ev(`new Promise((ok,fail)=>{
 const p=window.playback96;
 const samples=[];let start=-1;
 const timer=setTimeout(()=>{finish();fail(Error('No recovered 630-step window'))},78000);
 let value=p.presented806;
 const finish=()=>{clearTimeout(timer);delete p.presented806;p.presented806=value};
 Object.defineProperty(p,'presented806',{configurable:true,get(){return value},set(q){
  value=q;
  samples.push({now:performance.now(),draw:q.stamp,t:q.time,steps:q.steps,body:q.body,lanes:q.done810,debt:q.debt,paints:p.stats.paints,initial:p.stats.initial,triangles:renderer.info.render.triangles});
  if(start<0&&samples.length>96){
   if(performance.now()-samples[96].now>45000){finish();fail(Error('Unrecovered warm-up'));return}
   if(q.debt<1/30)start=samples.length-1;
  }
  if(start>=0&&samples.length===start+631){finish();ok(samples)}
 }})
 })`);
 write('timing',rows);
 const r=rows.slice(-631),a=r[0],b=r.at(-1),dt=(b.now-a.now)/1000,fps=630/dt;
 const gaps=r.slice(1).map((x,i)=>x.draw-r[i].draw).sort((x,y)=>x-y);
 const ordered=r.every((x,i)=>x.steps===a.steps+i&&x.body===a.body+i&&x.paints===a.paints+i&&x.initial===a.initial&&x.triangles>0&&Math.abs(x.t-a.t-i/30)<1e-5&&x.lanes.length===3&&x.lanes.every((n,k)=>n===a.lanes[k]+i));
 const summary={dt,fps,ordered,pass:ordered&&dt>=20&&fps>=30&&fps<30.09&&Math.max(a.debt,b.debt)<1/30&&b.debt-a.debt<=.001,
  warmSteps:rows.length-631,median:gaps[314],p95:gaps[598],worst:gaps.at(-1),late:gaps.filter(n=>n>2000/30).length,peak:Math.max(...r.map(x=>x.debt)),entry:a.debt,end:b.debt,cold:Math.max(...rows.slice(0,-631).map(x=>x.debt))};
 const counters=await ev("Object.values(live415).map(w=>({errors:w.errors,sent:w.sent,done:w.done}))");
 summary.counters=counters;
 summary.pass&&=counters.length===3&&counters.every(x=>x.errors===0);
 write('summary',summary);log(JSON.stringify(summary));
}
async function sheets(){
 const {pathToFileURL}=require('node:url');
 for(const [base,heading,items,cols] of [
  ['faces','臉部表情',Object.entries(data.states).map(([id,row])=>[id,row.face]),5],
  ['poses','情境快捷組',Object.entries(data.states).map(([id,row])=>['p-'+id,row.label]),5],
  ['actions','疊加動作',Object.entries(data.actions).map(([id,row])=>['a-'+id,row.label]),4]
 ]){
  const portrait=base==='faces',width=portrait?300:238;
  const rows=items.map(([id,label],i)=>'<figure><img src="'+id+'.png" alt="'+label+'"><figcaption><b>'+String(i+1).padStart(2,'0')+'</b>'+label+'</figcaption></figure>').join('');
  const html='<!DOCTYPE html><html lang="zh-Hant"><meta charset=utf-8><title>雨森澄羽 · '+heading+'</title><style>*{box-sizing:border-box}body{background:#0d202a;color:white;margin:0;padding:25px;font:18px system-ui}header{display:flex;align-items:center;justify-content:space-between;margin-bottom:18px}h1{font-size:25px;margin:0}header span,b{color:#90d5c6}section{display:grid;grid-template-columns:repeat('+cols+',1fr);gap:12px}figure{margin:0;background:#1d3642;border-radius:10px;overflow:hidden}img{display:block;width:100%}figcaption{padding:8px 14px}b{font:15px monospace;margin-right:13px}footer{color:#95b1bb;margin-top:15px;font:14px system-ui}</style><header><h1>雨森澄羽　/　'+heading+'</h1><span>811　·　Live2D v16.8</span></header><section>'+rows+'</section><footer>810F 骨架　／　試裝室即時畫面　／　'+pins.inputs['studio.js'].slice(0,8)+'</footer></html>';
  const file=path.join(folder,base+'.html');fs.writeFileSync(file,html);
  const pageURL=pathToFileURL(file).href;
  await run(null,async({send,ev,shot,size})=>{
   await size(50+width*cols+12*(cols-1),1600);
   await ev("Promise.all([...document.images].map(i=>i.decode())).then(()=>true)");
   const h=await ev("Math.ceil(document.body.getBoundingClientRect().height)");
   await size(50+width*cols+12*(cols-1),h);await delay(100);await shot(base);
  },pageURL);
 }
}
(receipt?sheets():verify().then(()=>run(19641,review))).catch(e=>{log('FAIL',e.stack);process.exitCode=1});
