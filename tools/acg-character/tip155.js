 // Balance the tapered tip between its mouth and lower seam. Neither
 // sloping edge on its own is the hanging axis of the fabric.
 const axis155=new V(),pivot155=new V(),offset155=new V(),mid155=new V();
 const tilt155=new V();
 function tip155(dt,reset){
  const [front,back]=draw154,tip=front[N-1];
  const speed=sheets[0][R][C].v.length();
  const settle=1-smooth26(.06,.65,speed);

  axis155.setScalar(0);
  for(const h of [.08,.11,.14]){
   for(const step of [1,W]){
    let a=tip;
    for(let k=1;k<=32;k++){
     const i=N-1-step*k;
     const b=mid155.lerpVectors(front[i],back[i],.5);
     if(b.y>=tip.y+h){
      axis155.add(offset155.lerpVectors(a,b,(tip.y+h-a.y)/(b.y-a.y)).sub(tip));
      break;
     }
     a=pivot155.copy(b);
    }
   }
  }

  const angle=axis155.y<.6?0:Math.min(.22,Math.atan2(Math.hypot(axis155.x,axis155.z),axis155.y))*settle;
  axis155.set(-axis155.z,0,axis155.x).setLength(angle);
  // Filter the change of direction, leaving impact velocity in the live solver.
  tilt155.lerp(axis155,reset?1:-Math.expm1(-dt/.11));
  if(tilt155.lengthSq()<1e-10)return;
  axis155.copy(tilt155).normalize();
  surface154(true);
 }
 function roll155(c){
   const [front,back]=draw154;
   const anchor=29*W+c;
   pivot155.lerpVectors(front[anchor],back[anchor],.5);
   const roll=tilt155.length()*smooth26(30,48,c);
   for(let r=24;r<=40;r++){
    const i=r*W+c,t=roll*smooth26(23,34,r);
    for(const face of draw154)face[i].sub(pivot155).applyAxisAngle(axis155,t).add(pivot155);
   }
  }
