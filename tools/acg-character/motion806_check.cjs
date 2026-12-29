// Reconnect to the dedicated fitting browser. Never create a Chrome profile.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'../../Art/_incoming');
const out=path.join(root,'motion797/room806',process.argv[2]+'-'+Date.now());
const mode=process.argv[2];
assert(['menu','live','steps','custom','audit','control','baseline'].includes(mode));
fs.mkdirSync(out,{recursive:true});
const save=(name,value)=>fs.writeFileSync(path.join(out,name+'.json'),JSON.stringify(value));
const delay=ms=>new Promise(resolve=>setTimeout(resolve,ms));
const api='http://127.0.0.1:19383/json/';
const base='http://127.0.0.1:'+(mode==='baseline'?19617:19618)+'/';
async function main(){
 console.log(mode,out);
 const tab=await (await fetch(api+'new?about:blank',{method:'PUT'})).json();
 const socket=new WebSocket(tab.webSocketDebuggerUrl);
 const errors=[],pending=new Map();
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
    const timer=setTimeout(()=>reject(Error('Timed out '+method)),155000);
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
  const size=(width,height)=>send('Emulation.setDeviceMetricsOverride',{width,height,deviceScaleFactor:1,mobile:false});
  const shot=async name=>fs.writeFileSync(path.join(out,name+'.jpg'),Buffer.from((await send('Page.captureScreenshot',{format:'jpeg',quality:91})).data,'base64'));
  await send('Page.enable');await send('Runtime.enable');await send('Network.enable');
  await send('Emulation.setFocusEmulationEnabled',{enabled:true});
  await send('Network.setCacheDisabled',{cacheDisabled:true});
  await size(1160,820);
  if(mode!=='live'&&mode!=='control'&&mode!=='baseline')await send('Page.addScriptToEvaluateOnNewDocument',{source:'window.freeze=true'});
  await send('Page.navigate',{url:base});
  for(let i=0;;i++){
   await delay(180);
   if(await ev("typeof asset!=='undefined'&&asset?.actualClips.size===694&&asset.actualClips.has('clip:study:chr_sleeve_cycle')&&views[0]?.bones.size===276&&views[0].clip?.name==='chr_adv_sword_2h_walk'&&!!views[0].bendBands&&!!document.querySelector('#comboPicker [data-combo-clip]')"))break;
   if(i>180)throw Error('Mount timed out');
  }
  const mount=await ev("({key:currentKey,role:asset.model.userData.rainProfile,layer:state.layer,outfit:Object.fromEntries(asset.outfit),clip:views[0].clip.name,hook:!!playback96.nextSequenceKey,ready:document.querySelectorAll('#comboPicker [data-combo-clip]').length})");
  save('mount',mount);console.log(mount);
  assert.equal(mount.role,'amemori_sumiha');assert.equal(mount.layer,'dressed');
  assert(mount.key.endsWith(':chr_protagonist_amemori_sumiha:astra_fit'));
  for(const slot of ['pack','middle','bottoms','hat','footwear','hands','ear'])assert.equal(mount.outfit[slot],'original');
  if(mode!=='baseline')assert(mount.hook);
  if(mode==='audit'){
   const rows=await ev('('+audit.toString()+')('+JSON.stringify(process.argv[3]||'跨武器切換')+')');
   save('audit',rows);
   console.log('Audited',rows.length,'ticks');
  }else if(mode==='custom'){
   const results=await ev('('+custom.toString()+')()');save('custom',results);console.log(results);
  }else if(mode==='menu'){
   const preset=process.argv[3]||'跨武器切換';
   await ev("$('roomTab2').click();document.querySelector("+JSON.stringify('[data-preset="'+preset+'"]')+").click()");
   await ev(`playback96.stop();cancelAnimationFrame(frame);$('comboPlay').click();
    window.previewTick=10000;
    window.inspectJoin=n=>{
     for(let i=0;i<n;i++){playback96.pump(window.previewTick);window.previewTick+=1000/30;playback96.render();updatePlayback()}
     const v=views[0];
     return {clock,clip:v.clip.name,prop:v.studioProp?.name,kind:v.exchange805?.kind,carry:v.exchange805?.carry,gear:v.rack806?.slots.size};
    }`);
   const captures=preset==='徒手與劍盾'?[['walk',55],['touch',27],['lift',6],['extend',7],['block',27],['lower',35],['release',11],['reaction',14]]:
    preset==='弓與長槍'?[['guard',130],['stow',14],['reach',11],['draw',22],['equip',10],['walk',18]]:
    [['carry',34],['start',10],['mid',8],['reach',7],['bare',12],['pull',13],['raise',7],['ready',12],['guard',8],['unarmed',92],['dual',56],['paired',10]];
   for(const [name,n] of captures){
    console.log(name,await ev('window.inspectJoin('+n+')'));await shot(name);
   }
  }else if(mode==='steps'){
   const results=await ev('('+steps.toString()+')()');save('steps',results);console.log(results.map(r=>[r.preset,r.phases.map(p=>p.mm),r.peaks]));
  }else{
   const result=await ev('('+live.toString()+')('+JSON.stringify(mode)+','+JSON.stringify(process.argv[3]||'跨武器切換')+')');
   save('timing',result);console.log(result.summary);
  }
  if(errors.length)throw Error(errors.join('\n'));
 }finally{
  save('errors',errors);socket.close();await fetch(api+'close/'+tab.id);
 }
}
main().catch(e=>{console.error(e);process.exitCode=1});

