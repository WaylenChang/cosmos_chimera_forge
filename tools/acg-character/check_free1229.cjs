// Run the existing full-skin screen in a private tab of the shared review session.
'use strict';
const fs = require('node:fs'), path = require('node:path'), assert = require('node:assert/strict');
const {createHash} = require('node:crypto'), {execFileSync} = require('node:child_process');
const [stage, run, ...subset] = process.argv.slice(2);
const counts = {roen:310836, yeh_chengxi:302442};
const plan = JSON.parse(execFileSync('python', ['-B','-c',
  'import free_motion1229 as m,json;print(json.dumps(m.CLIPS))'], {cwd:__dirname}));
assert(/^[a-z0-9_-]+$/i.test(run || '') && ['seat81c3pack','seat81cDuo1229pack'].includes(stage));
assert(subset.every(name => plan.includes(name)) && new Set(subset).size === subset.length);
const clips = subset.length ? subset : plan;
const base = path.resolve(__dirname,'../../Art/_incoming/astraArt18/fitting');
const room = path.join(base,stage), out = path.join(base,'review1229',run);
const read = file => fs.readFileSync(file,'utf8');
const port = JSON.parse(read(path.join(room,'stage.json'))).port;
const cdp = Number(process.env.ROOM_CDP_PORT);
assert(Number.isInteger(cdp) && cdp>0 && cdp<65536 && [18837,19853].includes(port));
const api = 'http://127.0.0.1:'+cdp+'/json/', url = 'http://127.0.0.1:'+port+'/';
const hash = bytes => createHash('sha256').update(bytes).digest('hex');
const save = (name, obj) => fs.writeFileSync(path.join(out,name+'.json'),JSON.stringify(obj));
fs.mkdirSync(path.dirname(out),{recursive:true});
fs.mkdirSync(out);
function progress(...msg) {
 const line=[new Date().toISOString(), ...msg].join(' ');
 console.log(line);
 fs.appendFileSync(path.join(out,'progress.log'),line+'\n');
}
function edit(s, from, to) {
 assert.equal(s.split(from).length,2,from);
 return s.replace(from,()=>to);
}
function auditSource(role) {
 const legacy = read(path.join(__dirname,'check_body84.js'));
 const views = read(path.join(base,'seat81c3pack','audit.js'));
 const shot = views.slice(views.indexOf(' function shot(kind)'),views.indexOf(" $('paintPreview').value"));
 assert(shot.includes('renderer.render(v.scene,cam)'));
 let s = edit(legacy,'295244*3',counts[role]+'*3');
 s = edit(s,"role!=='amemori_sumiha'",'role!=='+JSON.stringify(role));
 s = edit(s,"$('studioProp').value='off';","$('studioProp').value='auto';");
 s = edit(s,'const test=checker(body,v);',shot+'\n window.shot1229=shot; const test=checker(body,v);');
 s = edit(s,'if(live)window.fitFrame(v,t);\n   else {apply40b(v,t,role);preserveKnees(v);shapeBends(v)}',
  "window.fitFrame(v,t); if(v.studioProp || v.studioPropId || v.clip.name!==c.name)throw Error('Wrong motion or prop');");
 return s;
}
async function playback1229(){
 const select=$('clipSelect'), frames=()=>new Promise(resolve=>requestAnimationFrame(resolve));
 const records=[], first=state.motion;
 const selectByName=name=>{
  const match=[...asset.actualClips].find(([,clip])=>clip.name===name);
  if(!match)throw Error('Missing clip '+name);
  select.value=match[0];
  select.dispatchEvent(new Event('change',{bubbles:true}));
 };
 const check=(ok,message)=>{if(!ok)throw Error(message)};
 const snapshot=()=>{
  const v=views[0],skin=v.knees.mesh;
  return {name:v.clip?.name,drawn:!!v.drawn,layer:state.layer,time:clock,
   bones:v.bones.size,prop:v.studioPropId||null,pack:asset.outfit.get('pack'),
   skin:skin.geometry.drawRange.count/3,lining:skin.lining1229?.visible||false};
 };
 try{
  for(const name of ['chr_idle','chr_walk','chr_run','chr_walk','chr_pet_s','chr_idle']){
   selectByName(name);
   const stamps=[];
   for(let i=0;i<12&&stamps.length<4;i++){
    await frames();
    if(views[0]?.drawn && (stamps.length===0||clock>stamps.at(-1)))stamps.push(clock);
   }
   const row=snapshot();
   check(stamps.length===4&&row.name===name&&row.bones===276&&!row.prop&&row.lining&&row.pack==='original','Playback '+JSON.stringify({row,stamps}));
   records.push({...row,stamps});
  }
  for(const layer of ['body','dressed']){
   selectLayer(layer);await frames();await frames();
   const row=snapshot();
   check(row.layer===layer && row.lining===(layer==='dressed'),'Coverage '+JSON.stringify(row));
   records.push(row);
  }
  return records;
 }finally{
  selectLayer('dressed');
  if(first!==state.motion)selectMotion(first);
 }
}
async function review(role) {
 const tab=await (await fetch(api+'new?about:blank',{method:'PUT'})).json();
 const socket=new WebSocket(tab.webSocketDebuggerUrl);
 try {
  const tasks=new Map();let serial=0,failure;
  await new Promise((resolve,reject)=>{socket.onopen=resolve;socket.onerror=reject});
  socket.onmessage=e=>{
   const event=JSON.parse(e.data);
   if(event.id){tasks.get(event.id)?.(event);tasks.delete(event.id)}
   if(event.method==='Runtime.exceptionThrown') failure=event.params.exceptionDetails;
   if(event.method==='Network.responseReceived' && event.params.response.status>=400 &&
      !event.params.response.url.endsWith('favicon.ico')) failure=event.params.response.url;
  };
  async function send(method,params={}){
   const event=await new Promise((resolve,reject)=>{
    const timer=setTimeout(()=>reject(Error('Timeout: '+method)),60000);
    tasks.set(++serial,msg=>{clearTimeout(timer);resolve(msg)});
    socket.send(JSON.stringify({id:serial,method,params}));
   });
   if(event.error||failure)throw Error(JSON.stringify(event.error||failure));
   return event.result;
  }
  async function ev(expression){
   const result=await send('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});
   if(result.exceptionDetails) throw Error(result.result?.description||JSON.stringify(result.exceptionDetails));
   return result.result.value;
  }
  await send('Network.enable');await send('Network.setCacheDisabled',{cacheDisabled:true});
  await send('Runtime.enable');
  await send('Emulation.setDeviceMetricsOverride',{width:1160,height:820,deviceScaleFactor:1,mobile:false});
  const key='chr_protagonist_'+role;
  await send('Page.navigate',{url:url+'character-skill-demo.html?character='+key+'&version=local:'+key+':astra_fit'});
  for(let i=0;i<150;i++){
   await new Promise(r=>setTimeout(r,200));
   if(await ev("typeof asset!=='undefined' && asset?.actualClips.size===158 && currentKey.endsWith(':"+key+":astra_fit') && views[0]?.bones.size===276 && $('studioProp')?.options.length===15 && !!views[0].knees"))break;
   if(i===149) throw Error('Mount timed out');
  }
  const mount=await ev("({role:asset.model.userData.rainProfile,layer:state.layer,outfit:Object.fromEntries(asset.outfit),isolate:[...document.querySelectorAll('button')].some(b=>b.textContent==='還原遮擋物'),key:currentKey,bones:views[0].bones.size})");
  assert.equal(mount.role,role);assert.equal(mount.layer,'dressed');assert.equal(mount.outfit.pack,'original');
  assert.equal(mount.isolate,stage==='seat81c3pack');
  if(mount.isolate) await ev("[...document.querySelectorAll('button')].find(b=>b.textContent==='還原遮擋物').click()");
  if(process.env.PLAY==='1'){
   const rows=await ev('('+playback1229.toString()+')()');
   assert.equal(rows.at(-2).skin,counts[role]);
   assert(rows.at(-1).skin<counts[role]);
   save(role+'-playing',rows);
   progress(role,'live controls and skin restoration verified');
   return;
  }
  await ev(auditSource(role));
  const catalog=await ev('catalog');
  assert.equal(new Set(catalog.map(c=>c[1])).size,158);
  save(role+'-mount',{...mount,catalog,triangles:counts[role]});
  progress(role,'mounted',mount.key);
  let num=0;
  for(const name of clips){
   const index=catalog.findIndex(c=>c[1]===name); assert(index>=0);
   const phases=[0,.125,.25,.375,.5,.625,.75,.875];
   if(name==='chr_interact_pickup') phases.push(.24,.4,.55,.72);
   if(name==='chr_walk') phases.push(7/32,9/32);
   if(name==='chr_run') phases.push(6/22,7/22,9/22,10/22);
   if(process.env.DENSE==='1'){
    const frames=Math.round(catalog[index][2]*30);
    phases.splice(0,phases.length,...Array.from({length:frames},(_,k)=>k/frames));
   }
   phases.sort((a,b)=>a-b);
   const result=await ev('audit('+index+','+JSON.stringify(phases)+',true)');
   assert.equal(result.id,catalog[index][0]); assert.equal(result.rows.length,phases.length);
   assert(result.wrists.flat(2).every(Number.isFinite));
   save(role+'-'+name,result);
   const hits=result.rows.filter(r=>Object.keys(r).some(k=>!k.startsWith('joint:'))).length;
   progress(role,++num+'/'+clips.length,name,phases.length,'poses',hits,'outside folds');
   if(hits||['chr_idle','chr_walk','chr_run','chr_interact_pickup','chr_talk_gesture','chr_jump','chr_pet_s'].includes(name)){
    const phase=hits?phases[result.rows.findIndex(r=>Object.keys(r).some(k=>!k.startsWith('joint:')))]:name==='chr_walk'?8/32:name==='chr_run'?7/22:name==='chr_interact_pickup'?.4:.5;
    const kinds=['full','profile',...(['chr_idle','chr_run','chr_walk'].includes(name)?['front','back','rear']:[])];
    const images=await ev('(()=>{audit('+index+',['+phase+'],true);return '+JSON.stringify(kinds)+'.map(shot1229)})()');
    for(const [i,kind] of kinds.entries()){
     const data=images[i];
     fs.writeFileSync(path.join(out,[role,name,phase.toFixed(4),kind].join('-')+'.jpg'),Buffer.from(data.split(',')[1],'base64'));
    }
   }
  }
  if(stage==='seat81cDuo1229pack'){
   const checks=await ev(`(()=>{
    const idx=catalog.findIndex(c=>c[1]==='chr_idle');
    const checks=[], buttons=$('wardrobeTools').querySelectorAll('button');
    for(const i of [0,1]){
     buttons[i].click();audit(idx,[.5],true);
     const v=views[0],visible={};
     v.clone.traverseVisible(m=>{
      if(!m.isSkinnedMesh||!m.geometry.drawRange.count)return;
      const key=m.userData.wardrobeSlot||m.userData.reviewLayer;
      visible[key]=(visible[key]||0)+1;
     });
     checks.push({outfit:Object.fromEntries(asset.outfit),visible});
    }
    return checks;
   })()`);
   assert.equal(checks[0].outfit.pack,'off');assert(!checks[0].visible.pack);
   assert.equal(checks[1].outfit.pack,'original');assert(checks[1].visible.pack>0);
   save(role+'-remount',checks);
   for(const kind of ['full','front','back']){
    const data=await ev('shot1229("'+kind+'")');
    fs.writeFileSync(path.join(out,role+'-remount-'+kind+'.jpg'),Buffer.from(data.split(',')[1],'base64'));
   }
  }
 } finally {socket.close();await fetch(api+'close/'+tab.id)}
}
(async()=>{
 progress(stage,'starting',clips.length,'clips per role');
 const served={};
 for(const file of ['studio.js','roen-astra_fit.glb','yeh_chengxi-astra_fit.glb']){
  const resp=await fetch(url+file);assert(resp.ok);
  served[file]=hash(Buffer.from(await resp.arrayBuffer()));
  assert.equal(served[file],hash(fs.readFileSync(path.join(room,file.replace('-astra_fit','')))));
 }
 save('plan',{stage,served,clips,dense:process.env.DENSE==='1',playing:process.env.PLAY==='1'});
 for(const role of Object.keys(counts)) await review(role);
 progress('COMPLETE');
})().catch(e=>{progress('FAILED',e.stack);process.exitCode=1});
