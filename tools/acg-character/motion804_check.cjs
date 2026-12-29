// Reconnect to the dedicated fitting browser. Never create a Chrome profile.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'../../Art/_incoming');
const room=path.join(root,'astraArt18/fitting/motion804');
const out=path.join(root,'motion797/room804',process.argv[2]+'-'+Date.now());
const mode=process.argv[2];
assert(['menu','live','steps','control','baseline'].includes(mode));
fs.mkdirSync(out,{recursive:true});
const save=(name,value)=>fs.writeFileSync(path.join(out,name+'.json'),JSON.stringify(value));
const delay=ms=>new Promise(resolve=>setTimeout(resolve,ms));
const api='http://127.0.0.1:19383/json/';
const base='http://127.0.0.1:'+(mode==='baseline'?19615:19616)+'/';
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
   if(await ev("typeof asset!=='undefined'&&asset?.actualClips.size===694&&asset.actualClips.has('clip:study:chr_sleeve_cycle')&&views[0]?.bones.size===276&&!!views[0].bendBands&&!!document.querySelector('#comboPicker [data-combo-clip]')"))break;
   if(i>180)throw Error('Mount timed out');
  }
  const mount=await ev("({key:currentKey,role:asset.model.userData.rainProfile,layer:state.layer,outfit:Object.fromEntries(asset.outfit),clip:views[0].clip.name,hook:!!playback96.nextSequenceKey,ready:document.querySelectorAll('#comboPicker [data-combo-clip]').length})");
  save('mount',mount);console.log(mount);
  assert.equal(mount.role,'amemori_sumiha');assert.equal(mount.layer,'dressed');
  assert(mount.key.endsWith(':chr_protagonist_amemori_sumiha:astra_fit'));
  for(const slot of ['pack','middle','bottoms','hat','footwear','hands','ear'])assert.equal(mount.outfit[slot],'original');
  if(mode!=='baseline')assert(mount.hook);
  if(mode==='menu'){
   const data=await ev('('+catalog.toString()+')()');save('menu',data);console.log(data.clipButtons39.folds,data.comboPicker.folds);
   await delay(250);await shot('motion');
   await ev("$('roomTab2').click();document.querySelector('#comboPicker [data-preset=\"大劍防守\"]').click();document.querySelector('#comboPicker [data-combo-clip=\"chr_adv_sword_2h_walk\"]').scrollIntoView({block:'center'})");
   await delay(150);await shot('combo');
   await size(390,844);await delay(300);
   await ev("document.querySelector('#comboPicker [data-combo-clip=\"chr_def_sword_2h_guard\"]').scrollIntoView({block:'center'})");
   await shot('narrow');
   assert(await ev("['comboPicker','rack'].every(id=>$(id).scrollWidth<=$(id).clientWidth+2)"));
   await size(1160,820);
   await ev(`playback96.stop();cancelAnimationFrame(frame);$('comboPlay').click();
    window.previewTick=10000;
    window.inspectJoin=n=>{
     for(let i=0;i<n;i++){playback96.pump(window.previewTick);window.previewTick+=1000/30;playback96.render();updatePlayback()}
     const v=views[0];
     return {clock,clip:v.clip.name,prop:v.studioProp?.name,weight:v.sequenceMix?.old.getEffectiveWeight()};
    }`);
   for(const [name,n] of [['carry',33],['blend',8],['guard',11],['block',45],['recoil',37]]){
    console.log(name,await ev('window.inspectJoin('+n+')'));await shot(name);
   }
  }else if(mode==='steps'){
   const results=await ev('('+steps.toString()+')()');save('steps',results);console.log(results);
  }else{
   const result=await ev('('+live.toString()+')('+JSON.stringify(mode)+','+JSON.stringify(process.argv[3]||'大劍防守')+')');
   save('timing',result);console.log(result.summary);
  }
  if(errors.length)throw Error(errors.join('\n'));
 }finally{
  save('errors',errors);socket.close();await fetch(api+'close/'+tab.id);
 }
}
function catalog(){
 const stats={};
 for(const [id,attr] of [['clipButtons39','data-clip'],['comboPicker','data-combo-clip']]){
  const panel=$(id),nodes=[...panel.querySelectorAll('button['+attr+']')];
  const buttons=new Map(nodes.map(b=>[b.getAttribute(attr),b]));
  if(nodes.length!==buttons.size)throw Error('Duplicate '+id);
  const stems=new Set(),groups={};let count=0,variants=0;
  const required={walk:'移動',run:'移動',guard:'防禦',block:'防禦',front:'受擊'};
  for(const [name,entry] of Object.entries(armed803.menu)){
   const b=buttons.get(name);
   if(entry.baseClip){if(b)throw Error('Internal variant '+name);variants++;continue}
   if(!b||b.disabled||b.hidden||!b.closest('[data-grip]'))throw Error('Missing '+id+' '+name);
   const category=b.closest('[data-kind]').dataset.kind;
   const expected=({adv:'移動',def:'防禦',hit:'受擊',wpn:'防禦',atk:'攻擊'})[name.split('_')[1]];
   if(category!==expected)throw Error('Wrong category '+name);
   const family=b.closest('[data-weapon]').dataset.weapon;
   if(groups[entry.stem]&&groups[entry.stem]!==family)throw Error('Split '+entry.stem);
   groups[entry.stem]=family;stems.add(entry.stem);
   if(b.querySelector('path').getAttribute('d')==='undefined')throw Error('Missing icon '+name);
   count++;
  }
  for(const key of ['chr_guard_break','chr_perfect_block','chr_shield_break','chr_block_hit','chr_crouch_block']){
   const button=buttons.get(key);
   if(button?.closest('[data-weapon]')?.dataset.weapon!=='劍盾'||button?.closest('[data-kind]')?.dataset.kind!=='防禦')throw Error(key);
  }
  if(stems.size!==40||count!==470||new Set(Object.values(groups)).size!==40)throw Error('Weapon count '+JSON.stringify(groups));
  for(const stem of stems)for(const [action,label] of Object.entries(required)){
   const key='chr_'+({'移動':'adv','受擊':'hit','防禦':'def'}[label])+'_'+stem+'_'+action;
   if(buttons.get(key)?.closest('[data-kind]')?.dataset.kind!==label)throw Error(key);
  }
  for(const key of ['chr_hit_react','chr_hit_shoulder_l','chr_hit_shoulder_r','chr_hit_knockback','chr_stagger','chr_knockdown','chr_defeated']){
   const button=buttons.get(key);
   if(button?.closest('[data-weapon]')?.dataset.weapon!=='徒手'||button?.closest('[data-kind]')?.dataset.kind!=='受擊')throw Error(key);
  }
  for(const suffix of ['line','cone','arc']){
   const stem='cannon_2h_'+suffix;
   if(buttons.get('chr_atk_'+stem).closest('[data-weapon]').dataset.weapon!==groups[stem])throw Error(stem);
  }
  const folds={};
  for(const [stem,path] of Object.entries({
   unarmed:['近戰武器','徒手'],dual:['近戰武器','雙持'],axe_1h:['近戰武器','單手＋盾'],
   banner_2h:['中距離','雙手'],sickle_chain_throw:['中距離','雙持'],sling_whirl:['中距離','單手＋盾'],ranged_line_r:['遠距離','雙持'],
   bow_arc:['遠距離','雙手'],dagger_wand_1h_ranged:['遠距離','單手＋盾']})){
   const b=buttons.get('chr_adv_'+stem+'_walk'),g=b.closest('[data-grip]');
   if(g.dataset.grip!==path[1]||!g.dataset.fold.endsWith('/'+path.join('/')))throw Error(stem);
  }
  for(const box of panel.querySelectorAll(':scope > details')){
   const rows=[...box.querySelectorAll('[data-grip]')];
   if(!rows.length)continue;
   folds[box.dataset.fold]=rows.map(item=>item.firstChild.textContent);
   if(!['雙手','雙持','單手＋盾'].every(g=>rows.some(el=>el.dataset.grip===g)))throw Error(box.dataset.fold);
  }
  if(Object.keys(folds).length!==3)throw Error('Missing range');
  const node=buttons.get('chr_adv_sword_2h_walk');
  for(let e=node.parentElement;e;e=e.parentElement)if(e.tagName==='DETAILS')e.open=true;
  if(id==='clipButtons39')node.scrollIntoView({block:'center'});
  stats[id]={count,variants,stems:stems.size,folds,groups};
 }
 return stats;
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
 const snap=()=>JSON.parse(JSON.stringify(window.live415));
 let warm=null,start=null,marks=[];
 let first=performance.now(),previous=0;
 const cold=[];
 for(;;){
  const now=await wait();
  if(now>timeout||document.hidden||window.preview100||Number($('playRate').value)!==1)throw Error('Live check interrupted');
  if(engine.stats.paints===previous)continue;
  previous=engine.stats.paints;
  const frame={now,t:clock,debt:engine.debt,...engine.stats,body:window.body103.stats.body,clip:views[0].clip.name,step:$('comboList').querySelector('[aria-current]')?.firstChild.dataset.step};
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
 const end=snap();
 if(mode==='baseline')marks=cold;
 const a=marks[0],b=marks.at(-1),n=marks.length-1,sec=(b.now-a.now)/1000;
 const gaps=marks.slice(1).map((x,i)=>x.now-marks[i].now).sort((x,y)=>x-y);
 const transitions=marks.slice(1).filter((x,i)=>x.clip!==marks[i].clip||x.t<marks[i].t);
 const peak=marks.reduce((a,b)=>a.debt>b.debt?a:b);
 const summary={preset,sec,n,fps:n/sec,hz:(b.steps-a.steps)/sec,body:b.body-a.body,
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
 function pump(){
  now+=1000/30;
  e.pump(now);e.render();updatePlayback();
 }
 function assert(ok,why){if(!ok)throw Error(why+' at '+clock+' '+views[0].clip.name)}
 const runs=[];
 $('roomTab2').click();
 for(const preset of ['旋風斬','雙持防守','徒手防守','劍盾防守','步槍防守','長槍防守','走跑交替','大劍防守']){
  const loop=$('loop');
  if(loop.getAttribute('aria-pressed')==='true')loop.click();
  document.querySelector('[data-preset="'+preset+'"]').click();
  $('comboPlay').click();
  assert(!window.freeze,'Failed to start '+JSON.stringify({preset,play:$('comboPlay').disabled,status:$('comboStatus').textContent,items:[...$('comboList').children].map(li=>li.firstChild.dataset.step),resolve:armed803.resolve('chr_adv_dual_walk')}));
  pump();
  const v=views[0],fabric=v.fabric26,start=e.stats.initial,prop=v.studioProp;
  let last='',count=0,previous=null,worst=0,peak=0;
  const seen=[];
  for(;count<400;count++){
   const current=document.querySelector('#comboList [aria-current]');
   if(!current)break;
   const expected=current.firstChild.dataset.step;
   const resolved=armed803.resolve(expected);
   assert(v===views[0]&&v.fabric26===fabric&&start===e.stats.initial,'Actor or solver reset');
   assert(v.clip.name===resolved,'Unexpected clip for '+expected);
   const hand=v.bones.get('RightHand').getWorldPosition(new THREE.Vector3());
   const move=previous?hand.distanceTo(previous):0;
   assert(Number.isFinite(move),'Invalid hand');
   if(last!==current){
    const item=v.studioProp;
    if(/^(chr_adv_|chr_def_|chr_hit_|chr_atk_)/.test(expected)&&!expected.includes('unarmed'))assert(item&&item.visible&&item.parent,'Missing prop');
    if(['大劍防守','步槍防守','旋風斬'].includes(preset))assert(item===prop,'Weapon reloaded');
    if(expected.includes('unarmed'))assert(!item,'Stale prop');
    seen.push({name:resolved,at:clock,prop:item?.name,handStep:move,mix:!!v.sequenceMix});
    if(previous)worst=Math.max(move,worst);
    last=current;
   }
   if(v.sequenceMix)peak=Math.max(peak,move);
   previous=hand;
   pump();
  }
  assert(seen.length===$('comboList').children.length&&window.freeze&&count<400,'Failed final hold '+JSON.stringify({seen,paused:window.freeze,count,index:$('comboStatus').textContent,at:clock-v.sequenceStart,duration:v.clip.duration,steps:$('comboList').children.length,previousFrame}));
  assert(!v.sequenceMix&&v.mixer.existingAction(v.clip).getEffectiveWeight()===1,'Old action');
  assert($('clipSelect').value===v.id&&v.id===state.motion,'Clip selection');
  runs.push({preset,count,seen,worst,peak});
 }
 $('loop').click();$('comboPlay').click();pump();
 for(let i=0;i<39;i++)pump();
 const at=clock,v=views[0];
 $('pause').click();pump();pump();
 assert(clock===at,'Pause');
 $('pause').click();pump();pump();
 assert(clock>at&&v===views[0],'Resume');
 $('seekTime').value=500;$('seekTime').dispatchEvent(new Event('input'));pump();
 assert(window.freeze&&Math.abs(clock-v.sequenceStart-v.clip.duration/2)<1e-5,'Scrub');
 $('again').click();pump();
 assert(clock===0&&views[0].clip.name==='chr_adv_sword_2h_walk','Replay');
 for(let i=0;i<39;i++)pump();
 $('comboStop').click();pump();
 assert(window.freeze&&!document.querySelector('#comboList [aria-current]'),'Stop');
 document.querySelector('[data-clip="chr_def_unarmed_guard"]').click();pump();
 assert(views[0].clip.name==='chr_def_unarmed_guard'&&!views[0].studioProp,'Manual interrupt');
 $('comboClear').click();
 const mixed=['chr_def_unarmed_guard','chr_def_sickle_chain_throw_guard','chr_hit_sword_shield_guard_front','chr_adv_bow_arc_walk','chr_hit_ranged_line_r_front'];
 for(const name of mixed)document.querySelector('[data-combo-clip="'+name+'"]').click();
 $('comboPlay').click();pump();
 const actor=views[0],seen=[];
 for(let tick=0;tick<420;tick++){
  const name=actor.clip.name;
  assert(actor===views[0],'Mixed remount');
  if(name!==seen.at(-1)){
   assert(name===mixed[seen.length],'Mixed order');
   seen.push(name);
   const kits=Object.keys(actor).filter(k=>/^kit[0-9]+$/.test(k)&&actor[k]);
   const camera=armed803.menu[name].camera;
   assert(kits.length===(camera===446||!camera?0:1)&&!!actor.bow446===(camera===446),'Stale attachments');
   if(camera===627)assert(actor.kit627.sickle&&actor.kit627.spool,'Missing chain hand');
   if(seen.length===mixed.length)break;
  }
  pump();
 }
 assert(seen.length===mixed.length,'Missing mixed steps');
 document.querySelector('[data-clip="chr_hit_unarmed_front"]').click();pump();
 assert(!document.querySelector('#comboList [aria-current]')&&!views[0].studioProp,'Interrupted queue');
 runs.push({mixed:seen});
 return runs;
}