async function live(mode,preset){
 const wait=()=>new Promise(resolve=>requestAnimationFrame(()=>resolve(performance.now())));
 const timeout=performance.now()+73500;
 const engine=playback96,initial=engine.stats.steps;
 if(mode!=='control'){
  $('roomTab2').click();
  document.querySelector('[data-preset="'+preset+'"]').click();
  if($('comboPlay').disabled||$('playRate').value!=='1')throw Error('Invalid preset');
  $('comboPlay').click();
 }
 const v=views[0];
 // Read the worker counters at submission of this exact rendered pose.
 // A subsequent physics step may already be in flight by the next RAF.
 const paint={},render=renderer.render;
 renderer.render=function(scene,camera){
  const result=render.call(this,scene,camera);
  if(scene===v.scene){
   for(const [name,stats] of Object.entries(window.live415)){
    const lane=paint[name]??={phases:[]};
    for(const k of ['sent','done','work','wait','errors'])lane[k]=stats[k];
    for(let i=0;i<stats.phases.length;i++)lane.phases[i]=stats.phases[i];
   }
  }
  return result;
 };
 const snap=()=>JSON.parse(JSON.stringify(paint));
 let warm=null,start=null,marks=[];
 let first=performance.now(),previous=0;
 const cold=[];
 for(;;){
  const now=await wait();
  if(now>timeout||document.hidden||window.preview100||Number($('playRate').value)!==1)throw Error('Live check interrupted');
  if(engine.stats.paints===previous)continue;
  previous=engine.stats.paints;
  const frame={now,t:clock,debt:engine.debt,...engine.stats,body:window.body103.stats.body,clip:views[0].clip.name,phase:views[0].exchange805?.kind||'play',step:$('comboList').querySelector('[aria-current]')?.firstChild.dataset.step};
  if(engine.presented806){
   const mark=engine.presented806;
   Object.assign(frame,{t:mark.time,body:mark.body,steps:mark.steps,phase:mark.phase,clip:mark.clip,debt:mark.debt,draw:mark.stamp});
  }
  if(mode==='baseline'){
   cold.push(frame);if(now-first>=12000)break;continue;
  }
  if(v!==views[0]||window.freeze)throw Error('Remount or pause '+frame.clip);
  if(!warm&&frame.steps-initial>=96)warm={initialDebt:frame.debt,now};
  if(!warm||(!start&&frame.debt>=1/30&&now-warm.now<45000))continue;
  if(!start)start=snap();
  marks.push(frame);
  if(now-marks[0].now>=20000)break;
 }
 const end=snap();renderer.render=render;
 if(mode==='baseline')marks=cold;
 const a=marks[0],b=marks.at(-1),n=marks.length-1,sec=(b.now-a.now)/1000;
 const gaps=marks.slice(1).map((x,i)=>x.now-marks[i].now).sort((x,y)=>x-y);
 const transitions=marks.slice(1).filter((x,i)=>x.phase!==marks[i].phase||x.clip!==marks[i].clip||x.t<marks[i].t);
 const peak=marks.reduce((a,b)=>a.debt>b.debt?a:b);
 const summary={preset:mode==='control'?'chr_adv_sword_2h_walk':preset,sec,n,fps:n/sec,hz:(b.steps-a.steps)/sec,body:b.body-a.body,
   median:gaps[Math.floor(n/2)],p95:gaps[Math.ceil(n*.95)-1],worst:gaps.at(-1),late:gaps.filter(g=>g>2000/30).length,
   debt:[a.debt,b.debt,peak.debt],cold:warm?.initialDebt,joins:transitions.length,remounts:b.initial-a.initial,
   workers:start?Object.fromEntries(Object.entries(end).map(([k,r])=>[k,r.done-start[k].done])):{},
   ordered:marks.slice(1).every((x,i)=>x.steps===marks[i].steps+1&&x.paints===marks[i].paints+1&&Math.abs((x.t-marks[i].t)*30-1)<1e-6)};
 summary.pass=summary.ordered&&sec>=20&&n/sec>=30&&n/sec<30.09&&summary.body===n&&
    Math.max(a.debt,b.debt)<1/30&&b.debt-a.debt<=.001&&!summary.remounts&&Object.keys(summary.workers).length===3&&
    Object.entries(end).every(([k,r])=>r.sent===r.done&&!r.errors&&summary.workers[k]===n);
 return {summary,marks,start,end,warm};
}

