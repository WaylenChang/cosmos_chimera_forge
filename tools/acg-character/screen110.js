(()=>{
 window.freeze=true;
 const v=views[0],V=THREE.Vector3;
 const panels=v.fabric26.parts.filter(q=>q.binding);
 if(panels.length!==4)throw Error("Unexpected sleeve count");
 const a=new V(),b=new V(),u=new V(),w=new V();
 const rows=[];
 for(const [id,c] of asset.actualClips){
  v.mixer.stopAllAction();
  v.clip=c;v.id=id;
  const action=v.mixer.clipAction(c).setLoop(THREE.LoopOnce,1);
  action.clampWhenFinished=true;action.reset().play();
  if(!(c.duration>=0))throw Error(id);
  for(let j=0;j<4;j++){
   const t=c.duration*j/4;
   action.enabled=true;action.paused=false;v.mixer.setTime(clipTime(v,t));
   v.clone.updateMatrixWorld(true);window.fitFrame(v,t);v.clone.updateMatrixWorld(true);
   for(const q of panels){
    const m=q.mesh,p=m.geometry.attributes.position,rest=q.source.attributes.position;
    const point=(i,x)=>m.boneTransform(i,x.fromBufferAttribute(p,i)).applyMatrix4(m.matrixWorld);
    const ratios=[];
    let peak=0,at;
    for(let r=11;r<=40;r++)for(let col=14;col<=56;col++){
     const i=r*57+col;
     point(i,a);u.fromBufferAttribute(rest,i);
     for(const k of [1,57]){
      const length=u.distanceTo(w.fromBufferAttribute(rest,i-k));
      if(length<1e-6)continue;
      const ratio=a.distanceTo(point(i-k,b))/length;
      if(!Number.isFinite(ratio))throw Error(id);
      if(ratio>peak){peak=ratio;at=[r,col,k]}
      ratios.push(ratio);
     }
    }
    ratios.sort((x,y)=>x-y);
    const drop=point(626,a).y-point(2336,b).y;
    rows.push({id,name:c.name,j,t,mesh:m.name,drop,peak,at,p99:ratios[Math.floor(.99*ratios.length)]});
   }
  }
 }
 return {summary:{clips:asset.actualClips.size,rows:rows.length},rows};
})()
