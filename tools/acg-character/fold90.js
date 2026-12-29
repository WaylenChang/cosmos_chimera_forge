// Resolve the deep fold after the 89 crown solve, in world metres.
function fold90(silk,panels){
 const V=THREE.Vector3,S=smooth26,W=57,N=W*41,hem=40*W;
 const a=new V(),b=new V(),u=new V(),v=new V(),dir=new V();
 const start=36,end=52,count=end-start+1;
 const arc=new Float64Array(count),path=Array.from({length:count},()=>new V());
 // Both faces use the same material coordinate, including on sewn rows.
 const targets=Array.from({length:41},(_,r)=>{
  const lengths=new Float64Array(count);
  for(let i=1;i<count;i++){
   const k=r*W+start+i;
   lengths[i]=lengths[i-1];
   for(const q of silk){
    const p=q.source.attributes.position;
    lengths[i]+=.5*a.fromBufferAttribute(p,k).distanceTo(b.fromBufferAttribute(p,k-1));
   }
  }
  if(!(lengths[count-1]>0))throw Error('Degenerate sleeve pattern');
  return lengths.map(x=>x/lengths[count-1]);
 });
 const lining=Array.from({length:W},()=>new V());
 function turnLining(){
  const [left,right]=panels;
  for(let c=0;c<W;c++){
   const i=hem+c;
   a.subVectors(left.p[i-W],left.p[i]).normalize();
   b.subVectors(right.p[i-W],right.p[i]).normalize();
   dir.addVectors(a,b);
   const length=dir.length();
   // The inner stitch goes into the wedge, including under the facing.
   // Retain its thickness and fade out if the fold direction is undefined.
   const offset=lining[c].fromBufferAttribute(left.position,i+N).applyMatrix4(left.refs[i+N].m).sub(left.base[i]);
   const thickness=offset.length();
   if(length>.01){
    offset.lerp(dir.divideScalar(length).multiplyScalar(thickness),S(.01,.5,length));
    if(offset.lengthSq()>1e-14)offset.setLength(thickness);
   }
   offset.add(left.p[i]);
  }
 }
 function solve(){
  a.setScalar(0);b.setScalar(0);
  for(const {p} of panels){
   a.add(p[32*W+19]).sub(p[10*W+19]);
   b.add(p[25*W+26]).sub(p[25*W+21]);
  }
  // When the flare folds back, reserve lateral space for the returning
  // layer. Keep the vertical response and the two sides' relative motion.
  a.y=0;
  const span=a.length();
  a.divideScalar(Math.max(.001,span));
  const pressure=.028*S(.005,.03,span)*(1-S(0,.035,b.dot(a)));
  for(const {p} of panels){
   for(let r=11;r<=40;r++)for(let c=20;c<46;c++){
    const w=(1-S(28,46,c))*S(19,28,c)*S(10,21,r);
    p[r*W+c].addScaledVector(a,w*pressure);
   }
   // Distribute strain along the existing cross-section up to the
   // binding. Do not shorten the path to the chord between its ends.
   for(let r=0;r<=40;r++){
    const k=r*W+start;
    for(let i=0;i<count;i++){
     path[i].copy(p[k+i]);
     if(i)arc[i]=arc[i-1]+path[i].distanceTo(path[i-1]);
    }
    for(let i=1,j=1;i<count-1;i++){
     const target=arc[count-1]*targets[r][i];
     while(j<count-1&&arc[j]<target)j++;
     const t=(target-arc[j-1])/Math.max(1e-10,arc[j]-arc[j-1]);
     p[k+i].lerp(u.lerpVectors(path[j-1],path[j],t),.87*S(0,3,i));
    }
   }
  }
  turnLining();
 }
 function write({p,base,refs,position}){
  for(let r=0;r<=40;r++)for(let c=11;c<W;c++){
   const i=r*W+c;
   if(c>=52&&r!==40)continue;
   v.subVectors(p[i],base[i]);
   for(let k=i;k<2*N;k+=N){
    if(k>=N&&r===40){
     u.fromBufferAttribute(position,k).applyMatrix4(refs[k].m);
     u.subVectors(lining[c],u);
    }else u.copy(v);
    if(!u.lengthSq())continue;
    u.applyMatrix3(refs[k].inv);
    position.setXYZ(k,position.getX(k)+u.x,position.getY(k)+u.y,position.getZ(k)+u.z);
   }
  }
 }
 return ()=>{
  solve();
  for(const panel of panels)write(panel);
 };
}
