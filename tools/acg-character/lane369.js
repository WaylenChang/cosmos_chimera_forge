 function inner369(){
  let k,flag,values,buf;
  self.onmessage=({data})=>{
   if(data.kernel){
    k=new WebAssembly.Instance(data.kernel).exports;
    flag=data.flag;values=data.values;
    buf=new Float64Array(k.memory.buffer,k.buffer(1),values.length);
    buf.set(data.pattern);k.pattern342(1);k.pattern177(1);
    Atomics.store(flag,1,1);return;
   }
   const {ticket,mode}=data;
   if(Atomics.compareExchange(flag,0,ticket,ticket+0x40000000)!==ticket)return;
   try{
    buf.set(values);
    k.panel369(1,mode);
    values.set(buf.subarray(0,3*2337));
    Atomics.store(flag,0,-ticket);
   }catch(e){
    Atomics.store(flag,0,-2147483648);throw e;
   }finally{Atomics.notify(flag,0)}
  };
 }
 function start369(){
  const source='('+inner369.toString()+')();';
  const url=URL.createObjectURL(new Blob([source],{type:'text/javascript'}));
  try{return new Worker(url)}finally{URL.revokeObjectURL(url)}
 }
 const lane369=self.helper369??=start369();
 const flag369=new Int32Array(new SharedArrayBuffer(8));
 const face369=solve169[1].buf;
 const values369=new Float64Array(new SharedArrayBuffer(face369.byteLength));
 lane369.postMessage({kernel,flag:flag369,values:values369,pattern:face369.slice()});
 let ticket369=0;
 function coupled369(mode){
  if(!Atomics.load(flag369,1)){
   data.pose[27]++;return api.coupled182(mode);
  }
  const ticket=++ticket369;
  if(ticket>=0x40000000||Atomics.load(flag369,0)!==0)throw Error('Invalid sleeve face ticket');
  api.hem369(mode);
  values369.set(face369);
  Atomics.store(flag369,0,ticket);
  lane369.postMessage({ticket,mode});
  api.panel369(0,mode);
  const start=performance.now();
  for(;;){
   const state=Atomics.load(flag369,0);
   if(state===-ticket)break;
   const elapsed=performance.now()-start;
   if(state===ticket&&elapsed>5&&Atomics.compareExchange(flag369,0,ticket,0)===ticket){
    data.pose[27]++;api.panel369(1,mode);return;
   }
   if(state===-2147483648||elapsed>8000)throw Error('Sleeve panel worker stalled');
   Atomics.wait(flag369,0,state,state===ticket?5:100);
  }
  face369.set(values369.subarray(0,3*2337));
  Atomics.store(flag369,0,0);
  data.pose[26]++;data.pose[28]+=performance.now()-start;
 }