function steps(){
 const e=playback96;
 e.stop();cancelAnimationFrame(frame);
 let now=5000;
 const vNow=()=>views[0];
 function pump(){
  now+=1000/30;e.pump(now);e.render();updatePlayback();
 }
 function assert(ok,why){if(!ok)throw Error(why+' at '+clock+' '+vNow().clip.name+' '+vNow().exchange805?.kind)}
 $('roomTab2').click();
 if($('loop').getAttribute('aria-pressed')==='true')$('loop').click();
 const runs=[];
 const select=preset=>{
  document.querySelector('[data-preset="'+preset+'"]').click();
  $('comboPlay').click();
  assert(!window.freeze,'Failed to start '+preset);pump();
 };
 for(const [preset,expected] of Object.entries({
  '跨武器切換':'play sheathe draw play sheathe play draw play',
  '徒手與劍盾':'play draw play sheathe play',
  '弓與長槍':'play play sheathe draw play',
  '大劍防守':'play play play play',
  '劍盾反擊':'play play play play play'
 })){
  select(preset);
  const v=vNow(),fabric=v.fabric26,start=e.stats.initial;
  const phases=[],peaks={};
  let last=null,hands;
  for(let tick=0;tick<600;tick++){
   const current=document.querySelector('#comboList [aria-current]');
   if(!current)break;
   const name=current.firstChild.dataset.step;
   const transfer=v.exchange805,phase=transfer?.kind||'play';
   const id=phase+'/'+name;
   const points=['Right','Left'].map(side=>v.bones.get(side+'Hand').getWorldPosition(new THREE.Vector3()));
   const dist=hands?Math.max(...points.map((p,i)=>p.distanceTo(hands[i]))):0;
   assert(Number.isFinite(dist),'Invalid hands');
   assert(vNow()===v&&fabric===v.fabric26&&start===e.stats.initial,'Remount');
   assert(v.clip.name===armed803.resolve(name),'Wrong step '+name);
   if(id!==last){
    phases.push({phase,name:v.clip.name,tick,mm:+(1000*dist).toFixed(2),prop:v.studioProp?.name});
    last=id;
   }
   if(transfer){
    assert(!v.kit623,'Dagger appeared');
    assert(v.rack806.active?.primary===v.studioProp&&v.studioProp.parent,'No gear');
    assert($('comboStatus').textContent.includes(transfer.label),'Wrong status');
    const rack=v.rack806;
    for(const slots of rack.slots.values()){
     const kit=slots.current;
     for(const part of kit.items){
      if(!part.slot)continue;
      const o=part.o;
      assert(o.visible&&o.parent,'Detached '+o.name);
      if(kit!==rack.active)assert(o.parent===part.slot.bone,'Wrong anchor');
      o.traverse(m=>{if(m.material)assert(m.material.opacity===1,'Hidden weapon')});
     }
    }
    peaks[id]=Math.max(peaks[id]||0,Math.round(dist*1000));
   }
   if(name.includes('unarmed'))assert(!v.studioProp,'Leaked gear');
   hands=points;pump();
  }
  assert(phases.map(r=>r.phase).join(' ')===expected,JSON.stringify(phases));
  assert(window.freeze&&!v.exchange805&&!v.sequenceMix,'End hold '+JSON.stringify(phases));
  assert(v.mixer.existingAction(v.clip).getEffectiveWeight()===1,'Residual blend');
  runs.push({preset,phases,peaks});
 }
 $('loop').click();select('跨武器切換');
 const v=vNow();
 for(let i=0;i<500&&!(v.exchange805?.kind==='draw'&&v.exchange805.tool.id==='sword_2h');i++)pump();
 assert(v.exchange805?.tool.id==='sword_2h'&&v.exchange805.kind==='draw','Wrap');
 for(let i=0;i<14;i++)pump();
 const x=v.exchange805,at=clock;
 $('pause').click();pump();pump();
 assert(clock===at&&v.exchange805===x,'Pause');
 $('seekTime').value=500;$('seekTime').dispatchEvent(new Event('input'));pump();
 assert(window.freeze&&Math.abs(clock-v.sequenceStart-x.duration/2)<1e-5,'Scrub');
 $('pause').click();pump();pump();
 assert(!window.freeze&&v.exchange805===x&&clock-v.sequenceStart>x.duration/2,'Resume');
 $('comboStop').click();pump();
 assert(window.freeze&&!v.exchange805&&!v.pose806,'Stop cleanup');
 $('comboPlay').click();pump();
 for(let i=0;i<45;i++)pump();
 assert(vNow().exchange805?.kind==='sheathe','Stow on replay');
 $('again').click();pump();
 assert(!vNow().exchange805&&clock===0&&vNow().clip.name==='chr_adv_sword_2h_walk','Restart');
 for(let i=0;i<46;i++)pump();
 document.querySelector('[data-clip="chr_def_unarmed_guard"]').click();pump();
 assert(!document.querySelector('#comboList [aria-current]')&&!vNow().studioProp&&!vNow().exchange805,'Interrupt');
 return runs;
}

