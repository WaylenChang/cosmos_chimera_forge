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
    const scale=Math.max(-.008,Math.min(.012,err*.72/norm));
    for(let c=0;c<W;c++){
     const d=shifts[start+c].setScalar(0);
     for(const m of terms161)d.addScaledVector(m.forces,m.shape[c]*scale*m.weight);
    }
   }
   for(let i=0;i<face.length;i++){
    const l=Math.max(i%W,i-W),h=Math.min(i%W+W*40,i+W);
    step.setScalar(0);
    for(let j=l;j<=h;j+=W)step.add(shifts[j]);
    face[i].addScaledVector(step,1/(1+(h-l)/W));
   }
  }
  contact();
 }

 // Pressure is the multiplier of the integrated material-area constraint.
 // Smooth the gradient over adjacent yarns to distribute boundary loads.
 const pressure162=faces.map(face=>face.map(()=>new V()));
 const smooth162=faces.map(face=>face.map(()=>new V()));
 const u162=new V(),v162=new V(),n162=new V(),df162=new V();
 function measure162(face,g){
  let sum=0;
  if(g)for(const d of g)d.setScalar(0);
  for(let r=0;r<H-1;r++)for(let c=0;c<W-1;c++){
   const i=r*W+c;
   for(let which=0;which<2;which++){
    const a=which?i+W+1:i,b=which?i+W:i+1,d=which?i+1:i+W;
    u162.subVectors(face[b],face[a]);v162.subVectors(face[d],face[a]);
    n162.crossVectors(u162,v162);
    const twice=n162.length();sum+=twice;
    if(!g)continue;
    n162.divideScalar(Math.max(1e-10,twice));
    g[b].add(df162.crossVectors(v162,n162));g[a].sub(df162);
    g[d].add(df162.crossVectors(n162,u162));g[a].sub(df162);
   }
  }
  return sum;
 }
 const areas162=rest.map(face=>measure162(face));
 function pressureStep162(){
  for(const [f,face] of faces.entries()){
   const g=pressure162[f],delta=smooth162[f],tmp=delta161[f];
   const err=areas162[f]-measure162(face,g);
   for(let i=0;i<face.length;i++){
    const l=i%W,h=W-1-l;
    const p=tmp[i].setScalar(0);
    for(let j=-Math.min(l,4);j<=Math.min(h,4);j++)p.addScaledVector(g[i+j],(5-Math.abs(j))/25);
   }
   let norm=0;
   for(let i=0;i<face.length;i++){
    const p=delta[i].setScalar(0);
    for(let j=Math.max(-4,-Math.floor(i/W));j<=Math.min(H-1-Math.floor(i/W),4);j++)p.addScaledVector(tmp[i+j*W],(5-Math.abs(j))/25);
    norm+=p.dot(g[i]);
   }
   const scale=Math.max(-.8,Math.min(.8,.42*err/Math.max(1e-9,norm)));
   for(let i=0;i<face.length;i++)face[i].addScaledVector(delta[i],scale*smooth26(7,19,Math.floor(i/W)));
  }
 }
