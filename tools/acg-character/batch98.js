// One shared arena, two private Wasm stacks. The render thread can reclaim
// an unstarted range. A claimed range must publish before the next batch.
window.batch98=(()=>{
 if(!crossOriginIsolated||typeof SharedArrayBuffer==='undefined')return null;
 const module=new WebAssembly.Module(Uint8Array.from(atob('BATCH98'),x=>x.charCodeAt(0)));
 const memory=new WebAssembly.Memory({initial:512,maximum:512,shared:true});
 function mount(module,memory,stack){
  const env={memory,atan98:Math.atan2,tanh98:Math.tanh,sin98:Math.sin};
  const k=new WebAssembly.Instance(module,{env}).exports;
  k.__stack_pointer.value=stack;
  return k;
 }
 function thread(mount){
  onmessage=({data:{module,memory,flag,ptr}})=>{
   const k=mount(module,memory,2<<20);
   Atomics.store(flag,0,0);
   for(;;){
    while(Atomics.compareExchange(flag,0,1,2)!==1)Atomics.wait(flag,0,0);
    k.work(ptr,flag[1],flag[2],flag[3]);
    Atomics.store(flag,0,0);
   }
  };
 }
 const flag=new Int32Array(memory.buffer,2<<20,4),ptr=3<<20;
 const data=new Float64Array(memory.buffer,ptr,2<<20);
 const floats=new Float32Array(memory.buffer,ptr,65536);
 const k=mount(module,memory,1<<20);
 const url=URL.createObjectURL(new Blob(['('+thread+')('+mount+')'],{type:'text/javascript'}));
 flag[0]=-1;
 let worker;
 try{
  worker=new Worker(url);worker.postMessage({module,memory,flag,ptr});
 }catch(e){console.warn(e);return null}
 finally{URL.revokeObjectURL(url)}
 const stats={draw:0,bend:0,fit:0,tension:0,reclaimed:0,wait:0};
 function run(mode,n){
  if(Atomics.load(flag,0)!==0||n<2){k.work(ptr,mode,0,n);return}
  const mid=Math.ceil(n/2);
  flag[1]=mode;flag[2]=mid;flag[3]=n;
  Atomics.store(flag,0,1);Atomics.notify(flag,0);
  k.work(ptr,mode,0,mid);
  if(Atomics.compareExchange(flag,0,1,0)===1){
   k.work(ptr,mode,mid,n);stats.reclaimed++;return;
  }
  const t=performance.now();
  while(Atomics.load(flag,0)!==0){
   if(performance.now()-t>250){
    worker.terminate();window.batch98=null;
    throw Error('Vertex worker failed to publish its range');
   }
  }
  stats.wait+=performance.now()-t;
  stats[mode===0?'draw':mode===1?'bend':'fit']++;
 }
 // Reuse immutable edge lists across frames, including alternate sleeves.
 const lengths=new Int32Array(memory.buffer,20<<20,4);
 const edges=new Float64Array(memory.buffer,21<<20);
 let last;
 return {stats,data,run,
  fit(buffer,rest,width){
   floats.set(buffer);floats.set(rest,buffer.length);
   run(width,3);
   if(width===57)k.strain(ptr);
   buffer.set(floats.subarray(0,buffer.length));
  },
  tension(groups,left,right){
   if(last!==groups){
    let i=0;
    for(let g=0;g<4;g++){
     lengths[g]=groups[g].length;
     for(const e of groups[g]){
      edges[i++]=e.i;edges[i++]=e.j;edges[i++]=e.x;edges[i++]=e.y;edges[i++]=e.limit;
     }
    }
    if(i>edges.length)throw Error('Tension capacity');
    last=groups;
   }
   let j=0;
   for(const list of [left,right])for(const p of list){p.toArray(data,j);j+=3}
   k.tension(ptr,edges.byteOffset,lengths.byteOffset);
   j=0;
   for(const list of [left,right])for(const p of list){p.fromArray(data,j);j+=3}
   stats.tension++;
  }
 };
})();
