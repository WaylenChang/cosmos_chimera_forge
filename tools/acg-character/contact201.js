 // Compare sticking and sliding contact on the same material state.
 // Release only under transverse tension. Compression alone can form folds.
 let slip201=0;
 const start201=rest.map(face=>face.map(()=>new V()));
 const stuck201=rest.map(face=>face.map(()=>new V()));
 const normal201=rest.map(face=>face.map(()=>new V()));
 const widths201=rest.map(face=>Array.from({length:41},(_,r)=>{
  let length=0;
  for(let i=r*W+1;i<(r+1)*W;i++)length+=face[i].distanceTo(face[i-1]);
  return length;
 }));
 function strain201(hits){
  let load=0,energy=0,peak=0;
  for(let f=0;f<2;f++){
   const p=draw154[f],q=rest[f];
   for(let r=0;r<=40;r++){
    let length=0;
    for(let i=r*W+1;i<(r+1)*W;i++){
     const l=p[i].distanceTo(p[i-1]),d=q[i].distanceTo(q[i-1]);
     length+=l;
     energy+=(l-d)*(l-d);
    }
    const excess=length-widths201[f][r];
    load=Math.max(load,excess/widths201[f][r]);
    peak=Math.max(peak,Math.abs(excess));
    energy+=excess*excess/(W-1);
   }
  }
  return {load,energy,peak,hits,residual:evaluate185().residual};
 }
 function contact201(){
  copy185(start201,draw154);
  slip201=0;
  route185();
  const stick=strain201(resolve196());
  if(!stick.hits&&stick.load<.04)return;
  copy185(stuck201,draw154);
  copy185(normal201,dirs172);
  copy185(draw154,start201);
  slip201=1;
  route185();
  const slide=strain201(resolve196());
  slip201=0;
  const improves=slide.hits<stick.hits||
   (slide.hits===stick.hits&&slide.energy<stick.energy&&slide.peak<stick.peak);
  if(!improves||slide.residual>Math.max(.000081,stick.residual)){
   copy185(draw154,stuck201);
   copy185(dirs172,normal201);
  }
 }
