// Each instance owns its stack and scratch space. Only the seat job is shared.
window.physics97=(()=>{
 const module=new WebAssembly.Module(Uint8Array.from(atob('BINARY97'),c=>c.charCodeAt(0)));
 function instance(module){
  const k=new WebAssembly.Instance(module).exports;
  k.memory.grow(384);
  const ptr=Number(k.__heap_base);
  const data=new Float64Array(k.memory.buffer,ptr);
  return {k,data,ptr,raster(src,dst,n,w,h){
   data.set(src.subarray(0,n*9));
   const offset=ptr+n*72;
   k.raster(ptr,n,offset,w,h);
   dst.set(new Float32Array(k.memory.buffer,offset,w*h));
  }};
 }
 const {k,data,ptr,raster}=instance(module);
 const stats={worker:0,local:0,sleeve:0,rails:0,wait:0};
 function workerMain(instance){
  self.onmessage=({data:{module,flag,tri,seat}})=>{
   const job=instance(module);Atomics.store(flag,0,0);
   for(;;){
    while(Atomics.load(flag,0)!==1)Atomics.wait(flag,0,0);
    job.raster(tri,seat,flag[1],flag[2],flag[3]);
    Atomics.store(flag,0,0);
   }
  };
 }
 const shared=window.crossOriginIsolated&&typeof SharedArrayBuffer!=='undefined';
 const alloc=n=>shared?new SharedArrayBuffer(n):new ArrayBuffer(n);
 const flag=new Int32Array(alloc(16)),tri=new Float64Array(alloc(9*8*131072));
 const seat=new Float32Array(alloc(360*680*4));
 let worker,pending=false;
 const spare=new Float64Array(tri.length);
 let input,job;
 const base=12*1024*1024/8;
 if(shared){
  const url=URL.createObjectURL(new Blob(['('+workerMain+')('+instance+')'],{type:'text/javascript'}));
  try{
   flag[0]=-1;worker=new Worker(url);
   worker.postMessage({module,flag,tri,seat});
  }catch(e){console.warn(e);worker?.terminate();worker=null}
  finally{URL.revokeObjectURL(url)}
 }
 return {stats,
  query(v,o,n,skip,d){
   return k.query(v.x,v.y,v.z,o.x,o.y,o.z,n.x,n.y,n.z,+skip,d);
  },
  start(tris,token,chart,w,h){
   const n=tris.length;
   stats.faces=n;
   if(n>131072||w*h!==seat.length)return false;
   pending=worker&&Atomics.load(flag,0)===0;
   input=pending?tri:spare;
   let i=0,j=base;
   function put(v){
    if(v.mark80!==token){v.mark80=token;chart(v)}
    input[i++]=v.col;input[i++]=v.row;input[i++]=v.radius;
    data[j++]=v.x;data[j++]=v.y;data[j++]=v.z;
   }
   for(const f of tris){put(f.a);put(f.b);put(f.c);data[j++]=+f.sleeve}
   job=[n,w,h];
   if(pending){flag.set(job,1);Atomics.store(flag,0,1);Atomics.notify(flag,0)}
   k.refit(ptr+8*base,n);
   return true;
  },
  finish(map){
   const start=performance.now();
   if(pending){
    while(Atomics.load(flag,0)!==0){
     if(performance.now()-start>14){
      pending=false;break;
     }
    }
   }
   stats.wait+=performance.now()-start;
   if(pending){map.set(seat);stats.worker++}
   else {raster(input,map,...job);stats.local++}
  },
  solve(nodes,contacts,count){
   const n=nodes.length;
   if(3*n+7*count>base)return false;
   for(let i=0;i<n;i++){data[i]=nodes[i].d;data[n+i]=+nodes[i].active}
   let j=3*n;
   for(let i=0;i<count;i++){
    const c=contacts[i];
    data[j++]=c.start;data[j++]=c.norm;data[j++]=c.need;
    data[j++]=c.a;data[j++]=c.b;data[j++]=c.c;data[j++]=c.d;
   }
   k.solve(ptr,ptr+n*8,ptr+n*16,n,ptr+n*24,count);
   for(let i=0;i<n;i++)nodes[i].d=data[i];
   stats.rails++;return true;
  },
  sleeve(grid,cols,rows,pitch,side,width,inv,pelvis){
   let i=0;
   for(const row of grid)for(const v of row){v.toArray(data,i);i+=3}
   data.set(width,i);
   const m=i+width.length;
   data.set(inv.elements,m);data.set(pelvis.elements,m+16);
   k.sleeve(ptr,cols,rows,pitch,side,ptr+8*i,ptr+8*m,ptr+8*(m+16));
   i=0;
   for(const row of grid)for(const v of row){v.fromArray(data,i);i+=3}
   stats.sleeve++;
  }
 };
})();