function custom(){
 const e=playback96;
 e.stop();cancelAnimationFrame(frame);
 let now=1000;
 function pump(){now+=1000/30;e.pump(now);e.render();updatePlayback()}
 function ensure(ok,what){if(!ok)throw Error(what+' '+views[0].clip.name+' @ '+clock)}
 const kinds=new Set();
 for(const [name,row] of Object.entries(armed803.menu)){
  const from={clip:{name}},toBare=e.route805(from,'chr_idle');
  const fromBare=e.route805({clip:{name:'chr_idle'}},name);
  const empty=row.stem==='unarmed';
  ensure(toBare===(empty?null:'sheathe')&&fromBare===(empty?null:'draw'),'Invalid route '+name);
  const walk='chr_adv_'+row.stem+'_walk';
  ensure(e.route805(from,walk)===null,'Unexpected swap '+name);
  kinds.add(row.stem);
 }
 ensure(kinds.size===40,'Missing configuration');
 $('roomTab2').click();
 if($('loop').getAttribute('aria-pressed')==='true')$('loop').click();
 $('comboClear').click();
 const list=['chr_def_unarmed_guard','chr_def_sickle_chain_throw_guard','chr_hit_sword_shield_guard_front',
             'chr_adv_bow_arc_walk','chr_hit_ranged_line_r_front','chr_def_ranged_line_l_block'];
 for(const name of list)document.querySelector('[data-combo-clip="'+name+'"]').click();
 $('comboPlay').click();pump();
 const actor=views[0],seen=[],schedule=[];
 let last='';
 for(let n=0;n<640&&!window.freeze;n++){
  const name=actor.clip.name,phase=actor.exchange805?.kind||'play';
  ensure(actor===views[0],'Remounted');
  if(name!==seen.at(-1)){
   ensure(name===list[seen.length],'Mixed order');
   seen.push(name);
   const equipped=actor.rack806.active?.temp;
   const camera=armed803.menu[name].camera;
   ensure(!!equipped===!!camera&&!!equipped?.bow446===(camera===446),'Stale attachments');
   if(camera===627)ensure(equipped.kit627.sickle&&equipped.kit627.spool,'Missing chain hand');
  }
  if(actor.exchange805){
   const x=actor.exchange805,items=actor.rack806.active.items;
   if(x.tool.id==='sickle_chain_throw')ensure(items.length>=4,'Incomplete chain');
   if(x.tool.id==='sword_shield_guard'||x.tool.id==='dual_ranged_line')ensure(items.filter(p=>p.slot).length===2,'Off hand missing');
  }
  if(last!==name+phase){schedule.push(phase);last=name+phase}
  pump();
 }
 ensure(window.freeze&&seen.length===list.length&&$('comboList').children.length===list.length,'Queue modified');
 ensure(schedule.join(' ')==='play draw play sheathe draw play sheathe draw play sheathe draw play play','Unexpected schedule '+schedule.join(' '));
 return {configurations:kinds.size,seen,schedule};
}

