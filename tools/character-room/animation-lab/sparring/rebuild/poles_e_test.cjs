const studyF=process.argv.includes('--study-f');
// Exercise both existing players and verify the actual bytes submitted to GLTFLoader.
const reach=true,refined=process.argv[2]==='C';
const revision=studyF?18:reach?16:refined?13:12,version=studyF?'PF':reach?'PE':refined?'PC':'PB',layout=studyF?'linkF':reach?'linkE':refined?'polish':'chain';
const withTab=require('../cdp.cjs'),assert=require('node:assert/strict'),fs=require('node:fs'),crypto=require('node:crypto');
const dir='.local/rebuild40/poles/',base='http://127.0.0.1:19831/';
const list=reach?['spear_2h','banner_2h','staff_2h','scythe']:Object.keys(JSON.parse(fs.readFileSync(dir+'play-A.json')));
function trace(){
 const parse=THREE.GLTFLoader.prototype.parse;
 window.digests=[];
 THREE.GLTFLoader.prototype.parse=function(data,...rest){
  if(data instanceof ArrayBuffer)digests.push(crypto.subtle.digest('SHA-256',data).then(b=>Array.from(new Uint8Array(b),x=>x.toString(16).padStart(2,'0')).join('')));
  return parse.call(this,data,...rest);
 };
}
function compare(revision){
 const v=S.views[1],ids=[],clips=v.row.clips;
 const pose=()=>['Hips','LeftHand','RightHand','LeftFoot','RightFoot',toolOf(v).name].flatMap(k=>v.root.getObjectByName(k).matrixWorld.elements);
 let peak=0,pairs=0;
 const step=()=>{
  S.seek(1);const end=pose();tickFlow(0);
  peak=Math.max(peak,...pose().map((n,i)=>Math.abs(n-end[i])));
  if(peak>.00001)throw Error('seam '+S.role+' '+peak);
 };
 if(!S.chain||v.row.revision!==revision||(revision>=13&&(!S.stance||S.views[0].row.revision!==(revision===18?16:revision===16?14:revision-1))))throw Error('wrong layout');
 for(const [id,c] of Object.entries(clips)){
  if(c.transition)continue;
  ids.push(c.id);
  S.select(id);S.seek(.51);S.seek(0);
  if(!pose().every(Number.isFinite))throw Error(id);
 }
 const attacks=Object.keys(clips).filter(k=>clips[k].event.at);
 for(const a of attacks)for(const b of attacks){
  S.role=a;flow.pending=[b];flow.resume=0;S.cursor=0;planFlow();
  if(!flow.combo||flow.parts.some(p=>p.end<=p.start))throw Error(a+' / '+b);
  pairs++;
 }
 S.select(findRole('atk_jump'));
 for(const k of ['atk_jump_right','atk_sweep_r','atk_dash','atk_roll_backward','atk_whirlwind_start','atk_whirlwind_loop','atk_whirlwind_loop','atk_whirlwind_finish','guard','block','parry','evade','adv_walk','adv_sneak','hit','adv_crouch','atk_rise'])queueRole(findRole(k));
 while(flow.pending.length){
  for(const p of flow.parts)S.seek((p.start+p.end)/2/S.duration);
  step();
 }
 S.select('attack');S.seek(.38);const before=pose();queueRole('follow');
 if(!flow.combo||pose().some((n,i)=>Math.abs(n-before[i])>.00001))throw Error('early rewind');
 S.clearPending();
 if(flow.combo||Math.abs(S.duration-clips.attack.duration)>.00001)throw Error('lost solo recovery');
 const cut=clips[v.pack.parser.json.asset.extras.combinations.attack.follow];
 S.seek(cut.depart/120/S.duration);queueRole('follow');
 if(!flow.combo)throw Error('at boundary');
 S.select('attack');S.seek((cut.depart+1)/120/S.duration);queueRole('follow');
 if(flow.combo||!flow.late)throw Error('missed queue');
 S.select('attack');queueRole('attack');S.seek(.98);S.clearPending();
 if(!flow.lock||flow.pending.length!==1||flow.destination!=='attack')throw Error('cancelled committed path');
 step();
 return {ids,peak,pairs};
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
async function run(){
 const result={};
 for(const stem of list){
  const expected=JSON.parse(fs.readFileSync(dir+stem+'-A.json'));
  const digest=crypto.createHash('sha256').update(fs.readFileSync('.local/rebuild40/B/'+stem+'_p'+version[1]+'.glb')).digest('hex');
  const r=result[stem]={digest};
  await withTab(base+'compare?weapon='+stem+'&view='+layout+'&role=atk_jump&queue=atk_jump_right,atk_sweep_r&frame=0&repeat=0',async({ev,wait})=>{
   await wait('window.compare?.ready',30000);
   assert(await ev('S.chain&&flow.pending.length===2&&flow.combo'));
   await ev('('+trace.toString()+')();S.loadBanks().then(()=>true)');
   r.compare=await ev('('+compare.toString()+')('+revision+')');
   assert.deepEqual(r.compare.ids.sort(),Object.values(expected.takes).map(a=>a.id).sort());
   const digests=await ev('Promise.all(digests)');
   assert(digests.includes(digest)&&digests.includes(reach?JSON.parse(fs.readFileSync(dir+(studyF?'E':'D')+'/'+stem+'-audit.json')).hashes[studyF?'E':'D']:refined?JSON.parse(fs.readFileSync(dir+stem+'-audit.json')).hashes.B:expected.sha256));
  });
  await withTab(base+'?weapon='+stem+'&opponent='+stem+'&version='+version,async({ev,wait})=>{
   await wait('window.stage?.versions',30000);
   await ev('stage.play(false);('+trace.toString()+')();load("duel").then(()=>true)');
   r.duel=await ev('('+duel.toString()+')('+revision+')');
   assert((await ev('Promise.all(digests)')).includes(digest));
   await ev('load("single").then(()=>true)');
   assert.equal(await ev('$("take").options.length'),r.compare.ids.length);
  });
  console.log(stem,r.compare.ids.length,r.compare.pairs,r.compare.peak,r.duel.peak);
  fs.writeFileSync(dir+(studyF?'F/':reach?'E/':refined?'C/':'')+'players.partial.json',JSON.stringify(result,null,2));
 }
 fs.writeFileSync(dir+(studyF?'F/':reach?'E/':refined?'C/':'')+'players.json',JSON.stringify(result,null,2));
}
run().catch(e=>{console.error(e);process.exitCode=1});
