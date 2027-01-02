const tab=require('../../cdp.cjs'),fs=require('fs'),assert=require('node:assert/strict');
const base='http://127.0.0.1:19831/',D='../../../../../.local/rebuild40/SingleAF/';
async function main(){
 const result={};
 await tab(base+'compare?view=linkAF&weapon=dagger_wand_1h&role=attack&queue=atk_front,atk_rise&rate=1.5&repeat=0',async({ev,wait,errors,send})=>{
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
     const x=hand.localToWorld(new THREE.Vector3(-.052,-.041,0));
     err.push(x.distanceTo(prop.getWorldPosition(new THREE.Vector3()))*1000)
    }
    mix.stopAllAction();return [a.name,clips[a.name].swaps,err.length,Math.max(...err)]
   })
  })()`);
  assert.deepEqual(result.bridges.map(r=>r[1]),[[],['Right']]);
  result.late=await ev("compare.select('attack');compare.seek(.91);compare.queueRole('atk_front');[compare.flowState.late,compare.flowState.combo,compare.flowState.parts[0].end,compare.views[1].row.clips.attack.duration,compare.flowState.parts.map(p=>p.id)]");
  assert(result.late[0]&&!result.late[1]&&Math.abs(result.late[2]-result.late[3])<1e-6);
  result.memory=await ev(`(()=>{
   const checks=[];
   for(const [slot,next] of [['atk_rise','attack'],['attack','atk_rise'],['attack','atk_front'],['atk_rise','atk_sneak_rise']]){
    compare.select(slot);
    const solo=compare.flowState.parts.at(-1).clip.end;
    compare.queueRole(next);
    const edge=compare.flowState.parts.at(-1).clip;
    checks.push([slot,solo,next,edge.swaps.length]);
   }
   return checks
  })()`);
  assert.deepEqual(result.memory.map(r=>[r[1],r[3]]),[['idle_forward',1],['idle',1],['idle',0],['idle_forward',0]]);
  result.banks=await ev(`(async()=>{
   const report=[];
   for(const key of ['sourceZ','sourceAD','sourceXZ','linkAD','linkXZ','sourceAE','linkAE','sourceAF','linkAF','sourceEAF','linkEAF','linkAF']){
    document.getElementById('old').value=key;await compare.loadBanks();
    report.push(compare.views.map(v=>v.row.revision))
   }
   return report
  })()`);
  assert.deepEqual(result.banks,[[34,35],[38,39],[33,35],[38,39],[33,35],[39,40],[39,40],[39,41],[39,41],[40,41],[40,41],[39,41]]);
  for(const [s,r,next] of [['dagger_wand_1h','attack','atk_front'],['dual','evade','atk_sweep_l'],['sword_shield_guard','block','atk_rise'],['sword_1h','atk_roll_backward','atk_front'],['axe_1h','parry','attack']]){
   result[s]=await ev(`(async()=>{
    document.getElementById('weapon').value='${s}';await compare.loadBanks();
    compare.select('${r}');compare.queueRole('${next}');compare.seek(.94);
    const v=compare.views[1],meta=v.pack.parser.json.asset.extras;
    const bytes=new Float32Array(await v.pack.parser.getDependency('bufferView',meta.edgeView));
    const stride=215+10*meta.props.length;
    let samples=0,paths=0;
    for(const [id,e] of Object.entries(meta.edges)){
      v.row.expand(id);
      const clip=THREE.AnimationClip.findByName(v.pack.animations,id);
      const n=1+(e.frames-1)*e.density;
      samples+=n;
      let k=0;
      for(const track of clip.tracks){
       const size=track.getValueSize();
       if(track.times.length!==n||Math.abs(track.times[n-1]-clip.duration)>1e-5)throw Error(id+' clock');
       for(let t=0;t<n;t++)for(let j=0;j<size;j++)if(track.values[t*size+j]!==bytes[e.offset+t*stride+k+j])throw Error(id+' pose');
       k+=size;
      }
      if(k!==stride)throw Error('layout');
    }
    for(const a of Object.keys(v.row.clips))for(const b of Object.keys(v.row.clips)){
     for(const id of meta.transitions[a][b])if(!v.row.clips[id])throw Error(id);
     paths++;
    }
    return [compare.flowState.combo,v.bound,paths,samples,Object.keys(meta.edges).length]
   })()`);
   assert(result[s][0]);
  }
 });
 await tab(base+'?version=QAF&weapon=dual&opponent=sword_shield_guard&policy=counter&at=contact',async({ev,wait})=>{
  await wait('window.stage?.versions');
  result.duel=await ev(`(async()=>{
    const r=[];
    for(const version of ['QAF','QAD','QAF']){
     document.querySelector('#ver').value=version;await stage.load();stage.seek(stage.sim.turns[0].wall);
     r.push([stage.actors.map(a=>a.url),stage.sim.turns.map(t=>t.outcome)])
    }
    return r
  })()`);
  assert(result.duel.at(-1)[0].every(x=>x.endsWith('_sqAF.glb')));
 });
 console.log(result);
 fs.writeFileSync(D+'playback.json',JSON.stringify(result,null,2));
}
main().catch(e=>{console.error(e);process.exitCode=1});
