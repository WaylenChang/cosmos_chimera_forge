// Redistribute excess cross-grain strain on the moving, skinned curve.
// Keep the wrist, facing and vertical response intact. Apply one common
// correction to the shell and its lining through their own skin blends.
function freeHem113(silk,panels){
 const W=57,N=W*41,lo=14,hi=52,V=THREE.Vector3;
 const a=new V(),b=new V(),delta=new V(),local=new V();
 const arc=new Float64Array(W);
 const cut=silk.map(q=>{
  const rest=q.source.attributes.position,dist=new Float64Array(N);
  for(let r=11;r<=40;r++)for(let c=lo+1;c<=hi;c++){
   const i=r*W+c;
   dist[i]=dist[i-1]+a.fromBufferAttribute(rest,i).distanceTo(b.fromBufferAttribute(rest,i-1));
  }
  return dist;
 });
 // A single material map on the stitched bottom keeps the faces closed.
 for(let i=40*W;i<N;i++)cut[0][i]=cut[1][i]=.5*(cut[0][i]+cut[1][i]);
 return ()=>{
  for(const [f,panel] of panels.entries()){
   panel.read();
   const {base,refs,position}=panel;
   for(let r=11;r<=40;r++){
    const start=r*W;
    for(let c=lo+1;c<=hi;c++)arc[c]=arc[c-1]+base[start+c].distanceTo(base[start+c-1]);
    const scale=arc[hi]/cut[f][start+hi];
    const mix=.55*smooth26(10,20,r);
    for(let c=lo+1,k=lo+1;c<hi;c++){
     const i=start+c,goal=cut[f][i]*scale;
     while(k<hi&&arc[k]<goal)k++;
     const t=(goal-arc[k-1])/Math.max(1e-10,arc[k]-arc[k-1]);
     delta.lerpVectors(base[start+k-1],base[start+k],t).sub(base[i]);
     delta.y=0;
     delta.multiplyScalar(mix).clampLength(0,.012);
     for(const j of [i,i+N]){
      local.copy(delta).applyMatrix3(refs[j].inv);
      position.setXYZ(j,position.getX(j)+local.x,position.getY(j)+local.y,position.getZ(j)+local.z);
     }
    }
   }
  }
 };
}
