const tab=require('../../cdp.cjs'),fs=require('fs'),assert=require('node:assert/strict');
const D='../../../../../.local/rebuild40/SingleQ/';
async function audit(){
 const rows=[];
 compare.play(false);
 for(const stem of ['dagger_wand_1h','dual','sword_shield_guard','sword_1h','axe_1h']){
  document.getElementById('weapon').value=stem;await compare.loadBanks();
  const v=compare.views[1],clips=v.row.clips;
  const cases=Object.keys(clips).filter(id=>clips[id].grip);
  cases.push('guard','block','parry','evade');
  const to=stem==='axe_1h'?'attack':'atk_rise';
  for(const from of cases){
   compare.select(from);compare.queueRole(to);
   const part=compare.flowState.parts.at(-1);
   if(!part.clip.combo)throw Error(stem+from);
   const clip=v.pack.animations.find(a=>a.name===part.id);
   const mixer=new THREE.AnimationMixer(v.root),action=mixer.clipAction(clip).play();
   action.setLoop(THREE.LoopOnce,1);action.clampWhenFinished=true;
   const hands=['Right','Left'].map((side,i)=>[v.root.getObjectByName(side+'Hand'),v.root.children.find(o=>o.name.startsWith('Tool'+(54+i)+'_')),i?1:-1]);
   const row={stem,from,to,swaps:part.clip.swaps,count:Math.round(240*clip.duration)+1,gripMM:0,armDeg:0,footMM:0,props:[],minY:99,toolBoxes:0};
   const prev=new Map(),bones=['RightHand','LeftHand','RightLowerArm','LeftLowerArm','LeftFoot','RightFoot'].map(n=>v.root.getObjectByName(n));
   for(let i=0;i<row.count;i++){
    mixer.setTime(Math.min(clip.duration-1e-7,i/240));v.root.updateMatrixWorld(true);
    const boxes=[],matrices=[];
    for(const [h,p,s] of hands){
     if(!p||!p.scale.x)continue;
     const center=h.localToWorld(new THREE.Vector3(s*.052,-.026,0));
     row.gripMM=Math.max(row.gripMM,center.distanceTo(p.getWorldPosition(new THREE.Vector3()))*1000);
     matrices.push([p.name,p.matrixWorld.toArray()]);boxes.push(p.geometry.boundingBox.clone().applyMatrix4(p.matrixWorld));
    }
    if(matrices.length===2)row.props.push(matrices);if(boxes.length===2&&boxes[0].intersectsBox(boxes[1]))row.toolBoxes++;
    for(const bone of bones){
     const before=prev.get(bone);
     if(bone.name.endsWith('Foot')){
      const p=bone.getWorldPosition(new THREE.Vector3());
      row.minY=Math.min(row.minY,p.y);
      if(before&&p.y<.11&&before.y<.11)row.footMM=Math.max(row.footMM,Math.hypot(p.x-before.x,p.z-before.z)*1000);
      prev.set(bone,p);
     }else{
      if(before)row.armDeg=Math.max(row.armDeg,bone.quaternion.angleTo(before)*180/Math.PI);
      prev.set(bone,bone.quaternion.clone());
     }
    }
   }
   mixer.stopAllAction();rows.push(row);
  }
 }
 return rows;
}
tab('http://127.0.0.1:19831/compare?view=linkV&weapon=dual&frame=0',async({ev,wait})=>{
 await wait('window.compare?.ready');
 const rows=await ev('('+audit.toString()+')()');
 fs.writeFileSync(D+'joins.json',JSON.stringify(rows,null,1));
 assert.equal(rows.length,61);
 console.log(rows.length,rows.reduce((a,r)=>a+r.count,0));
 for(const k of ['gripMM','armDeg','footMM','toolBoxes'])console.log(k,Math.max(...rows.map(r=>r[k])));
}).catch(e=>{console.error(e);process.exitCode=1});

