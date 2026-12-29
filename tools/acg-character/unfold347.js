 const stats347=window.unfoldStats347??={jobs:0,changed:0,reverted:0,fallback:0};
 const cut347=new Float64Array(cloth331.memory.buffer,cloth331.extra339(0),panel331*3);
 const rays347=new Float64Array(cloth331.memory.buffer,cloth331.rays347(),192);
 for(let k=0;k<64;k++){
  const z=1-(2*k+1)/64,rho=Math.sqrt(1-z*z),angle=k*2.39996323;
  rays347.set([rho*Math.cos(angle),rho*Math.sin(angle),z],3*k);
 }
 function unfold320(s){
  if(window.baseline329)return original347(s);
  if(!s.next)return;
  const {n,width:w,world,lining,faces331:faces,slot339:slot}=s;
  if(!slot||!faces||n>panel331||faces.length>faces331||w<1||n%w){
   stats347.fallback++;return original347(s);
  }
  if(thigh.intersects(s))return;
  if(Atomics.load(slot.flag,0)!==0)throw Error('Panel still claimed');
  const [x,y,q,saveX,saveY,g,tri]=buffers331;
  const {values,storage}=slot;
  q.set(values.subarray(6*n,9*n));cut347.set(values.subarray(9*n,12*n));
  g.set(values.subarray(12*n,13*n));
  tri.set(new Int32Array(storage,32+8*17*n,4*faces.length));
  for(let i=0;i<n;i++){
   world[i].toArray(x,i*3);lining[i].toArray(y,i*3);
  }
  saveX.set(x.subarray(0,3*n));saveY.set(y.subarray(0,3*n));
  stats347.jobs++;
  if(!cloth331.unfold347(n,w,faces.length))return;
  stats347.changed++;
  function apply(a,b){
   for(let i=w;i<n;i++){
    world[i].fromArray(a,i*3);lining[i].fromArray(b,i*3);
   }
  }
  apply(x,y);
  if(thigh.intersects(s)){apply(saveX,saveY);stats347.reverted++}
 }
