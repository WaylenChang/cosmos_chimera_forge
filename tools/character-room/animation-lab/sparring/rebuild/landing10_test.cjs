// Public IDs, action switching, repeat and comparison playback on the existing lab browser.
const withTab=require('../cdp.cjs'),assert=require('node:assert/strict'),fs=require('node:fs');
const base='http://127.0.0.1:19831/',out='.local/rebuild40/greatsword/';
const expected=JSON.parse(fs.readFileSync('Art/_incoming/motion828/828c/check-1798440722676/catalog.json')).combo.filter(k=>k.includes('_sword_2h_')).sort();
async function verify(){
 const result={};
 await withTab(base+'compare?weapon=sword_2h&view=landing&trail=1&role=atk_sweep&queue=guard,block,atk_front&frame=0',async({ev,wait,errors})=>{
  await wait('window.compare?.ready',20000);
  const data=await ev(`(()=>{
   const ids=[],v=S.views[1];
   const pose=()=>['Hips','LeftHand','RightHand','LeftFoot','RightFoot','Tool54_Kit499sword'].flatMap(b=>v.root.getObjectByName(b).matrixWorld.elements);
   if(flow.pending.length!==3||flow.destination!=='guard')throw Error('queue missing');
   let peak=0;
   if(!S.landing||S.views[0].row.revision!==9||v.row.revision!==10)throw Error('not matched');
   function check(){
    if(S.views[0].bound!==v.bound||Math.abs(S.views[0].action.time-v.action.time)>1e-5)throw Error('clock mismatch');
    const end=pose();
    tickFlow(0);
    const now=pose();
    peak=Math.max(peak,...end.map((x,j)=>Math.abs(x-now[j])));
    if(!(peak<.00001))throw Error('seam '+S.role+' '+peak);
   }
   for(const k of ['guard','block','atk_front']){
    S.seek(1);check();if(S.role!==findRole(k))throw Error('chain '+k);
   }
   S.seek(1);check();
   if(S.role!==findRole('atk_sweep')||flow.pending.length!==3)throw Error('queue did not wrap');
   $('repeat').click();
   for(const k of ['guard','block','atk_front']){S.seek(1);check()}
   if(flow.destination!==S.role||flow.pending.length)throw Error('queue failed to end');
   $('repeat').click();
   for(const id of ['adv_jump','atk_jump','atk_jump_right','atk_jump_left','atk_jump_backward']){
    S.select(findRole(id));
    const tags=[...$('ruler').children];
    for(const [name,tick] of [['蹬地',96],['落地',v.c.landing.touch],['承重',v.c.landing.absorb]]){
     tags.find(t=>t.textContent===name).click();
     if(+$('frameNo').value!==tick)throw Error(id+' '+name);
    }
   }
   for(const opt of $('catalog6').options){
    S.select(opt.value);ids.push(v.c.id);
    if(v.c.event.at){$('jump').click();if(+$('frameNo').value!==v.c.event.tick)throw Error('strike '+opt.value)}
    for(const p of flow.parts)S.seek((p.start+p.end)/2/S.duration);
    S.seek(1);check();
   }
   S.select(findRole('atk_jump'));
   for(const id of ['atk_jump_right','atk_sweep_r','atk_jump_left','atk_jump_backward','atk_jump','atk_dash'])queueRole(findRole(id));
   for(let i=0;i<6;i++){
    if(!flow.combo)throw Error('jump chain '+S.role);
    if(v.c.landing){
     for(const [name,key] of [['蹬地','push'],['落地','touch'],['承重','absorb']]){
      [...$('ruler').children].find(el=>el.textContent===name).click();
      if(+$('frameNo').value+flow.resume!==v.c.landing[key])throw Error('jump marker '+S.role);
     }
    }
    S.seek(1);check();
   }
   S.select(findRole('atk_whirlwind_start'));
   for(const n of ['loop','loop','finish'])queueRole(findRole('atk_whirlwind_'+n));
   for(let i=0;i<3;i++){S.seek(1);check()}
   const routes=Object.keys(v.row.clips).filter(k=>v.row.clips[k].event.at);
   if(routes.length!==19)throw Error('missing attacks');
   let pairs=0;
   for(const a of routes)for(const b of routes){
    S.role=a;flow.pending=[b];flow.resume=0;S.cursor=0;
    planFlow();
    if(!flow.combo||flow.parts.some(p=>p.end<=p.start))throw Error(a+' / '+b);
    pairs++;
   }
   S.select(findRole('atk_sweep'));
   for(const k of ['atk_sweep_r','atk_front','atk_sweep_l','atk_whirlwind_loop','atk_dash'])queueRole(findRole(k));
   for(let i=0;i<6;i++){
    if(!flow.combo)throw Error('not a chain '+S.role);
    $('jump').click();
    if(+$('frameNo').value!==v.c.event.tick)throw Error('hit drift '+S.role);
    for(const p of flow.parts)S.seek((p.start+p.end)/2/S.duration);
    S.seek(1);check();
   }
   S.select(findRole('atk_sweep'));S.seek(.97);
   queueRole('attack');
   if(flow.pending.length!==1||flow.destination!=='attack')throw Error('late duplicate');
   S.seek(1);check();
   S.select('attack');S.seek(.43);
   const sample=pose();queueRole('follow');
   if(!flow.combo||pose().some((x,j)=>Math.abs(x-sample[j])>1e-5))throw Error('early queue jump');
   S.clearPending();
   if(flow.combo||Math.abs(S.duration-v.row.clips.attack.duration)>1e-5)throw Error('lost recovery');
   S.seek(.9);queueRole('follow');
   if(!flow.late||flow.combo)throw Error('late rewind');
   S.select('attack');$('flowNext').value='follow';$('enqueue').click();S.seek(.99);
   if(!flow.lock)throw Error('not in connector');
   $('unqueue').click();
   if(flow.destination!=='follow'||flow.pending.length!==1)throw Error('interrupted');
   S.play(true);
   return {ids,peak,pairs};
  })()`);
  assert.deepEqual(data.ids.sort(),expected);
  Object.assign(result,data);
  await wait('flow.turn===1&&S.role==="follow"',6500);
  await ev('S.play(false);true');
  assert.deepEqual(errors,[]);
 },[1280,760]);
 await withTab(base+'?weapon=sword_2h&version=R10',async({ev,wait,errors})=>{
  await wait('window.stage?.versions',20000);
  await ev("stage.play(false);$('two').value='sword_2h';load('duel').then(()=>true)");
  await wait('stage.ready && stage.actors[1].row.revision===10',15000);
  result.duel=await ev(`(()=>{
   const a=stage.actors[0],b=stage.actors[1],cases={};
   let peak=0;
   const world=(a,p)=>{
    a.draw(p);
    return ['Hips','LeftHand','RightHand','LeftFoot','RightFoot','Tool54_Kit499sword'].flatMap(k=>a.root.getObjectByName(k).matrixWorld.elements);
   };
   for(const mode of ['steady','open','counter','roll','mixed','manual']){
    const sim=plan(a.row,b.row,mode,0,0,false,[{role:'block',t:1.01},{role:'parry',t:4.25}]);
    if(!sim.moves[0][1].c.combo||Math.abs(sim.turns[1].at-sim.turns[0].at-.775)>1e-6)throw Error('missing attack link');
    cases[mode]=sim.turns.map(t=>t.outcome);
    for(const [i,moves] of sim.moves.entries()){
     const actor=i?b:a,side=i?'right':'left';
     for(const m of moves)for(const t of [m.entry??m.start,m.end]){
      const edge=t+sim.turns.reduce((s,v)=>s+(v.time<t?v.freeze:0),0);
      const x=world(actor,sim.tick(Math.max(0,edge-1e-7))[side]),y=world(actor,sim.tick(edge+1e-7)[side]);
      const error=Math.max(...x.map((v,j)=>Math.abs(y[j]-v)));
      if(!(error<.00001))throw Error('duel '+mode+' '+side+' '+m.role+' '+t+' '+error);
      peak=Math.max(peak,error);
     }
    }
   }
   return {cases,peak,sha:a.row.sha256};
  })()`);
  assert.deepEqual(result.duel.cases.mixed,['block','hit']);
  assert.deepEqual(['steady','open','counter','roll'].map(k=>result.duel.cases[k][0]),['block','hit','parry','evade']);
  await ev("load('single').then(()=>true)");
  await wait("stage.ready&&stage.mode==='single'",10000);
  const count=await ev(`(()=>{
   const a=stage.actors[0];
   for(const [role,c] of Object.entries(a.row.clips)){
    const get=t=>{
     a.draw({role,t,x:0,w:1});
     return a.root.getObjectByName('Tool54_Kit499sword').matrixWorld.elements.slice();
    };
    const x=get(0),y=get(c.duration),d=c.delta;
    if(x.some((v,i)=>Math.abs(v+(i>=12&&i<=14?d[i-12]:0)-y[i])>1e-5))throw Error('loop '+role);
   }
   return $('take').options.length;
  })()`);
  assert.equal(count,40);
  assert.deepEqual(errors,[]);
 });
 console.log(result.duel);
 result.sha256=require('node:crypto').createHash('sha256').update(fs.readFileSync('.local/rebuild40/B/sword_2h_r10.glb')).digest('hex');
 assert.equal(result.duel.sha,result.sha256);
 fs.writeFileSync(out+'r10-player.json',JSON.stringify(result,null,1));
 console.log(result.ids.length,'loops, live queue and spin verified, max matrix error',result.peak);
}
verify().catch(e=>{console.error(e);process.exitCode=1});



