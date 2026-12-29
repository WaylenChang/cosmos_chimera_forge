(()=>{
 window.freeze=true;
 const v=views[0],summary={};
 const [id,c]=[...asset.actualClips].find(([,clip])=>clip.name==='chr_run');
 v.mixer.stopAllAction();v.clip=c;v.id=id;
 const action=v.mixer.clipAction(c).setLoop(THREE.LoopOnce,1);
 action.clampWhenFinished=true;action.reset().play();
 for(let i=0;i<=16;i++){
  const t=c.duration*i/16;
  action.enabled=true;action.paused=false;v.mixer.setTime(clipTime(v,t));
  v.clone.updateMatrixWorld(true);window.fitFrame(v,t);v.clone.updateMatrixWorld(true);
  function record(key,b){
   const out=summary[key]??=[0,0,0,0,0];
   [b.actorV,b.localV,b.actorA,b.localA,b.x].forEach((p,j)=>out[j]=Math.max(out[j],p.length()));
  }
  for(const h of v.cloth86.sides)for(const key of ['elbow','wrist','pleat','outer'])record(h.side+key,h[key]);
  for(const a of v.fabric26.swing85.groups.values())if(a.key.startsWith('bow')){
   record(a.key,a.bob);record(a.key+'Tail',a.tail.bob);
  }
 }
 if(!summary.bow2Tail||!summary.bow3Tail||Object.values(summary).some(row=>row.some(x=>!(x>0&&Number.isFinite(x)))))throw Error(JSON.stringify(summary));
 return {summary};
})()
