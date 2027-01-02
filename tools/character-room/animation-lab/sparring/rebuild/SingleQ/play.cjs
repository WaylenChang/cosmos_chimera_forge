const tab=require('../../cdp.cjs'),fs=require('fs'),assert=require('node:assert/strict');
const base='http://127.0.0.1:19831/',D='../../../../../.local/rebuild40/SingleQ/';
async function main(){
 const result={};
 await tab(base+'compare?view=linkV&weapon=dagger_wand_1h&role=attack&queue=atk_front,atk_rise&rate=1.5&repeat=0',async({ev,wait,errors,send})=>{
  await wait('window.compare?.ready&&compare.flowState.turn>=2');
  result.played=await ev('[compare.role,compare.flowState.played,compare.flowState.turn]');
  assert.equal(result.played[0],'atk_rise');
  result.bridges=await ev(`(()=>{
   const v=compare.views[1],clips=v.row.clips;
   compare.play(false);
   return v.pack.animations.filter(a=>a.name.startsWith("sq_")).map(a=>{
    const mix=new THREE.AnimationMixer(v.root),action=mix.clipAction(a).play();
    action.setLoop(THREE.LoopOnce,1);action.clampWhenFinished=true;
    const err=[],hand=v.root.getObjectByName('RightHand'),prop=v.root.children.find(x=>x.name.startsWith('Tool54_'));
    for(let i=0;i<=Math.round(a.duration*240);i++){
     mix.setTime(Math.min(a.duration-1e-7,i/240));v.root.updateMatrixWorld(true);
     const x=hand.localToWorld(new THREE.Vector3(-.052,-.026,0));
     err.push(x.distanceTo(prop.getWorldPosition(new THREE.Vector3()))*1000)
    }
    mix.stopAllAction();return [a.name,clips[a.name].swaps,err.length,Math.max(...err)]
   })
  })()`);
  assert.deepEqual(result.bridges.map(r=>r[1]),[[],['Right']]);
  result.late=await ev("compare.select('attack');compare.seek(.91);compare.queueRole('atk_front');[compare.flowState.late,compare.flowState.combo,compare.duration,compare.views[1].row.clips.attack.duration]");
  assert(result.late[0]&&!result.late[1]&&Math.abs(result.late[2]-result.late[3])<1e-6);
  result.banks=await ev(`(async()=>{
   const report=[];
   for(const key of ['draftQ','craftV','sourceV','linkV']){
    document.getElementById('old').value=key;await compare.loadBanks();
    report.push(compare.views.map(v=>v.row.revision))
   }
   return report
  })()`);
  assert.deepEqual(result.banks,[[26,27],[27,31],[26,31],[26,31]]);
  for(const [s,r,next] of [['dual','evade','atk_sweep_l'],['sword_shield_guard','block','atk_rise'],['sword_1h','atk_roll_backward','atk_front'],['axe_1h','parry','attack']]){
   result[s]=await ev(`(async()=>{
    document.getElementById('weapon').value='${s}';await compare.loadBanks();
    compare.select('${r}');compare.queueRole('${next}');compare.seek(.94);
    return [compare.flowState.combo,compare.views[1].bound,compare.views[1].pack.animations.length]
   })()`);
   assert(result[s][0]);
  }
 });
 await tab(base+'?version=QV&weapon=dual&opponent=sword_shield_guard&policy=counter&at=contact',async({ev,wait})=>{
  await wait('window.stage?.versions');
  result.duel=await ev(`(async()=>{
    const r=[];
    for(const version of ['QV','Q0','QD','QV']){
     document.querySelector('#ver').value=version;await stage.load();stage.seek(stage.sim.turns[0].wall);
     r.push([stage.actors.map(a=>a.url),stage.sim.turns.map(t=>t.outcome)])
    }
    return r
  })()`);
  assert(result.duel.at(-1)[0].every(x=>x.endsWith('_sqV.glb')));
 });
 console.log(result);
 fs.writeFileSync(D+'playback.json',JSON.stringify(result,null,2));
}
main().catch(e=>{console.error(e);process.exitCode=1});
