 // The radial driver and skinning can disagree about the local normal.
 // Intersect the sphere of available warp length with the tangent half-space.
 function tangent318(s){
  const {world:x,width:w,n,length,gap}=s;
  const dir=new V(),tangent=new V(),shift=new V();
  for(let c=0;c<w;c++){
   shift.setScalar(0);
   for(let i=w+c;i<n;i+=w){
    const p=x[i],root=x[i-w],pitch=length[i];
    if(pitch<1e-8)continue;
    dir.subVectors(p,root).add(shift).setLength(pitch);
    shift.copy(p).negate();
    p.copy(root).add(dir);
    const contact=thigh.nearest303(p,.045);
    if(contact&&contact.depth+gap[i]>0){
     const normal=contact.normal,dot=dir.dot(normal);
     const reach=Math.min(pitch,dot+contact.depth+gap[i]);
     tangent.copy(dir).addScaledVector(normal,-dot);
     if(tangent.lengthSq()>1e-16){
      tangent.setLength(Math.sqrt(Math.max(0,pitch*pitch-reach*reach)));
      p.copy(root).add(tangent).addScaledVector(normal,reach);
     }
    }
    shift.add(p);
   }
  }
 }
