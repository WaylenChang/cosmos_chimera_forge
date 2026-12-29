// Each material cut advances exactly once. Save only values that are read
// before the next step overwrites them, including transport's relative slip.
function checkpoint413(nodes,save,state){
 if(state.length!==nodes.length*12)throw Error('Waist checkpoint shape');
 for(let i=0;i<nodes.length;i++){
  const q=nodes[i],j=i*12;
  if(save){
   q.x.toArray(state,j);q.v.toArray(state,j+3);q.end.toArray(state,j+6);
   q.slip322?.u.toArray(state,j+9);
  }else{
   q.x.fromArray(state,j);q.v.fromArray(state,j+3);q.end.fromArray(state,j+6);
   q.slip322?.u.fromArray(state,j+9);
  }
 }
}

function waistThread413(){
 let batch;
 function mount({parts,history,bones,fields,hips,counts,keys,materials,frames}){
  const M=THREE.Matrix4;
  const skeleton={bones:Array(bones.length/16)};
  const targets=parts.map(({name,part,position,initial,rest,weights,indices})=>{
   const m={name,userData:{studyPart:part},skeleton,bindMatrix:new M(),bindMatrixInverse:new M(),matrixWorld:new M()};
   const attr=(a,n)=>new THREE.BufferAttribute(a,n);
   return {m,source:{attributes:{position:attr(rest,3)}},
    geo:{attributes:{position:attr(initial,3),skinWeight:attr(weights,4),skinIndex:attr(indices,4)}}};
  });
  const solvers=cuts413(targets);
  if(history.length!==solvers.length)throw Error('Waist solver count');
  for(let i=0;i<targets.length;i++){
   const t=targets[i],slot=parts[i];
   t.geo.attributes.position.array=slot.position;
   t.motion413=slot.motion;
  }
  const oldHip=new M(),inv=new M(),previous322=new M(),hip=new M(),toWorld=new M();
  let h322;
  const legs={frame318,export362(matrices,destination){
   hip.toArray(matrices);toWorld.toArray(matrices,16);previous322.toArray(matrices,32);
   if(destination)destination.set(fields);
  }};
  // HIP_INTERPOLATION
  const mem=cloth331.memory.buffer,view=(k,n)=>new Float64Array(mem,cloth331.data354(k),n);
  const skin=view(0,bones.length),bind=view(1,48),weights=view(2,4096*8),out=view(3,4096*25);
  return (dt,restore)=>{
   const begin=performance.now();
   oldHip.fromArray(hips);inv.fromArray(hips,16);
   skin.set(bones);
   for(let i=0;i<targets.length;i++){
    const t=targets[i],a=parts[i].bind;
    t.m.bindMatrix.fromArray(a);t.m.bindMatrixInverse.fromArray(a,16);t.m.matrixWorld.fromArray(a,32);
    t.dirty=false;
   }
   const pose=new Map(),support=[],moving=[];
   pose.activeSkeleton=skeleton;
   const stats=window.waistStats351;
   for(const k of keys)stats[k]=0;
   for(let i=0;i<solvers.length;i++){
    const solve=solvers[i];
    if(restore)solve.history413(false,history[i]);
    solve(dt,legs,support,moving,pose);
    solve.history413(true,history[i]);
   }
   for(let i=0;i<targets.length;i++)counts[i]=+targets[i].dirty;
   for(let j=0;j<keys.length;j++)counts[parts.length+j]=stats[keys[j]];
   const mid=performance.now();
   // Waist and final skinning intentionally use different multiplication orders.
   for(const {index,input,start} of materials){
    const n=input.length/8;
    bind.set(parts[index].bind);weights.set(input);
    if(!cloth331.material354(n,skeleton.bones.length))throw Error('Invalid material frame');
    frames.set(out.subarray(0,25*n),25*start);
   }
   counts[counts.length-2]=mid-begin;counts[counts.length-1]=performance.now()-mid;
  };
 }
 self.onmessage=({data:{config,dt,restore,ticket,flag}})=>{
  if(Atomics.compareExchange(flag,0,ticket,ticket+0x40000000)!==ticket)return;
  try{
   if(config){
    if(!self.THREE)importScripts(config.three);
    if(!self.cloth331)self.cloth331=new WebAssembly.Instance(config.module330).exports;
    batch=mount(config);
   }
   batch(dt,restore);
   Atomics.store(flag,0,-ticket);
  }catch(error){Atomics.store(flag,0,-2147483648);throw error}
 };
}

