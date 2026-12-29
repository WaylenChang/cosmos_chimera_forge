 // Use the same ticket sequence and buffer as membrane work. Only one
 // outstanding message is possible within the sleeve solver.
 function send398(kind,args,write,local,receive){
  if(!Atomics.load(flag369,1)){data.pose[31]++;return false}
  const ticket=++ticket369;
  if(ticket>=0x40000000||Atomics.load(flag369,0)!==0)throw Error('Invalid interior ticket');
  write(values369);
  Atomics.store(flag369,0,ticket);
  lane369.postMessage({ticket,kind,args});
  local();
  const start=performance.now();
  for(;;){
   const state=Atomics.load(flag369,0);
   if(state===-ticket)break;
   const elapsed=performance.now()-start;
   if(state===ticket&&elapsed>10&&Atomics.compareExchange(flag369,0,ticket,0)===ticket){
    data.pose[31]++;return null;
   }
   if(state===-2147483648||elapsed>8000)throw Error('Sleeve interior solve stalled');
   Atomics.wait(flag369,0,state,state===ticket?10:100);
  }
  receive(values369);
  Atomics.store(flag369,0,0);
  data.pose[kind==='fold'?29:30]++;data.pose[32]+=performance.now()-start;
  return true;
 }
