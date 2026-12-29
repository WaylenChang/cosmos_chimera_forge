 function project358(k,layout,flag){
  const n=k.project102(layout.table,flag[2],layout.faces,layout.uv);
  k.refit101(layout.faces,n);
  k.raster(layout.uv,n,layout.seat,360,680);
  flag[3]=n;
 }
 function thread358(){
  let api,signal,arena;
  self.onmessage=({data})=>{
   if(data.module){
    signal=data.flag;arena=data.layout;
    api=mount(data.module,data.memory,61*1048576);
    Atomics.store(signal,4,1);
    return;
   }
   const t=data.ticket;
   if(Atomics.compareExchange(signal,0,t,t+0x40000000)!==t)return;
   try{
    project358(api,arena,signal);
    Atomics.store(signal,0,-t);
   }catch(e){
    Atomics.store(signal,0,-2147483648);
    throw e;
   }
  };
 }
 const k=mount(module,memory,60*mb);
 let active=false,serial=0,ticket=0;
 const stats={fields:0,parallel:0,rayWait:0,mapWait:0,chestRemote:0,chestLocal:0,chestStalled:0};
 const source=[mount.toString(),project358.toString(),thread358.toString(),'thread358();'].join('\n');
 const url=URL.createObjectURL(new Blob([source],{type:'text/javascript'}));
 const lane=new Worker(url);
 URL.revokeObjectURL(url);
 lane.postMessage({module,memory,flag,layout});
 function launch358(){
  if(window.baseline329||!Atomics.load(flag,4)){
   project358(k,layout,flag);stats.chestLocal++;return;
  }
  if(++serial>=0x40000000)throw Error('Chest ticket exhausted');
  ticket=serial;
  Atomics.store(flag,0,ticket);
  lane.postMessage({ticket});
 }
 function wait(job){
  if(!active)throw Error('No current chest projection');
  if(!ticket)return;
  const begin=performance.now();
  for(;;){
   const state=Atomics.load(flag,0);
   if(state===-ticket){
    Atomics.store(flag,0,0);stats.chestRemote++;break;
   }
   const elapsed=performance.now()-begin;
   // A delayed message cannot claim this ticket after the local path wins.
   if(state===ticket&&elapsed>20&&Atomics.compareExchange(flag,0,ticket,0)===ticket){
    project358(k,layout,flag);stats.chestLocal++;break;
   }
   if(state===-2147483648||elapsed>10000){
    stats.chestStalled++;throw Error('Chest projection failed');
   }
  }
  stats[job?'mapWait':'rayWait']+=performance.now()-begin;
  ticket=0;
 }
