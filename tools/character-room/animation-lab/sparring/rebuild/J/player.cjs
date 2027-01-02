// Original room, existing CDP session. Exercise J decisions and measure live seams.
const withTab=require('../../cdp.cjs'),fs=require('node:fs'),assert=require('node:assert/strict'),crypto=require('node:crypto');
const folder='.local/rebuild40/poles/J/',base='http://127.0.0.1:19831/';
const stems=['staff_2h','scythe','spear_2h','banner_2h','axe_2h','axe_hammer_2h','sword_2h'];
function scene(){
 const v=S.views[1],clips=v.row.clips,ids=Object.keys(clips).filter(k=>!clips[k].transition);
 if(v.row.revision!==23||!S.inertia||!S.drive||!S.chain||$('repeat').classList.contains('on'))throw Error('wrong mode');
 const pose=()=>['Hips','LeftHand','RightHand','LeftFoot','RightFoot',toolOf(v).name].flatMap(k=>v.root.getObjectByName(k).matrixWorld.elements);
 let seam=0;
 const states=[];
 function chain(){
  S.seek(1);const a=pose();tickFlow(0);const b=pose();
  const d=Math.max(...a.map((x,i)=>Math.abs(x-b[i])));
  if(!(d<1e-5))throw Error(S.role+' live seam '+d);
  seam=Math.max(d,seam);
 }
 const route=s=>findRole('atk_whirlwind'+s);
 const start=route('_start'),loop=route('_loop'),finish=route('_finish'),whole=route('');
 const dash=findRole('atk_dash');
 for(const k of ids){
  S.select(k);
  if(k===loop||k===start){
   if(flow.parts.at(-1).id!==finish)throw Error('missing finisher');
  }else if(flow.parts.length!==1)throw Error('unexpected windup '+k);
  for(const t of [0,.31,.5,.78,1]){S.seek(t);if(!pose().every(Number.isFinite))throw Error(k)}
 }
 for(const list of [[start,loop,loop,finish,dash],[start,loop,loop,dash,whole,dash],[dash,whole,whole,loop,finish],[whole,whole,dash,'guard','block','parry','evade','hit','attack','follow']]){
  S.select(list[0]);for(const k of list.slice(1))queueRole(k);
  let pass=0;
  while(flow.pending.length){
   states.push(flow.parts.map(p=>[p.id,p.from,p.end-p.start]));
   if(pass++>18)throw Error('queue stalled');
   chain();
  }
 }
 S.select('attack');S.seek(.25);const a=pose();queueRole('follow');
 if(!flow.combo||pose().some((x,i)=>Math.abs(a[i]-x)>.00001))throw Error('early rewind');
 S.clearPending();if(flow.combo)throw Error('cancel not restored');
 const edge=clips[v.pack.parser.json.asset.extras.combinations.attack.follow].depart;
 S.seek((edge+1)/120/S.duration);queueRole('follow');
 if(!flow.late||flow.combo)throw Error('late');
 chain();
 S.select('attack');queueRole('follow');S.seek(.96);S.clearPending();
 if(!flow.lock||flow.destination!=='follow'||flow.pending.length!==1)throw Error('lost committed action');
 chain();
 S.select(start);queueRole(loop);chain();
 if(flow.parts.at(-1).id!==finish)throw Error('release did not finish');
 S.seek(.96);queueRole('attack');chain();
 S.select(whole);
 if(v.fx)for(const tick of clips[whole].beats){
   S.seek(tick/(clips[whole].frames-1));draw();
   if(!v.fx.mesh.visible)throw Error('missing accent at '+tick);
 }
 return {ids:ids.map(k=>clips[k].id),seam,states,beats:clips[whole].beats};
}
async function run(){
 const results={};
 for(const stem of (process.argv.length>2?process.argv.slice(2):stems)){
  const path='.local/rebuild40/B/'+stem+'_pJ.glb';
  const hash=crypto.createHash('sha256').update(fs.readFileSync(path)).digest('hex'),r=results[stem]={hash};
  await withTab(base+'compare?weapon='+stem+'&view=linkJ&role=atk_whirlwind_start&queue=atk_whirlwind_loop,atk_whirlwind_loop,atk_whirlwind_finish,atk_dash&repeat=0&frame=0',async({ev,wait,send,delay})=>{
   await wait('window.compare?.ready',30000);
   const before=await ev('JSON.stringify(localStorage)');
   assert(await ev('flow.pending.length===4&&flow.combo'));
   await ev('('+trace.toString()+')();S.loadBanks().then(()=>true)');
   assert((await ev('Promise.all(digests)')).includes(hash));
   r.compare=await ev('('+scene.toString()+')()');
   r.windows=await ev('('+checkWindows.toString()+')()');
   await ev("play(false);S.select(findRole('atk_whirlwind_start'));for(const k of ['atk_whirlwind_loop','atk_whirlwind_loop','atk_whirlwind_finish','atk_dash'])queueRole(findRole(k));S.seek(.93);draw();true");
   const shot=await send('Page.captureScreenshot',{format:'jpeg',quality:86});
   fs.writeFileSync(folder+stem+'-join.jpg',Buffer.from(shot.data,'base64'));
   await ev("play(true);true");await delay(630);
   r.live=await ev("play(false);({turn:flow.turn,role:S.views[1].c.route,seconds:S.cursor*S.duration})");
   assert(r.live.turn>=1,'1x did not enter loop');
   assert.equal(await ev('JSON.stringify(localStorage)'),before);
  },[1340,744]);
  await withTab(base+'?weapon='+stem+'&opponent='+stem+'&version=PJ',async({ev,wait})=>{
   await wait('window.stage?.versions',30000);
   await ev('stage.play(false);('+trace.toString()+')();load("duel").then(()=>true)');
   r.duel=await ev('('+duel.toString()+' )(23)');
   assert((await ev('Promise.all(digests)')).includes(hash));
   await ev('load("single").then(()=>true)');
   assert.equal(await ev('$("take").options.length'),r.compare.ids.length);
  });
  fs.writeFileSync(folder+'mounted-'+stem+'.json',JSON.stringify(r,null,2));
  console.log(stem,r.compare.ids.length,r.windows,r.compare.seam,r.live,r.duel.peak);
 }
}
run().catch(e=>{console.error(e);process.exitCode=1});

