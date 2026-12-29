function partition360(layout,count,lanes){
 const groups=[],seen=new Set();
 for(let i=0;i<count;i++){
  if(seen.has(i))continue;
  let k=i,size=0;
  const ids=[];
  while(k!==-1){
   if(k<0||k>=count||seen.has(k))throw Error('Invalid seam cycle');
   seen.add(k);ids.push(k);size+=layout[10*k+1];
   const next=layout[10*k+4];
   if(next!==-1&&layout[10*next+3]!==k)throw Error('Nonreciprocal seam');
   if(next===i)break;
   k=next;
  }
  groups.push({size,ids});
 }
 const jobs=lanes.slice(0,groups.length).map(lane=>({lane,ids:[],n:0}));
 for(const group of groups.sort((a,b)=>b.size-a.size)){
  const job=jobs.reduce((a,b)=>a.n<=b.n?a:b);
  job.ids.push(...group.ids);job.n+=group.size;
 }
 // Accumulated reactions and seam offsets must keep the original order.
 for(const job of jobs)job.ids.sort((a,b)=>a-b);
 return jobs;
}
function ring356(api,count,n,passes,rays){
 const lanes=rays&&finishPool339.filter(l=>Atomics.load(l.ready,0)===1);
 if(!lanes||lanes.length<2)return single360(api,count,n,passes,rays);
 const start=performance.now(),mem=api.memory.buffer;
 const layout=new Int32Array(mem,api.pieceBuffer(),10*count);
 const jobs=partition360(layout,count,lanes);
 if(jobs.length<2)return single360(api,count,n,passes,rays);
 const v=new Float64Array(mem,api.vertexBuffer(),11*n);
 const rest=new Float64Array(mem,api.inputs355(0),4*n);
 const route=new Float64Array(mem,api.inputs355(1),12*count);
 const ticket=++serial356;
 if(ticket>=0x40000000)throw Error('Ring ticket exhausted');
 for(const job of jobs){
  const {lane,ids,n:size}=job,bytes=8+size*120+ids.length*136;
  if(!lane.split360||lane.split360.byteLength<bytes)lane.split360=new SharedArrayBuffer(bytes);
  const buf=lane.split360,flag=job.flag=new Int32Array(buf,0,2);
  if(Atomics.load(flag,0))throw Error('Group in flight');
  const points=job.points=new Float64Array(buf,8,size*11);
  const raw=new Float64Array(buf,8+size*88,size*4);
  const sub=new Int32Array(buf,8+size*120,ids.length*10);
  const routes=new Float64Array(buf,8+size*120+ids.length*40,ids.length*12);
  let cursor=0;
  for(const [j,k] of ids.entries()){
   const first=layout[10*k],end=first+layout[10*k+1];
   sub.set(layout.subarray(10*k,10*k+10),10*j);
   sub[10*j]=cursor;
   for(const offset of [3,4]){
    const key=10*j+offset;
    if(sub[key]===-1)continue;
    sub[key]=ids.indexOf(sub[key]);
    if(sub[key]<0)throw Error('Split joined panels');
   }
   points.set(v.subarray(first*11,end*11),cursor*11);
   raw.set(rest.subarray(first*4,end*4),cursor*4);
   routes.set(route.subarray(k*12,k*12+12),j*12);
   cursor+=end-first;
  }
  Atomics.store(flag,0,ticket);
  lane.worker.postMessage({ring:{flag,points,layout:sub,raw,routes,count:ids.length,n:size,passes,ticket,split:true}});
 }
 ringStats356.copy+=performance.now()-start;
 rays();
 const begin=performance.now();
 let rows=0,miss=false;
 for(const {flag} of jobs){
  for(;;){
   const state=Atomics.load(flag,0);
   if(state===-ticket){rows+=flag[1];Atomics.store(flag,0,0);break}
   const elapsed=performance.now()-begin;
   if(state===ticket&&elapsed>20&&Atomics.compareExchange(flag,0,ticket,0)===ticket){
    miss=true;break;
   }
   if(state===-2147483648||elapsed>10000){
    ringStats356.stalled++;throw Error('Ring component failed');
   }
  }
 }
 ringStats356.wait+=performance.now()-begin;
 // The master inputs are untouched until every lane has published.
 if(miss){ringStats356.local++;return api.coupled355(count,n,passes)}
 const copy=performance.now();
 for(const {ids,points} of jobs){
  let cursor=0;
  for(const k of ids){
   const len=11*layout[10*k+1];
   v.set(points.subarray(cursor,cursor+len),11*layout[10*k]);
   cursor+=len;
  }
 }
 ringStats356.copy+=performance.now()-copy;
 api.finish360(count,n);
 ringStats356.remote++;ringStats356.components+=jobs.length;
 return rows;
}
