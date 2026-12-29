 // Distribute bending by rest distance. Short sections must not inherit
 // a kink just because a neighbouring cut segment is longer.
 const smoothers=[];
 for(const [f,face] of faces.entries()){
  const cut=rest[f];
  for(let r=1;r<H;r++)for(let c=0;c<W;c++){
   const i=r*W+c;
   const row=r<H-1,across=c>0&&c<W-1;
   const ratio=d=>{
    const left=cut[i].distanceTo(cut[i-d]),right=cut[i].distanceTo(cut[i+d]);
    return left/Math.max(1e-9,left+right);
   };
   smoothers.push({pt:face[i],a:row?face[i-W]:face[i],b:row?face[i+W]:face[i],
    l:across?face[i-1]:face[i],h:across?face[i+1]:face[i],
    u:row?ratio(W):0,v:across?ratio(1):0,change:new V()});
  }
 }
 function soften160(){
  for(const q of smoothers){
   q.change.lerpVectors(q.a,q.b,q.u).sub(q.pt).multiplyScalar(.30);
   q.change.addScaledVector(step.lerpVectors(q.l,q.h,q.v).sub(q.pt),.52);
  }
  for(const q of smoothers)q.pt.add(q.change);
 }
