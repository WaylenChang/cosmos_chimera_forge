 // Additional contact iterations can jump to the other side of a limb.
 // Retain the best feasible section while damping the remaining strain.
 const saved175=faces.map(()=>Array.from({length:41},()=>new V()));
 const previous175=Array.from({length:40},()=>new V());
 function relax175(c,f){
  // The active contact surface can block every smooth basis direction.
  // Resolve the residual on the free portion of the same material line.
  const face=faces[f],dir=edges[f],grad=saved175[f],p=new V();
  let best=Infinity;
  for(let it=0;it<=12;it++){
   let sum=0,norm=0;
   for(let r=1,i=c+W;r<=40;r++,i+=W){
    const d=dir[r].subVectors(face[i],face[i-W]);
    const length=d.length();
    sum+=length;d.divideScalar(Math.max(1e-10,length));
   }
   const residual=lengths[f][c]-sum;
   if(Math.abs(residual)>=best){
    for(let r=15;r<40;r++)face[c+W*r].copy(previous175[r]);
    return;
   }
   if(Math.abs(residual)<.00012||it===12)return;
   best=Math.abs(residual);
   for(let r=15;r<40;r++){
    const g=grad[r].subVectors(dir[r],dir[r+1]);
    norm+=g.lengthSq();
   }
   const scale=Math.max(-.0005,Math.min(.0005,.8*residual/(norm+1e-5)));
   for(let r=15;r<40;r++){
    const i=c+W*r;
    previous175[r].copy(face[i]);
    p.copy(face[i]).addScaledVector(grad[r],scale);
    clear(p,f,i,.0045);
    face[i].copy(p);
   }
  }
 }
 function finish175(c){
  let best=Infinity,stale=0;
  for(let it=0;it<40;it++){
   let peak=0;
   for(let f=0;f<2;f++){
    const face=faces[f];
    let sum=0;
    for(let i=c+W;i<face.length;i+=W)sum+=face[i].distanceTo(face[i-W]);
    peak=Math.max(peak,Math.abs(lengths[f][c]-sum));
   }
   if(peak<.00012)return;
   if(peak<best){
    best=peak;stale=0;
    for(let f=0;f<2;f++)for(let r=1;r<=40;r++)saved175[f][r].copy(faces[f][r*W+c]);
   }else{
    for(let f=0;f<2;f++)for(let r=1;r<=40;r++)faces[f][r*W+c].copy(saved175[f][r]);
    if(++stale===4)return;
   }
   if(it===39)return;
   if(!lengthStep(c,.5/(1<<stale)))return;
  }
 }
