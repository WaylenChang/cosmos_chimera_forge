 // Spread bending over adjacent material stations, including the unsupported
 // middle rows above the turned hem. Transfer equal and opposite corrections.
 const bends=[];
 if(mining)for(const s of sheets)for(let c=3;c<=C;c++)for(let r=1;r<R;r++){
  const a=s[r-1][c],b=s[r][c],d=s[r+1][c];
  const lo=rest[a.f][a.i].distanceTo(rest[b.f][b.i]);
  const hi=rest[b.f][b.i].distanceTo(rest[d.f][d.i]);
  const t=lo/(lo+hi),gain=.15*smooth26(2,10,c);
  bends.push({a,b,d,t,gain});
 }
 if(mining)for(const s of sheets)for(let c=3;c<C;c++)for(let r=1;r<=R;r++){
  if(r===R&&s===sheets[1])continue;
  const a=s[r][c-1],b=s[r][c],d=s[r][c+1];
  const lo=rest[a.f][a.i].distanceTo(rest[b.f][b.i]);
  const hi=rest[b.f][b.i].distanceTo(rest[d.f][d.i]);
  bends.push({a,b,d,t:lo/(lo+hi),gain:.11*smooth26(2,10,c)});
 }
 if(mining)for(const s of sheets)for(let c=5;c<=C;c++)for(let r=2;r<R-1;r++){
  const a=s[r-2][c],b=s[r][c],d=s[r+2][c];
  const lo=rest[a.f][a.i].distanceTo(rest[b.f][b.i]);
  const hi=rest[b.f][b.i].distanceTo(rest[d.f][d.i]);
  bends.push({a,b,d,t:lo/(lo+hi),gain:.115*smooth26(4,C,c)});
 }
 const delta152=new V();
 function bend152(){
  for(const {a,b,d,t,gain} of bends){
   delta152.lerpVectors(a.x,d.x,t).sub(b.x).multiplyScalar(gain);
   b.x.add(delta152);
   if(!a.pin)a.x.addScaledVector(delta152,t-1);
   d.x.addScaledVector(delta152,-t);
  }
 }

 // Rotate shallow falling segments toward gravity, keeping their length.
 // Share the correction on both sides unless the upper station is sewn.
 const runs=[];
 if(mining)for(const s of sheets)for(let c=3;c<=C;c++)for(let r=0;r<R;r++){
  const ease=smooth26(3,C,c);
  runs.push({a:s[r][c],b:s[r+1][c],slope:.10+.76*ease,gain:.13+.23*ease});
 }
 function release152(){
  for(const {a,b,slope,gain} of runs){
   d.subVectors(b.x,a.x);
   const len=d.length(),span=Math.hypot(d.x,d.z);
   if(span<1e-7||d.y<=-len*slope)continue;
   const y=d.y-gain*(d.y+len*slope);
   const scale=Math.sqrt(Math.max(0,len*len-y*y))/span-1;
   delta152.set(d.x*scale,y-d.y,d.z*scale);
   if(!a.pin)a.x.sub(delta152.multiplyScalar(.5));
   b.x.add(delta152);
  }
 }
 // Let the hanging strip turn gradually out of the cuff. Long chords
 // resist a second inversion just below the supported edge.
 const strips152=[];
 if(mining)for(const s of sheets)for(let c=5;c<=C;c++)for(let r=1;r<=R;r++){
  const a=s[0][c],b=s[r][c];
  const strength=.004*smooth26(4,C,c)*(1-.5*smooth26(3,R,r));
  strips152.push({a,b,strength});
 }
 function hang152(){
  for(const {a,b,strength} of strips152){
   delta152.subVectors(b.x,a.x);
   const len=delta152.length();
   if(len<1e-6)continue;
   delta152.y+=len;
   b.x.addScaledVector(delta152,-strength);
  }
 }
