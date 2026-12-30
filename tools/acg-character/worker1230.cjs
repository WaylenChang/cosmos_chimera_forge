// Run the existing full-skin screen in a private tab of the shared review session.
'use strict';
const fs = require('node:fs'), path = require('node:path'), assert = require('node:assert/strict');
const {createHash} = require('node:crypto'), {execFileSync} = require('node:child_process');
const [stage, run, ...subset] = process.argv.slice(2);
const counts = {roen:310836, yeh_chengxi:302442};
const plan = JSON.parse(execFileSync('python', ['-B','-c',
  'import free_motion1229 as m,json;print(json.dumps(m.CLIPS))'], {cwd:__dirname}));
assert(/^[a-z0-9_-]+$/i.test(run || '') && ['seat81cDuo1230pack','seat81cDuo1229pack'].includes(stage));
assert(subset.every(name => plan.includes(name)) && new Set(subset).size === subset.length);
const clips = subset.length ? subset : plan;
const base = path.resolve(__dirname,'../../Art/_incoming/astraArt18/fitting');
const room = path.join(base,stage), out = path.join(base,'review1230',run);
const read = file => fs.readFileSync(file,'utf8');
const port = JSON.parse(read(path.join(room,'stage.json'))).port;
const cdp = Number(process.env.ROOM_CDP_PORT);
assert(Number.isInteger(cdp) && cdp>0 && cdp<65536 && [19856,19853].includes(port));
const api = 'http://127.0.0.1:'+cdp+'/json/', url = 'http://127.0.0.1:'+port+'/';
const hash = bytes => createHash('sha256').update(bytes).digest('hex');
const save = (name, obj) => fs.writeFileSync(path.join(out,name+'.json'),JSON.stringify(obj));
fs.mkdirSync(path.dirname(out),{recursive:true});
const mode=process.env.MODE||'contact';
const seconds=Number(process.env.SECONDS_1230||20);
const roles=process.env.ROLE?[process.env.ROLE]:Object.keys(counts);
const styles=mode==='live'?['original']:process.env.STYLE?[process.env.STYLE]:['original','alternate'];
assert(roles.every(r=>Object.hasOwn(counts,r))&&styles.every(s=>['original','alternate'].includes(s)));
assert(['contact','live'].includes(mode)&&seconds>=1&&seconds<=60);
fs.mkdirSync(out);
function progress(...msg) {
 const line=[new Date().toISOString(), ...msg].join(' ');
 console.log(line);
 fs.appendFileSync(path.join(out,'progress.log'),line+'\n');
}
const files=mode==='live'?['time1230.js']:['sweep1230.js','webbing1230.js','contact1230.js'];
async function review(role) {
 const tab=await (await fetch(api+'new?about:blank',{method:'PUT'})).json();
 fs.appendFileSync(path.join(out,'tabs.jsonl'),JSON.stringify({role,tab:tab.id})+'\n');
 const socket=new WebSocket(tab.webSocketDebuggerUrl);
 try {
  const tasks=new Map();let serial=0,failure;
  await new Promise((resolve,reject)=>{socket.onopen=resolve;socket.onerror=reject});
  socket.onmessage=e=>{
   const event=JSON.parse(e.data);
   if(event.id){tasks.get(event.id)?.(event);tasks.delete(event.id)}
   if(event.method==='Runtime.consoleAPICalled'&&event.params.args[0]?.value==='scan1230')
    progress(role,...event.params.args.slice(1).map(p=>p.value));
   if(event.method==='Runtime.exceptionThrown') failure=event.params.exceptionDetails;
   if(event.method==='Network.responseReceived' && event.params.response.status>=400 &&
      !event.params.response.url.endsWith('favicon.ico')) failure=event.params.response.url;
  };
  async function send(method,params={}){
   const event=await new Promise((resolve,reject)=>{
    const timer=setTimeout(()=>reject(Error('Timeout: '+method)),900000);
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

  assert.equal(mount.isolate,false);
  const meta=await ev("(()=>{const gl=renderer.getContext(),info=gl.getExtension('WEBGL_debug_renderer_info');return {renderer:info&&gl.getParameter(info.UNMASKED_RENDERER_WEBGL),canvas:[gl.drawingBufferWidth,gl.drawingBufferHeight],catalog:[...asset.actualClips].map(([id,c])=>[id,c.name,c.duration])}})()");
  assert.equal(new Set(meta.catalog.map(c=>c[1])).size,158);
  save(role+'-mount',{mount,meta});
  await ev("$('wardrobeTools').querySelectorAll('button')[1].click()");
  for(const f of files)await ev(read(path.join(__dirname,f)));
  if(mode==='contact'){
   // Borrow the approved room cameras only in the untimed diagnostic pass.
   const audit=read(path.join(base,'seat81c3pack','audit.js'));
   const shot=audit.slice(audit.indexOf(' function shot(kind)'),audit.indexOf(" $('paintPreview').value"));
   assert(shot.includes('renderer.render(v.scene,cam)'));
   await ev("window.capture1230=(v,kind)=>{const role=asset.model.userData.rainProfile,body=v.knees.mesh,V=THREE.Vector3,M=THREE.Matrix4;"+shot+"return shot(kind)}");
  }
  progress(role,'mounted',meta.renderer);
  for(const style of styles){
   for(const name of clips){
    const start=Date.now();
    const args=[name,style,counts[role]].map(x=>JSON.stringify(x)).join(',');
    const row=mode==='live'?await ev('time1230("'+name+'",'+seconds+','+(seconds<10?0.5:2)+')'):
                            await ev('scan1230('+args+')');
    assert.equal(row.name,name);
    const c=meta.catalog.find(x=>x[1]===name);
    assert.equal(row.id,c[0]);
    if(mode==='contact'){
     assert.equal(row.style,style);assert.equal(row.n,Math.round(c[2]*30));
     assert.equal(row.rows.length,row.n+1+row.after);assert(row.after>=1);
     row.rows.forEach((frame,i)=>{
      assert.equal(i,frame.i);assert(frame.extra>0&&frame.wear>0&&frame.gloves>0&&frame.exposed>0);
      assert(frame.wrists.flat().every(Number.isFinite));
     });
    }else{
     assert(row.frames.length>=3&&row.elapsed>=seconds&&Number.isFinite(row.fps)&&row.frames.every(f=>f.calls>0&&f.triangles>0));
    }
    const key=[role,style,name].join('-');
    if(row.views){
     for(const [id,uri] of Object.entries(row.views)){
      assert(/^\d+-(front|full|rear|profile|hip)$/.test(id)&&uri.startsWith('data:image/jpeg;base64,'));
      fs.writeFileSync(path.join(out,key+'-'+id+'.jpg'), Buffer.from(uri.split(',')[1],'base64'));
     }
     row.views=Object.keys(row.views);
    }
    save(key,row);
    const count=group=>row.rows.filter(r=>Object.values(r[group]).some(v=>v.at||v.sweep)).length;
    progress(key,mode==='live'?row.fps.toFixed(2)+' FPS '+row.p95.toFixed(1)+' ms p95':
       row.rows.length+' poses | body '+count('body')+' | web '+count('web')+' | hand '+count('worn')+' | visible skin '+count('surface'),
       ((Date.now()-start)/1000).toFixed(2)+'s');
    fs.appendFileSync(path.join(out,'completed.jsonl'),JSON.stringify({key,mode,role,name,style})+'\n');
   }
  }
  await ev("$('wardrobeTools').querySelectorAll('button')[1].click()");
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
 const scripts=Object.fromEntries([...files,'worker1230.cjs'].map(f=>[f,hash(fs.readFileSync(path.join(__dirname,f)))]));
 save('plan',{stage,served,clips,mode,roles,styles,seconds,scripts});
 if(process.env.PLAYER_1230)assert.equal(served['studio.js'],process.env.PLAYER_1230);
 for(const role of roles) await review(role);
 progress('COMPLETE');
})().catch(e=>{progress('FAILED',e.stack);process.exitCode=1});
