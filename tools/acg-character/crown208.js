 // A material column is free to turn around the chord joining its two
 // supports. Rotate the paired faces together, leaving both end columns fixed.
 function crown208(grid,cut,field,depth,passes,limit,sign,gauge){
  const w=57,p=grid[0],q=cut[0],v=new V(),d=new V();
  const axis=Array.from({length:w},()=>new V()),angle=new Float64Array(w);
  const radius=new Float64Array(w),force=new Float64Array(w);
  let length=0,target=0;
  for(let c=1;c<w;c++){
   length+=p[c].distanceTo(p[c-1]);
   target+=q[c].distanceTo(q[c-1]);
  }
  if(length>=.96*target)return false;
  const base=depth*w;
  for(let c=1;c<w-1;c++){
   axis[c].subVectors(grid[1][base+c],p[base+c]).normalize();
   radius[c]=v.subVectors(p[c],p[base+c]).cross(axis[c]).length();
  }
  const rotation=new THREE.Quaternion();
  const e=new V(),h=new V(),n=new V(),inside=new V(),t=new V(),offset=new V();
  function score(c){
   let cost=0;
   function faceLoss(f,i,j,k){
    const points=grid[f],u=field[f],g=gauge[f];
    e.subVectors(points[j],points[i]);h.subVectors(points[k],points[i]);
    n.crossVectors(e,h);
    const area=n.length();
    if(area<1e-12){cost+=10;return}
    n.divideScalar(area);
    offset.copy(u[i]).multiplyScalar(g[i]);
    t.copy(offset).addScaledVector(u[j],g[j]).addScaledVector(u[k],g[k]);
    const gap=sign[f]*n.dot(t)/(g[i]+g[j]+g[k]);
    e.sub(offset).addScaledVector(u[j],g[j]);h.sub(offset).addScaledVector(u[k],g[k]);
    const jacobian=inside.crossVectors(e,h).dot(n)/area;
    const compression=Math.max(0,.6-gap),fold=Math.max(0,.3-jacobian);
    cost+=(gap<.501?1:0)+(gap<.001?10:0)+(jacobian<.001?100:0)+.001*(compression*compression+fold*fold);
   }
   for(let f=0;f<2;f++)for(let row=0;row<depth;row++)for(let j=c-1;j<=c;j++){
    const i=row*w+j;
    faceLoss(f,i,i+1,i+w+1);
    faceLoss(f,i,i+w+1,i+w);
   }
   return cost;
  }
  function rotate(c,step){
   rotation.setFromAxisAngle(axis[c],step);
   for(let f=0;f<2;f++)for(let i=c;i<base;i+=w){
    grid[f][i].sub(p[base+c]).applyQuaternion(rotation).add(p[base+c]);
    field[f][i].applyQuaternion(rotation);
   }
  }
  for(let it=0;it<passes;it++){
   force.fill(0);
   for(let c=1;c<w;c++){
    d.subVectors(p[c],p[c-1]);
    const l=d.length(),ideal=q[c].distanceTo(q[c-1]);
    if(l<1e-10)continue;
    d.multiplyScalar((ideal-l)/l);
    force[c]+=v.subVectors(p[c],p[base+c]).cross(d).dot(axis[c]);
    force[c-1]-=v.subVectors(p[c-1],p[base+c-1]).cross(d).dot(axis[c-1]);
   }
   for(let c=1;c<w-1;c++){
    if(radius[c]<1e-6||axis[c].lengthSq()<.9)continue;
    const step=.36*force[c]/(radius[c]*radius[c]+.000004);
    const next=Math.max(-limit,Math.min(limit,angle[c]+Math.max(-.04,Math.min(.04,step))));
    let move=next-angle[c];
    if(Math.abs(move)<1e-6)continue;
    const prior=score(c);
    for(let trial=0;trial<4;trial++){
     rotate(c,move);
     if(score(c)<=prior+1e-10){ angle[c]+=move;break }
     rotate(c,-move);
     move*=.5;
    }
   }
  }
  return true;
 }

 function rim208(){
  copy185(saved206,draw154);
  copy185(lining206,dirs172);
  if(!crown208(draw154,rest,dirs172,1,16,.24,inward171,thickness172))return;
  const trial=strain201(resolve196(true));
  copy185(surface206,draw154);
  copy185(draw154,saved206);
  const first=strain201(0);
  if(!trial.hits&&trial.energy<first.energy&&trial.residual<=Math.max(.000081,first.residual)
     &&trial.peak.every((v,f)=>v<=first.peak[f]+1e-8&&trial.tension[f]<=first.tension[f]+1e-8)){
   copy185(draw154,surface206);
  }else copy185(dirs172,lining206);
 }