const transfer413=window.transfer413={sent:0,done:0,local:0,stalled:0,restored:0,upload:0,wait:0,
 waist:0,material:0,publish:0,rows:0,compact:0,expanded:0,write:0,panelLists:0,panelReuse:0};
let waistLane413;
function lane413(){
 if(waistLane413)return waistLane413;
 const url=URL.createObjectURL(new Blob([
  'const window=self,waistRows357=new WeakMap(),layouts384=new WeakMap();\n',
  // CONTACT_KERNEL
  ...[clothStep174,projector362,solveFabric,cut313,slip322,frames357,write384,
   skirtMaterial,cuts413,checkpoint413,waistThread413].map(f=>f.toString()+'\n'),
  'waistThread413();'
 ],{type:'text/javascript'}));
 try{
  const worker=new Worker(url);
  const lane={worker,owner:null};
  worker.onerror=e=>{console.error('Waist worker error',e.message,e.lineno);worker.terminate();waistLane413=null};
  return waistLane413=lane;
 }finally{URL.revokeObjectURL(url)}
}

function layout413(targets,solvers,finish){
 const skeleton=targets[0]?.m.skeleton;
 if(!skeleton||skeleton.bones.length>1024||!solvers.length||
    targets.some(t=>t.m.skeleton!==skeleton||t.geo.attributes.position.itemSize!==3||
      !(t.geo.attributes.position.array instanceof Float32Array)))return null;
 const shared=(n,Type=Float64Array)=>new Type(new SharedArrayBuffer(n*Type.BYTES_PER_ELEMENT));
 const keys=Object.keys(window.waistStats351);
 const parts=targets.map(({m,geo,source})=>{
  const {position:p,skinIndex,skinWeight}=geo.attributes;
  return {name:m.name,part:m.userData.studyPart,rest:source.attributes.position.array,
   initial:p.array.slice(),position:shared(3*p.count,Float32Array),bind:shared(48),
   motion:shared(3*p.count),weights:skinWeight.array,indices:skinIndex.array};
 });
 const guards=targets.map(({m,geo,source},i)=>{
  const {skinIndex:s,skinWeight:w,position:p}=geo.attributes;
  const sv=s.version,wv=w.version,rv=source.attributes.position.version;
  return ()=>m.skeleton===skeleton&&m.name===parts[i].name&&m.userData.studyPart===parts[i].part&&
   m.geometry===geo&&geo.attributes.position===p&&p.array.length===parts[i].position.length&&
   s===geo.attributes.skinIndex&&w===geo.attributes.skinWeight&&s.version===sv&&w.version===wv&&
   s.array===parts[i].indices&&w.array===parts[i].weights&&source.attributes.position.version===rv&&
   source.attributes.position.array===parts[i].rest;
 });
 const materials=[],rows=[],index=new Map(targets.map(({m},i)=>[m,i]));
 for(const table of finish.frames413.values())for(const row of table.values()){
  const id=index.get(row.m);
  let block=materials.at(-1);
  if(!block||block.index!==id||block.input.length===4096*8){
   block={index:id,input:[],start:rows.length};materials.push(block);
  }
  for(const attr of [row.ids,row.w])for(let j=0;j<4;j++)block.input.push(attr.array[row.k+j]);
  rows.push(row);
 }
 for(const b of materials)b.input=new Float64Array(b.input);
 const frames=shared(25*rows.length),history=solvers.map(s=>shared(s.size413*12));
 const flag=shared(1,Int32Array),bones=shared(16*skeleton.bones.length);
 const fields=shared(8320,Float32Array),hips=shared(32),counts=shared(parts.length+keys.length+2);
 const config={parts,history,bones,fields,hips,counts,keys,materials,frames,module330,
  three:new URL('/vendor/three.min.js',location.href).href};
 const temp=new THREE.Matrix4();
 let ticket=0,remote=false;
 function local(){
  if(remote)for(let i=0;i<solvers.length;i++)solvers[i].history413(false,history[i]);
  remote=false;
  for(const t of targets)t.motion413=null;
 }
 function submit(dt,legs){
  if(!guards.every(check=>check())||skeleton.bones.length*16!==bones.length)return null;
  const begin=performance.now(),lane=lane413();
  if(Atomics.load(flag,0)||++ticket>=0x40000000)throw Error('Overlapping waist jobs');
  for(let i=0;i<targets.length;i++){
   const {m,geo}=targets[i],part=parts[i];
   part.position.set(geo.attributes.position.array);
   m.bindMatrix.toArray(part.bind);m.bindMatrixInverse.toArray(part.bind,16);m.matrixWorld.toArray(part.bind,32);
  }
  for(let i=0;i<skeleton.bones.length;i++)
   temp.multiplyMatrices(skeleton.bones[i].matrixWorld,skeleton.boneInverses[i]).toArray(bones,16*i);
  legs.snapshot413(hips,fields);
  if(!remote){
   for(let i=0;i<solvers.length;i++)solvers[i].history413(true,history[i]);
   transfer413.restored++;
  }
  const fresh=lane.owner!==flag;
  Atomics.store(flag,0,ticket);
  lane.worker.postMessage({flag,ticket,dt,restore:fresh||!remote,config:fresh?config:null});
  lane.owner=flag;
  transfer413.sent++;transfer413.upload+=performance.now()-begin;
  return ()=>{
   const start=performance.now();
   for(;;){
    const state=Atomics.load(flag,0);
    if(state===-ticket)break;
    const elapsed=performance.now()-start;
    if(state===ticket&&elapsed>80&&Atomics.compareExchange(flag,0,ticket,0)===ticket){
     lane.owner=null;transfer413.local++;transfer413.wait+=elapsed;return false;
    }
    if(state===-2147483648||elapsed>15000){
     transfer413.stalled++;lane.worker.terminate();waistLane413=null;
     throw Error('Incomplete claimed waist job');
    }
   }
   const done=performance.now();
   transfer413.wait+=done-start;
   if(!guards.every(check=>check()))throw Error('Changed waist mount');
   for(let i=0;i<targets.length;i++)if(counts[i]){
    const t=targets[i],p=t.geo.attributes.position;
    p.array.set(parts[i].position);p.needsUpdate=true;t.dirty=true;
    if(t.slip322)t.motion413=parts[i].motion;
   }
   for(let j=0;j<keys.length;j++)window.waistStats351[keys[j]]+=counts[parts.length+j];
   transfer413.waist+=counts.at(-2);transfer413.material+=counts.at(-1);
   for(let j=0;j<rows.length;j++){
    rows[j].f.fromArray(frames,25*j);rows[j].inverse.fromArray(frames,25*j+16);
   }
   window.frameStats354.rows+=rows.length;window.frameStats354.batches+=materials.length;
   transfer413.rows+=rows.length;
   remote=true;transfer413.done++;transfer413.publish+=performance.now()-done;
   Atomics.store(flag,0,0);
   return true;
  };
 }
 return {submit,local};
}

function waistPanels(){
 let visible=[],solvers=[],finish,batch,pending;
 const active=targets=>targets.filter(t=>t.m.visible&&t.m.geometry===t.geo);
 const matches=a=>a.length===visible.length&&a.every((t,i)=>t===visible[i]);
 function advance(targets,dt,legs){
  const current=active(targets);
  if(pending){
   const join=pending;pending=null;
   if(!matches(current))throw Error('Waist visibility changed in flight');
   if(join()){
    finish.packed413=true;
    return finish;
   }
  }
  if(!matches(current)){
   visible=current;finish=skirtFinish(current);
   solvers=cuts413(current);
   batch=!window.baseline329&&window.crossOriginIsolated&&typeof Worker==='function'?
    layout413(visible,solvers,finish):null;
  }
  batch?.local();
  if(finish)finish.packed413=false;
  const support=[],moving=[],pose=window.baseline329?null:new Map();
  for(const solve of solvers)solve(dt,legs,support,moving,pose);
  return finish;
 }
 advance.early413=(targets,dt,legs)=>{
  if(pending)throw Error('Unconsumed waist job');
  if(batch&&matches(active(targets)))pending=batch.submit(dt,legs);
 };
 return advance;
}
