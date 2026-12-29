 // Resolve compression at the sewn crown in a common sliding mode.
 // Material can slip towards the cuff while the upper arm stays fixed.
 const slip170=new V(),normal170=new V();
 function width170(face,r){
  let sum=0;
  for(let i=r*W+1;i<(r+1)*W;i++)sum+=face[i].distanceTo(face[i-1]);
  return sum;
 }
 const widths170=rest.map(face=>Array.from({length:12},(_,r)=>width170(face,r)));
 function compression170(){
  let compression=0,opposed=0;
  for(let f=0;f<2;f++){
   const face=draw154[f],target=widths170[f];
   compression+=.5*(.955*target[0]-width170(face,0));
   for(let r=1;r<12;r++)opposed+=Math.max(0,width170(face,r)-target[r])/22;
  }
  const strain=compression-opposed;
  if(strain<=0)return;
  normal170.addVectors(fore,along).normalize();
  slip170.copy(fore).addScaledVector(normal170,.5);
  const step=Math.min(.008,.16*strain);
  for(let c=W-11;c<W;c++){
   const weight=step*(1-smooth26(0,11,W-1-c));
   for(let i=c;i<N;i+=W){
    const impulse=weight*(1-.4*smooth26(9,40,Math.floor(i/W)));
    for(const face of draw154)face[i].addScaledVector(slip170,impulse);
   }
  }
 }
