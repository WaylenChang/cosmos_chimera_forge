// Relieve tensile load along the cut after support motion. Move the two
// walls together and leave waist pins and free lateral expansion intact.
function relax327(s){
 if(s.fabric.give||thigh.intersects(s))return;
 const {world:x,lining:y,width:w,n,pattern:q,innerCut:b}=s;
 const dir=new V(),delta=new V();
 const before=state318(s);
 if(before.warp<.00005)return;
 const moves=Array.from({length:n},()=>new V());
 for(let pass=0;pass<3;pass++){
  for(let i=w;i<n;i++){
   const j=i-w;
   delta.set(0,0,0);
   for(const [p,rest] of [[x,q],[y,b]]){
    dir.subVectors(p[j],p[i]);
    const length=dir.length(),excess=length-rest[j].distanceTo(rest[i]);
    if(excess>0)delta.addScaledVector(dir,.35*excess/length);
   }
   moves[i].copy(delta);
   if(i+w<n)moves[i].multiplyScalar(.65);
  }
  for(let i=w;i<n;i++){
   delta.copy(moves[i]);
   if(i%w)delta.lerp(moves[i-1],.2);
   if(i%w<w-1)delta.lerp(moves[i+1],.2);
   delta.clampLength(0,.00025);
   x[i].add(delta);y[i].add(delta);
  }
 }
 const after=state318(s);
 if(after.warp>=before.warp||after.width>before.width+1e-7||
    after.stretch>before.stretch+1e-7||after.flip>before.flip||
    after.opposed>before.opposed||thigh.intersects(s)){
  for(let i=w;i<n;i++){x[i].copy(before.x[i]);y[i].copy(before.y[i])}
 }
}
