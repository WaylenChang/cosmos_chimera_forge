 const stats335=window.sleeveStats335??={launched:0,completed:0,fallback:0,stalled:0,
   join:0,copy:0,work:0,fold:0,shell:0};
 let lane335;
 function open335(){
  const ids=[...new Set(ids172.concat(armFaces196.flat()))];
  const data=buffers335(N,ids.length);
  const source='const window=self;\n'+buffers335.toString()+'\n'+store335.toString()+'\n'+read335.toString()+
    '\n('+worker335.toString()+')()';
  const url=URL.createObjectURL(new Blob([source],{type:'text/javascript'}));
  let worker;
  try{worker=new Worker(url)}finally{URL.revokeObjectURL(url)}
  const config={ids,side,tri:armFaces196,upper:ids172,indices:silk.map(q=>[q.geo.index.array,q.binding.index.array]),
   source:silk.map(q=>q.source.attributes.position.array),module330,storage:data.storage,
   three:new URL('/vendor/three.min.js',location.href).href};
  return {worker,data,ids,config,ticket:0};
 }
 advance.dispose335=()=>{lane335?.worker.terminate();lane335=null};
 function submit335(){
  const start=performance.now();
  lane335??=open335();
  const lane=lane335,{worker,data,ids}=lane,{flag}=data;
  const ticket=++lane.ticket;
  if(ticket>=0x3fffffff||Atomics.load(flag,0)!==0)throw Error('Overlapping sleeve jobs');
  store335(data.pre,draw154);
  if(seed215)store335(data.prior,prior215);
  const v=new V();
  for(let k=0;k<ids.length;k++){
   const id=ids[k];
   body172.boneTransform(id,v.fromBufferAttribute(attr172.position,id)).applyMatrix4(body172.matrixWorld).toArray(data.points,k*3);
  }
  for(let f=0;f<2;f++)for(let i=0;i<N;i++){
   const m=panels[f].refs[i].m.elements,offset=12*(f*N+i);
   for(let k=0;k<12;k++)data.refs[offset+k]=m[k];
  }
  for(let j=0;j<3;j++)joints[j].at.toArray(data.pose,3*j);
  along.toArray(data.pose,9);fore.toArray(data.pose,12);across.toArray(data.pose,15);axis164.toArray(data.pose,18);
  data.pose[21]=+seed215;
  flag[1]=0;flag[2]=0;flag[3]=0;
  Atomics.store(flag,0,ticket);
  try{worker.postMessage({ticket,config:lane.config})}
  catch(error){advance.dispose335();throw error}
  lane.config=null;
  stats335.copy+=performance.now()-start;stats335.launched++;
  return ()=>{
   const begin=performance.now();
   for(;;){
    const state=Atomics.load(flag,0);
    if(state===-ticket)break;
    if(state===-2147483648){
     advance.dispose335();throw Error('Sleeve solver failed: '+side);
    }
    const elapsed=performance.now()-begin;
    if(state===ticket&&elapsed>80&&Atomics.compareExchange(flag,0,ticket,0)===ticket){
     // The job was never claimed. The untouched local inputs still own this tick.
     advance.dispose335();stats335.join+=elapsed;stats335.fallback++;return false;
    }
    if(elapsed>15000){
     advance.dispose335();stats335.stalled++;throw Error('Stalled sleeve job: '+side);
    }
   }
   stats335.join+=performance.now()-begin;
   const copy=performance.now();
   read335(data.out,draw154);read335(data.dir,dirs172);read335(data.support,support242);
   valid215=!!flag[1];stats335.fold+=flag[2];stats335.shell+=flag[3];stats335.work+=data.pose[22];
   Atomics.store(flag,0,0);
   stats335.completed++;stats335.copy+=performance.now()-copy;
   return true;
  };
 }
