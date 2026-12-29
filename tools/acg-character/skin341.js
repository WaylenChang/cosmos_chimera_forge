// Release 326 already computes these exact double-precision matrices for
// pressure correction. Their lifetime is one skinning pass, including remounts.
function skin341(mesh,bones){
 const {position,skinWeight,skinIndex}=mesh.geometry.attributes;
 if(window.baseline329||mesh.boneTransform!==THREE.SkinnedMesh.prototype.boneTransform||
    skinWeight.itemSize!==4||skinIndex.itemSize!==4||skinIndex.isInterleavedBufferAttribute||
    skinWeight.isInterleavedBufferAttribute||skinWeight.normalized||skinIndex.normalized)
  return (i,v)=>mesh.boneTransform(i,v.fromBufferAttribute(position,i));
 const source=new THREE.Vector3(),term=new THREE.Vector3();
 const ids=skinIndex.array,weights=skinWeight.array;
 return (i,v)=>{
  source.fromBufferAttribute(position,i).applyMatrix4(mesh.bindMatrix);
  v.set(0,0,0);
  for(let j=i*4;j<i*4+4;j++){
   const weight=weights[j];
   if(weight!==0)v.addScaledVector(term.copy(source).applyMatrix4(bones[ids[j]]),weight);
  }
  return v.applyMatrix4(mesh.bindMatrixInverse);
 };
}
