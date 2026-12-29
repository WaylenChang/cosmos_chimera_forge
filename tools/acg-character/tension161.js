 // Distribute strain across the full yarn instead of concentrating it at
 // one rendered vertex. Extend the small displacement to adjacent rows.
 const delta161=faces.map(face=>face.map(()=>new V()));
 const direction161=Array.from({length:W},()=>new V());
 const terms161=Array.from({length:9},(_,m)=>({
  shape:Array.from({length:W},(_,i)=>m===0?i/56:Math.sin(m*Math.PI*i/56)),
  forces:new V(),weight:1/(1+.6*m*m)
 }));
 const targets161=rest.map(face=>Array.from({length:H},(_,r)=>{
  let len=0;
  for(let i=r*W+1;i<(r+1)*W;i++)len+=face[i].distanceTo(face[i-1]);
  return len;
 }));
 function tension161(){
  for(const [f,face] of faces.entries()){
   const shifts=delta161[f];
   for(let r=0;r<H;r++){
    const start=r*W;
    let length=0;
    for(let c=1;c<W;c++){
     const d=direction161[c].subVectors(face[start+c],face[start+c-1]);
     const n=d.length();
     d.divideScalar(Math.max(1e-9,n));length+=n;
    }
    const err=targets161[f][r]-length;
    let norm=.03;
    for(const m of terms161){
     m.forces.setScalar(0);
     for(let c=1;c<W;c++)m.forces.addScaledVector(direction161[c],m.shape[c]-m.shape[c-1]);
     norm+=m.forces.lengthSq()*m.weight;
    }
    const scale=Math.max(-.008,Math.min(0,err*.27/norm));
    for(let c=0;c<W;c++){
     const d=shifts[start+c].setScalar(0);
     for(const m of terms161)d.addScaledVector(m.forces,m.shape[c]*scale*m.weight);
    }
   }
   for(let i=W;i<face.length;i++){
    const l=Math.max(i%W,i-W*3),h=Math.min(i%W+W*40,i+W*3);
    step.setScalar(0);
    for(let j=l;j<=h;j+=W)step.add(shifts[j]);
    face[i].addScaledVector(step,smooth26(0,14,Math.floor(i/W))/(1+(h-l)/W));
   }
  }
  contact();
 }
