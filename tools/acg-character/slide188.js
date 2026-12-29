 // Relax only excess yarn length. A sliding contact can move tangentially
 // even when full reprojection would push it off the current sheet.
 function slide188(){
  const edge=Array.from({length:41},()=>new V()),trial=edge.map(()=>new V());
  const projected=new V(),candidate=new V(),gradient=new V();
  for(let f=0;f<2;f++)for(let c=0;c<W;c++){
   const p=draw154[f],target=cut160[f][N-W+c];
   let gain=.35;
   for(let it=0;it<160;it++){
    let length=0;
    for(let i=c+W,r=1;i<N;i+=W,r++){
     const e=edge[r].subVectors(p[i],p[i-W]);
     length+=e.length();e.normalize();
    }
    const extra=length-target;
    if(extra<=(it===0?.000121:.000078))break;
    let norm=0;
    for(let r=1;r<40;r++){
     const i=c+r*W;
     const u=cut160[f][i]/target;
     candidate.lerpVectors(p[c],p[N-W+c],u).sub(p[i]);
     norm+=gradient.subVectors(edge[r+1],edge[r]).dot(candidate);
    }
    const step=Math.min(gain,.9*extra/Math.max(norm,1e-12));
    let next=0;
    trial[0].copy(p[c]);trial[40].copy(p[c+40*W]);
    for(let r=1;r<40;r++){
     const i=r*W+c,x=p[i];
     gradient.lerpVectors(p[c],p[N-W+c],cut160[f][i]/target).sub(x);
     candidate.copy(x).addScaledVector(gradient,step);
     projected.copy(candidate);clear(projected,f,i,.003);
     projected.sub(candidate);
     const dot=gradient.dot(projected);
     if(dot<0)candidate.addScaledVector(projected,-step*dot/projected.lengthSq());
     trial[r].copy(candidate);
    }
    for(let r=1;r<=40;r++)next+=trial[r].distanceTo(trial[r-1]);
    if(next<length&&next>=target-.000075){
     for(let r=1;r<40;r++)p[r*W+c].copy(trial[r]);
     gain=Math.min(.35,gain*1.2);
    }else if((gain=Math.min(step,gain)*.5)<1e-9)break;
   }
  }
 }