function trace(){
 const parse=THREE.GLTFLoader.prototype.parse;
 window.digests=[];
 THREE.GLTFLoader.prototype.parse=function(data,...rest){
  if(data instanceof ArrayBuffer)digests.push(crypto.subtle.digest('SHA-256',data).then(b=>Array.from(new Uint8Array(b),x=>x.toString(16).padStart(2,'0')).join('')));
  return parse.call(this,data,...rest);
 };
}
function duel(revision){
 const [a,b]=stage.actors, cases={};
 if(a.row.revision!==revision||b.row.revision!==revision)throw Error('wrong duel');
 const pose=(actor,p)=>{
  actor.draw(p);
  return ['Hips','LeftHand','RightHand','LeftFoot','RightFoot',actor.root.children.find(x=>x.name.startsWith('Tool54_')).name].flatMap(k=>actor.root.getObjectByName(k).matrixWorld.elements);
 };
 let peak=0;
 for(const mode of ['steady','open','counter','roll','mixed','manual']){
  const sim=plan(a.row,b.row,mode,0,0,false,[{role:'block',t:1.01},{role:'parry',t:4.25}]);
  if(!sim.moves[0][1].c.combo)throw Error('No attack to pursuit link');
  cases[mode]=sim.turns.map(e=>e.outcome);
  for(const [i,moves] of sim.moves.entries()){
   const actor=i?b:a,side=i?'right':'left';
   for(const m of moves)for(const t of [m.entry??m.start,m.end]){
    const edge=t+sim.turns.reduce((s,v)=>s+(v.time<t?v.freeze:0),0);
    const p=pose(actor,sim.tick(Math.max(0,edge-1e-7))[side]),q=pose(actor,sim.tick(edge+1e-7)[side]);
    const d=Math.max(...p.map((x,j)=>Math.abs(x-q[j])));
    if(!Number.isFinite(d))throw Error('invalid duel');
    peak=Math.max(peak,d);
   }
  }
 }
 return {cases,peak};
}
function checkWindows(){
 const v=S.views[1],clips=v.row.clips,meta=v.pack.parser.json.asset.extras;
 const keys=Object.keys(clips).filter(k=>clips[k].event.at),r={cuts:0,automaticFinish:0,spinPort:0};
 const role=k=>findRole('atk_whirlwind_'+k);
 for(const a of keys)for(const b of keys){
  const finish=clips[a].end==='spin',wind=clips[b].start==='spin';
  const entry=finish?role('finish'):a,exit=wind?role('start'):b;
  const link=meta.combinations[entry][exit],edge=clips[link].depart;
  function plan(t){
   S.role=a;flow.pending=[b];flow.resume=0;S.duration=clips[a].duration;S.cursor=t/120/S.duration;
   planFlow();
   if(flow.parts.some(p=>p.end<=p.start))throw Error('non-positive duration');
  }
  if(finish){
   plan(clips[a].frames-2);
   if(!flow.combo||flow.late)throw Error('phase port');
   if(wind){
    if(flow.parts.length!==1)throw Error('repeated loop');
    r.spinPort++;
   }else{
    if(!flow.parts.some(p=>p.id===link))throw Error('exit');
    r.automaticFinish++;
   }
   continue;
  }
  for(const t of [edge-1,edge]){
   plan(t);
   if(!flow.combo||flow.late||!flow.parts.some(p=>p.id===link))throw Error('early '+link);
  }
  plan(edge+1);
  if(flow.combo||!flow.late||flow.parts[0].id!==a||Math.abs(flow.parts[0].end-clips[a].duration)>1e-6)throw Error('late '+link);
  r.cuts++;
 }
 return r;
}
