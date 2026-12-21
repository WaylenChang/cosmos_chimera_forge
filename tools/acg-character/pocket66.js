// Resolve the actual rendered support, after skinning and the walk fit.
function pocket66(v){
 const T=THREE,V=T.Vector3,leg=v.bones.get('RightUpperLeg'),found={};
 v.clone.traverseVisible(m=>{
  const n=m.userData.name||m.name;
  if(m.isSkinnedMesh&&m.geometry.drawRange.count&&['Hip pocket','Utility strap','Pocket flap','Clip','Pocket binding','Pocket bridge'].includes(n)){
   const i=m.skeleton.bones.indexOf(leg);
   if(i<0)throw Error(n+' leg');
   const inv=new T.Matrix4().multiplyMatrices(leg.matrixWorld,m.skeleton.boneInverses[i]).invert();
   const p=m.geometry.attributes.position,box=new T.Box3();
   for(let j=0;j<p.count;j++){
    const q=new V().fromBufferAttribute(p,j);
    m.boneTransform(j,q).applyMatrix4(m.matrixWorld).applyMatrix4(inv);
    box.expandByPoint(q);
   }
   found[n]=[...box.min.toArray(),...box.max.toArray()].map(x=>Math.round(x*10000)/10);
  }
 });
 return found;
}
