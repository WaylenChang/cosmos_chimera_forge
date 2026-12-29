// One immutable input per active cut. The shared ring solve precedes the
// batch and the thigh solver consumes all published walls in release order.
function finishLane339(api){
 const mem=api.memory.buffer,nMax=api.panelLimit(),fMax=api.faceLimit();
 const view=(index,count)=>new Float64Array(mem,api.panelBuffer(index),count);
 const world=view(0,nMax*3),lining=view(1,nMax*3),inner=view(2,nMax*3),guide=view(3,nMax*3);
 const frame=view(4,nMax*3),gap=view(5,nMax),indices=new Int32Array(mem,api.panelBuffer(6),4*fMax);
 const axis=view(7,3*fMax),cut=new Float64Array(mem,api.extra339(0),3*nMax);
 const pitch=new Float64Array(mem,api.extra339(1),nMax);
 return (storage,ticket,owner)=>{
  const flag=new Int32Array(storage,0,4);
  if(Atomics.compareExchange(flag,0,ticket,ticket+0x40000000)!==ticket)return false;
  try{
   const start=performance.now(),n=flag[1],w=flag[2],faces=flag[3]>>>1;
   if(n<1||n>nMax||faces>fMax||storage.byteLength!==32+8*(17*n+5*faces))throw Error('Invalid panel buffer');
   const values=new Float64Array(storage,32);
   world.set(values.subarray(0,3*n));
   guide.set(values.subarray(3*n,6*n));
   inner.set(values.subarray(6*n,9*n));
   cut.set(values.subarray(9*n,12*n));
   gap.set(values.subarray(12*n,13*n));
   pitch.set(values.subarray(13*n,14*n));
   indices.set(new Int32Array(storage,32+8*17*n,4*faces));
   api.finish339(n,w,faces,flag[3]&1);
   values.set(world.subarray(0,3*n),0);
   values.set(lining.subarray(0,3*n),3*n);
   values.set(frame.subarray(0,3*n),14*n);
   values.set(axis.subarray(0,3*faces),17*n+2*faces);
   const timing=new Float64Array(storage,16,2);
   timing[0]=owner;timing[1]=performance.now()-start;
   Atomics.store(flag,0,-ticket);
   return true;
  }catch(error){
   Atomics.store(flag,0,-2147483648);
   throw error;
  }
 };
}
function panelWorker339(){
 let execute;
 self.onmessage=({data:{module,ready,buffers,ticket,owner}})=>{
  if(module){
   execute=finishLane339(new WebAssembly.Instance(module).exports);
   Atomics.store(ready,0,1);
   return;
  }
  for(const storage of buffers)execute(storage,ticket,owner);
 };
}
const finishPool339=[];
if(window.crossOriginIsolated&&typeof Worker==='function'&&location.search.includes('amemori_sumiha')){
 const url=URL.createObjectURL(new Blob([finishLane339.toString(),'\n(',panelWorker339.toString(),')()'],{type:'text/javascript'}));
 try{
  for(let i=0;i<Math.min(3,Math.max(0,(navigator.hardwareConcurrency||2)-2));i++){
   const worker=new Worker(url),ready=new Int32Array(new SharedArrayBuffer(4));
   worker.onerror=e=>{Atomics.store(ready,0,-1);console.error('Panel worker failed',e.message)};
   worker.postMessage({module:module330,ready});
   finishPool339.push({worker,ready,owner:i+1});
  }
 }finally{URL.revokeObjectURL(url)}
}
const main339=finishLane339(cloth331);
const stats339=window.finishStats339={batches:0,main:0,remote:0,copy:0,join:0,work:0,fallback:0,stalled:0};
let ticket339=0;
