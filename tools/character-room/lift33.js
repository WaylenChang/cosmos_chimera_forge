// Synthetic symmetric lift on a held idle pose, for comparing fabric at
// exactly the same joint matrices during lift, descent and settling.
window.lift33=(fps,render)=>{
 const v=views[0],V=THREE.Vector3,M=THREE.Matrix4;
 const pose=window.idle33;
 const shots=[],ledger=[];
 const skin=v.meshes.find(e=>e.mesh.userData.fittingOnlyLayer==='body').mesh.skeleton;
 const arms=['Left','Right'].map((key,i)=>{
  const bone=skin.bones.find(b=>b.name===key+'UpperArm');
  return {key,bone,side:i?-1:1};
 });
 const axis=new V(0,0,1),Q=THREE.Quaternion;
 pose(0);
 const base=arms.map(({bone})=>bone.quaternion.clone());
 for(let i=0;i<=3*fps;i++){
  const t=i/fps,f=Math.min(1,Math.max(0,Math.min(t-.25,2.4-t)/.9));
  const angle=1.32*(1-Math.cos(Math.PI*f))*.5;
  for(const [j,{bone,side}] of arms.entries()){
   const parent=bone.parent.getWorldQuaternion(new Q());
   bone.quaternion.copy(parent.clone().invert()).multiply(new Q().setFromAxisAngle(axis,side*angle)).multiply(parent).multiply(base[j]);
  }
  v.clone.updateMatrixWorld(true);
  window.fitFrame(v,t);v.clone.updateMatrixWorld(true);
  const row=[t,angle];
  for(const {key} of arms){
   const q=v.fabric26.parts.find(q=>q.key===key&&q.mesh.userData.name.startsWith('Draped silk'));
   const p=q.geo.attributes.position,d=q.source.morphAttributes.position[0],tip=new V(),mid=new V();
   let count=0,n=0;
   for(let h=0;h<p.count;h++){
    if(d.getX(h)>.345){tip.add(new V().fromBufferAttribute(p,h));count++}
    if(Math.abs(d.getX(h)-.18)<.009){mid.add(new V().fromBufferAttribute(p,h));n++}
   }
   for(const point of [tip.divideScalar(count),mid.divideScalar(n)])row.push(...point.applyMatrix4(q.upper()).toArray());
  }
  if(!row.every(Number.isFinite))throw Error('Missing sleeve sample');
  ledger.push(row);
  if(render)shots.push(window.shot33('lift'));
 }
 return {shots,ledger};
};
