 // Row-by-row geodesic projection. Each warp link is a sphere about
 // its supported neighbour. Only tangent motion can respond to weft load.
 function weft289(p,rest,w,passes){
  const v=new V(),axis=new V(),force=new V(),step=new V();
  const pitch=new Float64Array(w),length=new Float64Array(w);
  for(let first=w;first<p.length;first+=w){
   for(let c=0;c<w;c++){
    const i=first+c;
    pitch[c]=rest[i].distanceTo(rest[i-w]);
    if(c)length[c]=rest[i].distanceTo(rest[i-1]);
   }
   for(let it=0;it<passes;it++){
    let peak=0;
    for(let k=0;k<w;k++){
     const c=it%2?w-1-k:k,i=first+c;
     if(pitch[c]<1e-8)continue;
     const x=p[i],origin=p[i-w];
     axis.subVectors(x,origin).normalize();
     force.setScalar(0);
     for(let j=c-1;j<=c+1;j+=2){
      if(j<0||j>=w)continue;
      const distance=v.subVectors(p[first+j],x).length();
      if(distance<1e-9)continue;
      const error=distance-length[Math.max(c,j)];
      // Preserve compression wrinkles while resisting extension.
      force.addScaledVector(v,error*(error>0?1:.2)/distance);
     }
     force.addScaledVector(axis,-force.dot(axis));
     peak=Math.max(peak,force.lengthSq());
     step.copy(force).multiplyScalar(c===0||c===w-1?.72:.48);
     if(step.lengthSq()>pitch[c]*pitch[c]*.09)step.setLength(.3*pitch[c]);
     x.sub(origin).add(step).setLength(pitch[c]).add(origin);
    }
    if(peak<1e-12)break;
   }
  }
 }
