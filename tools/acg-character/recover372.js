 const stats372=window.recovery372??={clear:0,loaded:0,changed:0,reverted:0};
 function recover372(s){
  const {n,width:w,slot339:slot,faces331:faces,world,lining}=s;
  if(window.baseline329||!slot||!faces||n>panel331||faces.length>faces331||w<1||n%w||thigh.intersects(s)){
   stats372.loaded++;thigh.recover(s);return false;
  }
  if(Atomics.load(slot.flag,0)!==0)throw Error('Concurrent panel recovery');
  const [x,y,q,,saved,g,tri]=buffers331;
  q.set(slot.values.subarray(6*n,9*n));
  g.set(slot.values.subarray(12*n,13*n));
  tri.set(new Int32Array(slot.storage,32+8*17*n,4*faces.length));
  for(let i=0;i<n;i++){
   world[i].toArray(x,3*i);lining[i].toArray(y,3*i);
  }
  saved.set(y.subarray(0,3*n));
  stats372.clear++;
  if(cloth331.recover372(n,w,faces.length)){
   stats372.changed++;
   for(let i=w;i<n;i++)lining[i].fromArray(y,3*i);
   if(thigh.intersects(s)){
    for(let i=w;i<n;i++)lining[i].fromArray(saved,3*i);
    stats372.reverted++;
   }
  }
  return true;
 }
