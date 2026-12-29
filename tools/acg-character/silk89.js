// Local bend constraints for the raised sleeve. Work on the current
// skinned surface. Never feed these corrections back into support history.
function sleeveBend89(silk){
 const V=THREE.Vector3,M=THREE.Matrix4,S=smooth26,W=57,N=41*W;
 const vectors=()=>Array.from({length:N},()=>new V());
 const work=vectors(),axis=new V(),span=new V(),tmp=new V(),d=new V();
 const nodes=[];
 for(let r=0;r<=40;r++)for(let c=11;c<52;c++){
  const top=1-S(5,13,r),low=S(7,16,r),hem=1-S(36,40,r);
  // Give the elbow room to turn. In the flared cut favor the grain
  // down the panel so unequal crosswise edge lengths are retained.
  const weight=top*S(17,26,c)*(1-S(41,52,c))+low*hem*S(10,16,c)*(1-S(29,36,c));
  const fan=(S(27,41,c)-.5)*S(12,27,c)*(1-S(41,52,c))*(1-S(5,11,r));
  if(weight||fan)nodes.push({i:r*W+c,weight,along:(.34+.5*low)*S(0,4,r)*hem,fan});
 }
 const panels=silk.map(({mesh,geo})=>{
  const {position,skinIndex,skinWeight}=geo.attributes;
  // Cache by the complete blend, including the lining's own influences.
  const table=new Map(),refs=[];
  for(let i=0;i<2*N;i++){
   const ids=[],weights=[];
   for(let j=4*i;j<4*i+4;j++)if(skinWeight.array[j]){
    ids.push(skinIndex.array[j]);weights.push(skinWeight.array[j]);
   }
   const key=ids.join(',')+'/'+weights.join(',');
   if(!table.has(key))table.set(key,{ids,weights,m:new M(),inv:new THREE.Matrix3()});
   refs.push(table.get(key));
  }
  const outer=new M(),bone=new M(),p=vectors(),base=vectors();
  function read(){
   outer.multiplyMatrices(mesh.matrixWorld,mesh.bindMatrixInverse);
   for(const {ids,weights,m,inv} of table.values()){
    m.elements.fill(0);
    ids.forEach((id,j)=>{
     bone.multiplyMatrices(mesh.skeleton.bones[id].matrixWorld,mesh.skeleton.boneInverses[id]);
     for(let k=0;k<16;k++)m.elements[k]+=weights[j]*bone.elements[k];
    });
    m.premultiply(outer).multiply(mesh.bindMatrix);
    inv.setFromMatrix4(m);
    if(Math.abs(inv.determinant())<1e-9)throw Error('Singular sleeve blend');
    inv.invert();
   }
   for(let i=0;i<N;i++){
    p[i].fromBufferAttribute(position,i).applyMatrix4(refs[i].m);
    base[i].copy(p[i]);
   }
   // Paired bending and recovery passes reduce local kinks without
   // repeatedly relaxing the whole cloth toward a smaller surface.
   for(let pass=0;pass<8;pass++){
    const gain=pass%2?-.32:.83;
    for(const {i,weight,along} of nodes){
     const v=work[i].lerpVectors(p[i-1],p[i+1],.5);
     if(along)v.lerp(tmp.lerpVectors(p[i-W],p[i+W],.5),along);
     v.sub(p[i]).multiplyScalar(weight*gain);
    }
    for(const {i} of nodes)p[i].add(work[i]);
   }
  }
  function write(){
   for(const {i,fan} of nodes){
    d.subVectors(p[i],base[i]).addScaledVector(axis,fan);
    for(let k=i;k<2*N;k+=N){
     tmp.copy(d).applyMatrix3(refs[k].inv);
     position.setXYZ(k,position.getX(k)+tmp.x,position.getY(k)+tmp.y,position.getZ(k)+tmp.z);
    }
   }
  }
  return {read,write,p};
 });
 return ()=>{
  axis.setScalar(0);span.setScalar(0);
  for(const panel of panels){
   panel.read();
   const p=panel.p;
   axis.add(p[10*W+44]).sub(p[10*W+24]);
   span.add(p[41]).sub(p[27]);
  }
  // Both sides share the sewn crown. Open its returning fold along
  // the direction of the wider ring below, only while compressed.
  const length=axis.length();
  axis.divideScalar(Math.max(length,.005));
  axis.multiplyScalar(.027*S(.005,.03,length)*(1-S(.006,.042,.5*span.dot(axis))));
  for(const panel of panels)panel.write();
 };
}
