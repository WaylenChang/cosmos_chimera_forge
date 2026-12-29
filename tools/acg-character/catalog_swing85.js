(()=>{
 window.freeze=true;
 const v=views[0],s=v.fabric26.swing85;
 const groups=[...s.groups.values()];
 const elements=[...groups,...groups.filter(g=>g.tail).map(g=>g.tail),...s.hairNodes];
 if(groups.length!==16||elements.length!==29||s.pieces.length!==103)throw Error('Inventory changed '+elements.length);
 const rows=[];
 s.restore();
 for(const [id,c] of asset.actualClips){
  v.mixer.stopAllAction();v.clip=c;v.id=id;
  const action=v.mixer.clipAction(c).setLoop(THREE.LoopOnce,1);
  action.clampWhenFinished=true;action.reset().play();
  const count=Math.ceil(30*c.duration);
  if(!(count>0))throw Error(id);
  const dt=c.duration/count;
  let speed=0,travel=0;
  for(let i=0;i<=count;i++){
   v.mixer.setTime(clipTime(v,i*dt));v.clone.updateMatrixWorld(true);
   s.advance(i?dt:-1);
   for(const a of elements){
    const b=a.bob;
    speed=Math.max(speed,b.v.length());
    travel=Math.max(travel,b.x.length());
    if(!Number.isFinite(speed+travel+b.force.length()+b.velocity.length())||a.q&&Math.abs(a.q.length()-1)>1e-6)
     throw Error(id+' at '+i);
   }
  }
  rows.push({id,frames:count+1,speed,travel});
 }
 return {summary:{clips:rows.length,frames:rows.reduce((n,r)=>n+r.frames,0),groups:groups.map(a=>a.key),elements:elements.length,meshes:s.pieces.length},rows};
})()
