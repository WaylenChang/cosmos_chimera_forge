// Browser and exchange checks in owned tabs only.
const withTab=require('../cdp.cjs'),fs=require('node:fs'),assert=require('node:assert/strict');
const path='.local/rebuild40/greatsword/',url='http://127.0.0.1:19831/';
const proof={};
async function run(){
 await withTab(url+'compare?weapon=sword_2h&role=attack',async({ev,wait,errors,delay})=>{
  await wait("window.compare?.ready && compare.references?.ready",14000);
  const display=await ev(`(async()=>{
   compare.play(false);
   if($('old').value!=='priorB')throw Error('Control');
   const variants=[];
   for(const v of ['priorA','oldB','oldA','priorB']){
    $('old').value=v;await compare.loadBanks();
    if(compare.views[0].c.revision===2||!compare.views.slice(1).every(x=>x.c.revision===2))throw Error('source');
    variants.push(compare.views.map(x=>x.el.querySelector('a').getAttribute('href')));
   }
   $('refMode').value='rig';$('refMode').onchange();return variants;
  })()`);
  await wait('refs.ready && refs.mode==="rig"');
  assert.equal(display.length,4);
  proof.comparisons=display;
  const cycle=await ev(`(async()=>{
   $('sync').value='seconds';$('sync').onchange();
   compare.seek(0);compare.play(true);
   let previous=-1,wraps=0,n=0;const start=performance.now();
   while(wraps<2&&performance.now()-start<8200){
     await new Promise(requestAnimationFrame);
     if(S.cursor<previous)wraps++;
     for(const v of S.views)if(!v.hips.matrixWorld.elements.every(Number.isFinite))throw Error('pose');
     n++;previous=S.cursor;
   }
   compare.play(false);compare.seek(.35);
   const a=refs.rig.action.time;
   compare.seek(.97);compare.seek(.35);
   if(Math.abs(a-refs.rig.action.time)>1e-5)throw Error('donor time');
   return {wraps,n,donor:refs.rig.action.getClip().name};
  })()`);
  proof.playback=cycle;assert.equal(cycle.wraps,2);
  await ev("$('refMode').value='movie';$('refMode').onchange();true");
  await wait("refs.ready&&$('refVideo').readyState>=2");
  assert.equal(errors.length,0);
 });
 await withTab(url+'?weapon=sword_2h&version=B',async({ev,wait,errors})=>{
  await wait('window.stage?.versions',14000);
  const info=await ev(`(async()=>{
    stage.play(false);
    const out={};
    for(const v of ['priorB','priorA','A','B','R3','R4','R5']){
     $('ver').value=v;await stage.load();
     const a=stage.actors[0],s=stage.sim;
     const active=v==='B'||v==='A'||v==='R3'||v==='R4'||v==='R5';
     if(active!==a.url.includes(v==='R5'?'_r5.glb':v==='R4'?'_r4.glb':v==='R3'?'_r3.glb':'_r2.glb'))throw Error(a.url);
     const result={url:a.url,sha:a.row.sha256,turns:s.turns.map(t=>t.outcome)};
     if(active){
      const tally={};
      for(const defender of stage.banks[v].rows){
       for(const [policy,expect] of [['steady','block'],['counter','parry'],['open','hit'],['roll','evade'],['mixed','block']]){
        const sim=plan(a.row,defender,policy,0,0);
        const first=sim.turns[0].outcome;
        if(first!==expect)throw Error('exchange '+policy+' '+first);
        if(sim.moves[0][1].role!=='follow')throw Error('missing chase');
        tally[policy]=(tally[policy]||0)+1;
       }
       if(plan(a.row,defender,'open',1.2,0).turns[0].outcome!=='miss')throw Error('range');
      }
      result.matrix=tally;
      const hand=a.root.getObjectByName('RightHand'),blade=a.root.children.find(o=>o.name.startsWith('Tool'));
      let maxStep=0,p0=null;
      for(let k=0;k<=480;k++){
       const time=k/480*(s.moves[0][1].start+s.turns[0].freeze+.22);
       const pose=s.tick(time).left;a.draw(pose);
       if(!hand.matrixWorld.elements.every(Number.isFinite))throw Error('elbow');
       const tip=blade.localToWorld(new THREE.Vector3(0,1.4966,0));
       if(p0)maxStep=Math.max(maxStep,tip.distanceTo(p0));p0=tip;
      }
      if(maxStep>.22)throw Error('seam '+maxStep);
      result.maxStep=maxStep;
      if(v==='R3'||v==='R4'||v==='R5'){

 
 const hands=['LeftHand','RightHand'].map(v=>a.root.getObjectByName(v));
 const map={};let prev;
 for(let k=0;k<=Math.ceil(s.duration*240);k++){
  const t=Math.min(k/240,s.duration),p=s.tick(t).left;a.draw(p);
  const key=p.role+(p.w<1?'_blend':'');
  const w=map[key]??={max:0,speed:0,count:0};w.count++;
  for(let i=0;i<2;i++){
   const pos=hands[i].localToWorld(new THREE.Vector3(i?-.052:.052,v==='R5'?-.033+.007*(p.role==='follow'?p.w:0):-.026,0));
   blade.worldToLocal(pos);
   const hold=i?.042:-.066,target=i?.085:-.076;
   const d=pos.distanceTo(new THREE.Vector3(0,p.role==='follow'?hold*(1-p.w)+target*p.w:hold,0));
   if(d>w.max){w.max=d;w.t=t}
  }
  const point=blade.localToWorld(new THREE.Vector3(0,1.496625,0));
  if(prev)w.speed=Math.max(w.speed,prev.distanceTo(point)*240);prev=point;
 }
 stage.seek(s.turns[0].wall);
 
        if(map.attack.max>.0015||map.follow_blend.max>.0015||map.attack_blend.max>.0015)throw Error('grip '+JSON.stringify(map));
        result.grip=map;
      }
      stage.seek(0);stage.seek(s.turns[0].wall);
      const x=hand.matrixWorld.toArray();
      stage.seek(s.duration);stage.seek(s.turns[0].wall);
      if(hand.matrixWorld.toArray().some((y,j)=>Math.abs(y-x[j])>1e-5))throw Error('replay');
     }
     out[v]=result;
    }
    return out;
  })()`);
  for(const bank of ['A','B','R3','R4','R5']){
   const validation=JSON.parse(fs.readFileSync(path+(bank.startsWith('R')?bank.toLowerCase():bank)+'-validation.json'));
   assert.equal(validation.sha||validation.sha256,info[bank].sha);
   assert.deepEqual(info[bank].turns,['block','evade']);
  }
  proof.exchanges=info;
  assert.equal(errors.length,0);
 });
 fs.writeFileSync(path+'player.json',JSON.stringify(proof,null,1));console.log('PASS',proof.playback,proof.exchanges.R5);
}
run().catch(e=>{console.error(e);process.exitCode=1});
