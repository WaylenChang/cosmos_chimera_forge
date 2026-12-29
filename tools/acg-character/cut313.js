// Material axes are defined by the source pattern, never by the clip.
function cut313(part,ribbon){
 if(ribbon)return {give:0,fold:0,side:1};
 if(part==='Red skirt')return {give:.08,fold:.12,side:.52};
 if(part==='Over skirt')return {give:0,fold:.32,side:.9};
 if(part==='Apron')return {give:0,fold:.05,side:1};
 throw Error('Unknown skirt pattern '+part);
}
// Move each pair of wall vertices together so the gauge is invariant.
// Limit positive strain only. The two admissible edge vectors are balls
// in displacement space. Preserve the row centroid, not either free end.
function limit313(s,paired){
 const {world:x,lining:y,pattern:q,innerCut:b,width:w,n}=s;
 if(s.fabric.give)return;
 const V=THREE.Vector3,u=new V(),v=new V(),sum=new V(),d=new V();
 const steps=s.steps313??=Array.from({length:w},()=>new V());
 for(let r=0;r<n;r+=w){
  sum.setScalar(0);
  for(let j=1;j<w;j++){
   const i=r+j,a=q[i].distanceTo(q[i-1]),h=b[i].distanceTo(b[i-1]);
   u.subVectors(x[i],x[i-1]);
   if(paired)v.subVectors(y[i],y[i-1]);else v.copy(u);
   d.setScalar(0);
   for(let k=0;k<6;k++){
    if(u.length()>a){
     const z=a/u.length()-1;
     d.addScaledVector(u,z);v.addScaledVector(u,z);u.multiplyScalar(1+z);
    }
    if(!paired||v.length()<=h)break;
    const z=h/v.length()-1;
    d.addScaledVector(v,z);u.addScaledVector(v,z);v.multiplyScalar(1+z);
   }
   steps[j].addVectors(steps[j-1],d);
   sum.add(steps[j]);
  }
  sum.multiplyScalar(1/w);
  for(let j=0;j<w;j++){
   d.subVectors(steps[j],sum);
   x[r+j].add(d);
   if(paired)y[r+j].add(d);
  }
 }
}
// Distribute the correction up and down the warp before fitting the lining.
function balance313(s){
 if(s.fabric.give)return;
 const {width:w,n,world:x,length}=s,d=new THREE.Vector3();
 for(let pass=0;pass<12;pass++){
  limit313(s,false);
  for(let k=w;k<n;k++){
   const i=pass%2?k:n-1-k+w;
   const l=d.subVectors(x[i],x[i-w]).length();
   if(l<1e-10)continue;
   d.multiplyScalar((length[i]/l-1)*(i<2*w?1:.5));
   x[i].add(d);
   if(i>=2*w)x[i-w].sub(d);
  }
 }
 limit313(s,false);
}
// Flexible piping follows the attached surface without inheriting its scale.
function piping313(item){
 const {cut,t,p}=item,idx=t.geo.index.array,V=THREE.Vector3;
 const points=Array.from({length:p.count},(_,i)=>new V().fromBufferAttribute(cut,i));
 const edges=[],seen=new Set(),d=new V();
 for(let i=0;i<idx.length;i++){
  const a=idx[i],b=idx[i%3===2?i-2:i+1],key=Math.min(a,b)*p.count+Math.max(a,b);
  if(seen.has(key))continue;
  seen.add(key);
  edges.push([points[a],points[b],points[a].distanceTo(points[b])]);
 }
 return {points,fit(){
  for(let k=0;k<18;k++)for(let j=0;j<edges.length;j++){
   const [a,b,l]=edges[k%2?j:edges.length-1-j];
   const size=d.subVectors(b,a).length();
   if(size<=l||size<1e-10)continue;
   d.multiplyScalar(.5*(1-l/size));a.add(d);b.sub(d);
  }
 }};
}
