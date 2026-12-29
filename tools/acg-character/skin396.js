function skinBatch396(api){
 const mem=api.memory.buffer,cap=262144;
 const src=new Float32Array(mem,api.stream396(0),3*cap);
 const weights=new Float32Array(mem,api.stream396(1),4*cap);
 const joints=new Uint32Array(mem,api.stream396(2),4*cap);
 const samples=new Uint32Array(mem,api.stream396(3),cap);
 const transforms=new Float64Array(mem,api.stream396(4),16*1027);
 const result=new Float64Array(mem,api.stream396(5),3*cap);
 const stats=window.skinStats396={arm:0,leg:0,skirt:0,reuse:0,fallback:0};
 let body,pose;
 return function batch(m,bones,ids,dst,role){
  if(window.baseline329)return false;
  const {position:p,skinWeight:w,skinIndex:s}=m.geometry.attributes;
  const n=p.count,count=ids?ids.length:n;
  if(m.boneTransform!==THREE.SkinnedMesh.prototype.boneTransform||
    !w||!s||n>cap||count>cap||bones.length>1024||
    p.itemSize!==3||w.itemSize!==4||s.itemSize!==4||w.count!==n||s.count!==n||
    p.normalized||w.normalized||s.normalized||p.isInterleavedBufferAttribute||
    w.isInterleavedBufferAttribute||s.isInterleavedBufferAttribute||
    !(p.array instanceof Float32Array)||!(w.array instanceof Float32Array)||
    !(s.array instanceof Uint16Array||s.array instanceof Uint8Array||s.array instanceof Uint32Array)){
   stats.fallback++;return false;
  }
  if(dst.length!==3*count)throw Error('Unexpected current skin output length');
  // Each pose owns a fresh array of matrices. Do not reuse a body position
  // between the arm submission and the later knee / torso update.
  src.set(p.array);
  const offset=role==='skirt'&&n<=32768?cap-32768:0;
  const resident=offset?null:body;
  if(resident&&resident.w===w&&resident.s===s&&resident.wa===w.array&&resident.sa===s.array&&
     resident.wv===w.version&&resident.sv===s.version&&resident.n===n)stats.reuse++;
  else{
   weights.set(w.array,4*offset);joints.set(s.array,4*offset);
   if(!offset||body?.n>offset)body=offset?null:{w,s,wa:w.array,sa:s.array,wv:w.version,sv:s.version,n};
  }
  m.bindMatrix.toArray(transforms);
  m.bindMatrixInverse.toArray(transforms,16);
  m.matrixWorld.toArray(transforms,32);
  if(pose!==bones){
   for(let i=0;i<bones.length;i++)bones[i].toArray(transforms,48+16*i);
   pose=bones;
  }
  if(ids)samples.set(ids);
  api.skin396(n,count,bones.length,+!!ids,offset);
  dst.set(result.subarray(0,3*count));
  stats[role]+=count;
  return true;
 };
}
