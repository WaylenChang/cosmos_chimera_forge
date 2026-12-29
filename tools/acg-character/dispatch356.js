// Reuse one idle panel lane before the per-panel batch. The worker owns a
// separate Wasm instance. Only the current input and completed vertices cross.
function solveRing356(api,job){
 const {flag,points,layout,raw,routes,count,n,passes,ticket}=job;
 if(Atomics.compareExchange(flag,0,ticket,ticket+0x40000000)!==ticket)return;
 try{
  const mem=api.memory.buffer;
  const v=new Float64Array(mem,api.vertexBuffer(),11*n);
  v.set(points);
  new Int32Array(mem,api.pieceBuffer(),10*count).set(layout);
  new Float64Array(mem,api.inputs355(0),4*n).set(raw);
  new Float64Array(mem,api.inputs355(1),12*count).set(routes);
  flag[1]=api.coupled355(count,n,passes);
  points.set(v);
  Atomics.store(flag,0,-ticket);
 }catch(error){
  Atomics.store(flag,0,-2147483648);
  throw error;
 }
}
const ringStats356=window.ringStats356={remote:0,local:0,wait:0,copy:0,stalled:0};
let ringBuffer356,serial356=0;
function ring356(api,count,n,passes,rays){
 const lane=rays&&finishPool339.find(l=>Atomics.load(l.ready,0)===1);
 if(!lane){ringStats356.local++;return api.coupled355(count,n,passes)}
 const start=performance.now(),mem=api.memory.buffer;
 const bytes=8+120*n+136*count;
 if(!ringBuffer356||ringBuffer356.byteLength<bytes)ringBuffer356=new SharedArrayBuffer(bytes);
 const flag=new Int32Array(ringBuffer356,0,2),points=new Float64Array(ringBuffer356,8,n*11);
 const raw=new Float64Array(ringBuffer356,8+n*88,n*4);
 const layout=new Int32Array(ringBuffer356,8+n*120,count*10);
 const routes=new Float64Array(ringBuffer356,8+n*120+40*count,count*12);
 const ticket=++serial356;
 if(ticket>=0x40000000||Atomics.load(flag,0)!==0)throw Error('Ring overlap');
 const v=new Float64Array(mem,api.vertexBuffer(),11*n);
 points.set(v);
 raw.set(new Float64Array(mem,api.inputs355(0),4*n));
 layout.set(new Int32Array(mem,api.pieceBuffer(),10*count));
 routes.set(new Float64Array(mem,api.inputs355(1),12*count));
 Atomics.store(flag,0,ticket);
 lane.worker.postMessage({ring:{flag,points,layout,raw,routes,count,n,passes,ticket}});
 ringStats356.copy+=performance.now()-start;
 rays();
 const begin=performance.now();
 for(;;){
  const state=Atomics.load(flag,0);
  if(state===-ticket)break;
  const elapsed=performance.now()-begin;
  if(state===ticket&&elapsed>20&&Atomics.compareExchange(flag,0,ticket,0)===ticket){
   ringStats356.local++;
   return api.coupled355(count,n,passes);
  }
  if(state===-2147483648||elapsed>10000){
   ringStats356.stalled++;throw Error('Ring worker failed');
  }
 }
 ringStats356.wait+=performance.now()-begin;
 const copy=performance.now();
 v.set(points);ringStats356.copy+=performance.now()-copy;
 const rows=flag[1];Atomics.store(flag,0,0);ringStats356.remote++;
 return rows;
}
