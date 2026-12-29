 const contact185=rest.map(face=>face.map(()=>new V()));
 const seed185=rest.map(face=>face.map(()=>new V()));
 const best185=rest.map(face=>face.map(()=>new V()));
 const field185=rest.map(face=>face.map(()=>new V()));
 let barrier185=0;
 function copy185(out,input){
  for(let f=0;f<2;f++)for(let i=0;i<N;i++)out[f][i].copy(input[f][i]);
 }
 // Skin and lining must remain outside the interior of the moving limb.
 // Long edges can cross the limb while both vertices are clear.
 function evaluate185(){
  const radial=new V(),mid=new V();
  let penetration=0,residual=0;
  function sample(p){
   for(const {origin,axis,inv,i} of segments){
    radial.subVectors(p,origin);
    const t=Math.min(1,Math.max(0,radial.dot(axis)*inv));
    radial.addScaledVector(axis,-t);
    const target=i?.027:.021;
    if(radial.lengthSq()<target*target)penetration=Math.max(penetration,target-radial.length());
   }
  }
  function edge(p,q){
   if(p.distanceToSquared(q)>.000225)sample(mid.lerpVectors(p,q,.5));
  }
  for(let f=0;f<2;f++){
   const p=draw154[f],inner=contact185[f];
   for(let i=0;i<N;i++)inner[i].copy(p[i]).addScaledVector(dirs172[f][i],thickness172[f][i]);
   for(let c=0;c<W;c++){
    let length=0;
    for(let i=c+W;i<N;i+=W)length+=p[i].distanceTo(p[i-W]);
    residual=Math.max(residual,Math.abs(length-cut160[f][N-W+c]));
   }
   for(const face of [p,inner])for(let i=0;i<N;i++){
    const v=face[i];
    sample(v);
    if(i>=W)edge(v,face[i-W]);
    if(i%W)edge(v,face[i-1]);
    if(i>=W&&i%W)edge(v,face[i-W-1]);
   }
  }
  return {penetration,residual};
 }
 function route185(){
  copy185(seed185,draw154);
  function solve(){
   routed162=false;
   SOLVE
  }
  barrier185=0;
  solve();
  const initial=evaluate185();
  if(initial.penetration<1e-6)return;
  copy185(best185,draw154);copy185(field185,dirs172);
  copy185(draw154,seed185);barrier185=.85;
  solve();
  const trial=evaluate185();
  barrier185=0;
  if(trial.penetration>=initial.penetration||trial.residual>Math.max(.000121,initial.residual)){
   copy185(draw154,best185);copy185(dirs172,field185);
  }
 }
