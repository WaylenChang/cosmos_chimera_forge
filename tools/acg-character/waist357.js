// The solver-local pose map expires after all cuts in this step.
const waistRows357=new WeakMap();
function frames357(pose,m,table,ids,weights,outer,bone){
 const sk=m.skeleton,api=cloth331,mem=api.memory.buffer;
 const count=sk.bones.length;
 if(!count||count>1024)throw Error('Waist skeleton capacity');
 const bones=new Float64Array(mem,api.data354(0),16*count);
 if(pose.activeSkeleton!==sk){
  for(let j=0;j<count;j++){
   bone.multiplyMatrices(sk.bones[j].matrixWorld,sk.boneInverses[j]).toArray(bones,16*j);
  }
  pose.activeSkeleton=sk;
 }
 const bind=new Float64Array(mem,api.data354(1),32);
 m.bindMatrix.toArray(bind);
 outer.multiplyMatrices(m.matrixWorld,m.bindMatrixInverse).toArray(bind,16);
 let rows=waistRows357.get(table);
 if(!rows){rows=Array.from(table.values());waistRows357.set(table,rows)}
 const input=new Float64Array(mem,api.data354(2),4096*8);
 const out=new Float64Array(mem,api.data354(3),4096*25);
 for(let start=0;start<rows.length;start+=4096){
  const n=Math.min(4096,rows.length-start);
  for(let i=0;i<n;i++){
   const k=rows[start+i].offset;
   for(let j=0;j<4;j++){
    input[8*i+j]=ids.array[k+j];input[8*i+j+4]=weights.array[k+j];
   }
  }
  if(!api.frames357(n,count))throw Error('Singular waist support');
  for(let i=0;i<n;i++){
   const q=rows[start+i];
   q.m.fromArray(out,25*i);q.inv.fromArray(out,25*i+16);
  }
  window.waistStats351.rows+=n;
 }
}
