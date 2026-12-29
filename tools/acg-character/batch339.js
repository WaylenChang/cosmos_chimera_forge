 function make339(s){
  const {n,width,faces331:faces,pattern,innerCut,gap,length}=s;
  const storage=new SharedArrayBuffer(32+8*(17*n+5*faces.length));
  const flag=new Int32Array(storage,0,4),values=new Float64Array(storage,32);
  flag[1]=n;flag[2]=width;flag[3]=2*faces.length+Number(!!s.fabric.give);
  for(let i=0;i<n;i++){
   innerCut[i].toArray(values,6*n+i*3);pattern[i].toArray(values,9*n+i*3);
   values[12*n+i]=gap[i];values[13*n+i]=length[i];
  }
  const tri=new Int32Array(storage,32+8*17*n,4*faces.length);
  for(let i=0;i<faces.length;i++){
   const f=faces[i],j=4*i;
   tri[j]=f.i;tri[j+1]=f.j;tri[j+2]=f.k;tri[j+3]=f.sign;
  }
  return {storage,flag,values,timing:new Float64Array(storage,16,2)};
 }
 function batch339(active){
  if(window.baseline329)return false;
  if(!window.crossOriginIsolated||typeof SharedArrayBuffer==='undefined'){
   stats339.fallback++;return false;
  }
  const start=performance.now(),ticket=++ticket339;
  if(ticket>=0x40000000)throw Error('Exhausted panel tickets');
  const buffers=[];
  for(const s of active){
   init331(s);
   if(s.n>panel331||!s.faces331||s.faces331.length>faces331||s.n%s.width){
    stats339.fallback++;return false;
   }
  }
  for(const s of active){
   const {storage,values,flag}=s.slot339??=make339(s);
   if(Atomics.load(flag,0)!==0)throw Error('Panel is busy');
   for(let i=0;i<s.n;i++){
    s.world[i].toArray(values,i*3);
    s.guide[i].toArray(values,s.n*3+i*3);
   }
   buffers.push(storage);
   Atomics.store(flag,0,ticket);
  }
  stats339.copy+=performance.now()-start;
  for(const {worker,ready,owner} of finishPool339)if(Atomics.load(ready,0)===1)worker.postMessage({buffers,ticket,owner});
  // Claim in reverse to reduce contention. No job can observe another cut.
  for(let i=buffers.length-1;i>=0;i--)main339(buffers[i],ticket,0);
  const begin=performance.now();
  for(const s of active){
   const {flag}=s.slot339;
   for(;;){
    const state=Atomics.load(flag,0);
    if(state===-ticket)break;
    if(state===-2147483648||performance.now()-begin>10000){
     stats339.stalled++;throw Error('Incomplete claimed panel '+s.t.m.name);
    }
   }
  }
  stats339.join+=performance.now()-begin;
  const copy=performance.now();
  for(const s of active){
   const {n,world,lining,faces331:faces}=s,{flag,values,timing}=s.slot339;
   if(timing[0])stats339.remote++;else stats339.main++;
   stats339.work+=timing[1];
   s.frame305??=vectors(n);
   for(let i=0;i<n;i++){
    world[i].fromArray(values,i*3);lining[i].fromArray(values,3*n+i*3);
    s.frame305[i].fromArray(values,14*n+i*3);
   }
   for(let i=0;i<faces.length;i++)faces[i].axis.fromArray(values,17*n+2*faces.length+i*3);
   Atomics.store(flag,0,0);
   stats331.jobs++;
  }
  stats339.copy+=performance.now()-copy;stats339.batches++;
  return true;
 }
