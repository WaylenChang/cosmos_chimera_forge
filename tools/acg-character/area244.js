 // Reject a gain in seam length that increases the panel's area error.
 const cross244=new V(),edge244=new V(),other244=new V();
 function area244(p,start=0,end=40){
  let area=0;
  for(let r=start;r<end;r++)for(let c=0;c<W-1;c++){
   const i=r*W+c;
   const d=edge244.subVectors(p[i+W+1],p[i]);
   area+=cross244.crossVectors(d,other244.subVectors(p[i+1],p[i])).length();
   area+=cross244.crossVectors(d,other244.subVectors(p[i+W],p[i])).length();
  }
  return area*.5;
 }
 const cut244=rest.map(p=>area244(p));
