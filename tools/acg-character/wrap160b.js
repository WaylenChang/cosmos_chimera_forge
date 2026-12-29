 // The short sleeve wraps the upper arm. Split each closed loop into
 // two arcs over the support and two tangents to the moving lower seam.
 // This avoids forcing a long path around the wrong side of the arm.
 const cut160=rest.map(face=>{
  const arc=new Float64Array(N);
  for(let i=W;i<N;i++)arc[i]=arc[i-W]+face[i].distanceTo(face[i-W]);
  return arc;
 });
 const high160=new V(),axis160=new V(),cross160=new V(),base160=new V();
 const p160=new V(),low160=new V(),tip160=new V(),root160=new V();
 function wrap160(){
  const sign=side==='Left'?1:-1;
  const L=joints[0].at.distanceTo(joints[1].at);
  for(let c=0;c<32;c++){
   const end=40*W+c,blend=1-smooth26(15,29,c);
   root160.lerpVectors(draw154[0][c],draw154[1][c],.5);
   const station=Math.max(.006,L+(c-36)*.0046);
   base160.copy(joints[0].at).addScaledVector(along,station);
   const radius=.051+.014*(1-smooth26(0,.55,station/L));
   // Use projected load and preserve the sewn bearing near vertical.
   high160.crossVectors(across,along);
   high160.addScaledVector(along,-high160.dot(along)).normalize();
   low160.lerpVectors(draw154[0][end],draw154[1][end],.5).sub(base160);
   const axial=low160.dot(along);
   low160.addScaledVector(along,-axial);
   const reach=low160.length();
   if(reach>.00001){
    low160.divideScalar(-reach);
    const turn=Math.atan2(cross160.crossVectors(high160,low160).dot(along),high160.dot(low160));
    high160.applyAxisAngle(along,Math.max(-1.25,Math.min(1.25,turn))*smooth26(.01,.05,reach)*(1-smooth26(9,27,c)));
   }
   cross160.crossVectors(along,high160).normalize();
   const length=.5*(cut160[0][end]+cut160[1][end]);
   let lo=0,hi=1.52;
   // Arc to tangency plus the straight fall to the sewn tip.
   for(let i=0;i<16;i++){
    const m=(lo+hi)*.5;
    if(radius*(Math.PI-m+Math.tan(m))<length)lo=m;else hi=m;
   }
   const angle=Math.PI-lo;
   tip160.copy(base160).addScaledVector(high160,-radius/Math.cos(lo));
   for(let f=0;f<2;f++){
    const face=draw154[f];
    const orient=sign*Math.sign(rest[f][20*W+c].z);
    for(let r=0,i=c;r<=40;r++,i+=W){
     const s=cut160[f][i]*length/cut160[f][end];
     const theta=Math.min(s/radius,angle);
     p160.copy(base160).addScaledVector(high160,radius*Math.cos(theta)).addScaledVector(cross160,orient*radius*Math.sin(theta));
     if(s>radius*angle)p160.lerp(tip160,(s-radius*angle)/(length-radius*angle));
     face[i].lerp(p160,blend);
    }
   }
  }
 }
