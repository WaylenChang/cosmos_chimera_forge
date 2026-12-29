 // Slide material along the bent support, distributing local compression
 // according to the sewn cut. Both edges and both seams stay fixed.
 const arc269=new Float64Array(W),cut269=new Float64Array(W);
 const scratch269=Array.from({length:W},()=>new V());
 function redistribute269(){
  for(let f=0;f<2;f++)for(let r=1;r<40;r++){
   const p=draw154[f],q=rest[f],row=r*W;
   let deficit=0;
   for(let c=1;c<W;c++){
    const i=row+c;
    const length=p[i].distanceTo(p[i-1]),pitch=q[i].distanceTo(q[i-1]);
    arc269[c]=arc269[c-1]+length;
    cut269[c]=cut269[c-1]+pitch;
    deficit+=Math.abs(length-pitch);
   }
   const size=arc269[W-1],target=cut269[W-1];
   if(size<1e-9||target<1e-9)continue;
   // Uniform affine stretch alone induces no sliding.
   const excess=(deficit-Math.abs(size-target))/target;
   const gain=.6*smooth26(.04,.25,excess);
   if(gain<=0)continue;
   let j=1;
   for(let c=1;c<W-1;c++){
    const s=arc269[c]+gain*(size*cut269[c]/target-arc269[c]);
    while(j<W-1&&arc269[j]<s)j++;
    const t=(s-arc269[j-1])/Math.max(1e-12,arc269[j]-arc269[j-1]);
    scratch269[c].lerpVectors(p[row+j-1],p[row+j],t);
   }
   for(let c=1;c<W-1;c++)p[row+c].copy(scratch269[c]);
  }
 }