function audit(preset){
 const e=playback96;e.stop();cancelAnimationFrame(frame);
 $('roomTab2').click();
 document.querySelector('[data-preset="'+preset+'"]').click();
 $('comboPlay').click();
 const v=views[0],V=()=>new THREE.Vector3(),M=()=>new THREE.Matrix4();
 const groups={skin:/^Fitting_surface$/,cloth:/^(Draped_silk|Kosode|Shoulder\d*$|Obi|Front_banner|Inner$)/,pack:/^(Lock|Map_patch|Outer_pocket|Rucksack|Flap_straps|Tassel_tie|Fringe|Indigo_patch|Fold_over|Piping|Shoulder_strap|Cinch|Ferrule)/};
 const meshes=v.meshes.map(({mesh:m})=>[m,Object.keys(groups).find(g=>groups[g].test(m.name))]).filter(([m,g])=>m.visible&&g);
 const rows=[],cache=new Map();
 // Query skinned surface samples against nearby weapon triangles in object space.
 const cell=x=>Math.floor(25*x),key=(x,y,z)=>x*65536+y*256+z;
 function make(m){
  const grid=new Map(),geo=m.geometry,a=geo.attributes.position,indices=geo.index;
  const vert=i=>V().fromBufferAttribute(a,indices?indices.getX(i):i);
  const n=indices?.count||a.count;
  for(let i=0;i<n;i+=3){
   const tri=new THREE.Triangle(vert(i),vert(i+1),vert(i+2));
   const bb=new THREE.Box3().setFromPoints([tri.a,tri.b,tri.c]).expandByScalar(.012);
   for(let x=cell(bb.min.x);x<=cell(bb.max.x);x++)for(let y=cell(bb.min.y);y<=cell(bb.max.y);y++)for(let z=cell(bb.min.z);z<=cell(bb.max.z);z++){
    const id=key(x,y,z);
    if(!grid.has(id))grid.set(id,[]);
    grid.get(id).push(tri);
   }
  }
  geo.computeBoundingBox();const box=geo.boundingBox.clone().expandByScalar(.012);
  const data={box,grid};cache.set(m,data);return data;
 }
 function check(parts){
  const obs=[],a=V(),p=V(),near=V(),contacts={};
  for(const part of parts)part.o.traverseVisible(m=>{
   if(!m.isMesh||m.parent.name==='Shaft446')return;
   const {box,grid}=cache.get(m)||make(m);
   obs.push({id:part.o.name,box,grid,inv:m.matrixWorld.clone().invert()});
  });
  const hands=['Right','Left'].map(k=>v.bones.get(k+'Hand').getWorldPosition(V()));
  for(const [m,g] of meshes){
   const attr=m.geometry.attributes.position;
   const step=Math.max(1,Math.floor(attr.count/(g==='skin'?10500:g==='cloth'?1800:500)));
   for(let i=0;i<attr.count;i+=step){
    a.fromBufferAttribute(attr,i);
    if(m.isSkinnedMesh)(m.applyBoneTransform||m.boneTransform).call(m,i,a);
    a.applyMatrix4(m.matrixWorld);
    if(g==='skin'&&hands.some(w=>a.distanceToSquared(w)<.115*.115))continue;
    for(const {id,box,grid,inv} of obs){
     p.copy(a).applyMatrix4(inv);
     if(!box.containsPoint(p))continue;
     const nearTris=grid.get(key(cell(p.x),cell(p.y),cell(p.z)));
     if(!nearTris)continue;
     let dist=1;
     for(const tri of nearTris)dist=Math.min(dist,tri.closestPointToPoint(p,near).distanceToSquared(p));
     if(dist>.012**2)continue;
     const name=id+'/'+g;
     const hit=contacts[name]??={mm:12,close:0,mesh:m.name};
     if(dist<.003**2)hit.close++;
     if(Math.sqrt(dist)*1000<hit.mm){hit.mm=+(Math.sqrt(dist)*1000).toFixed(2);hit.mesh=m.name}
    }
   }
  }
  return contacts;
 }
 let now=1000,last='',leftFirst=false;
 const history=new Map();
 for(let i=0;i<405;i++){
  e.pump(now);now+=1000/30;e.render();updatePlayback();
  const rack=v.rack806,x=v.exchange805;
  if(!rack)throw Error('No loadout');
  const id=v.clip.name+'/'+(x?.kind||'play');
  if(!i)last=id.split('/')[0];
  if(v.clip.name!==last)leftFirst=true;
  if(leftFirst&&v.clip.name===last&&!x)break;
  const parts=[],items={};let maxHand=0;
  for(const slots of rack.slots.values()){
   const kit=slots.current;
   for(const part of kit.items){
    if(!part.slot)continue;
    const o=part.o;parts.push(part);
    o.updateWorldMatrix(true,true);
    const w=o.getWorldPosition(V()),q=o.getWorldQuaternion(new THREE.Quaternion()),old=history.get(o.name);
    const r={step:old?Math.round(w.distanceTo(old.w)*1000):0,turn:old?+(q.angleTo(old.q)*180/Math.PI).toFixed(1):0};
    if(!o.visible||!o.parent)throw Error('Missing '+o.name);
    if(kit===rack.active&&x){
     r.error=Math.round(part.error*1000);r.reach=Math.round(part.reach*1000);
    }else if(kit!==rack.active&&o.parent!==part.slot.bone)throw Error('Lost anchor');
    history.set(o.name,{w,q});items[o.name]=r;
   }
  }
  for(const side of ['Right','Left']){
   const w=v.bones.get(side+'Hand').getWorldPosition(V()),old=history.get(side);
   if(old)maxHand=Math.max(maxHand,Math.round(w.distanceTo(old)*1000));
   history.set(side,w);
  }
  const row={i,id,u:x?+x.carry.toFixed(3):null,items,maxHand};
  if(i%(x?2:8)===0)row.contacts=check(parts);
  rows.push(row);
 }
 return rows;
}
