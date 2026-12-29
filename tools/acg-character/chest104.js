// A job owns the streams until the current pose consumes both outputs.
// The main thread solves the skirt during projection. No future pose enters.
window.chest102=(()=>{
 if(!crossOriginIsolated||typeof SharedArrayBuffer==='undefined')return null;
 const module=new WebAssembly.Module(Uint8Array.from(atob('CHEST102'),x=>x.charCodeAt(0)));
 const memory=new WebAssembly.Memory({shared:true,initial:1536,maximum:1536});
 const bytes=memory.buffer,mb=1<<20;
 const layout={uv:6*mb,faces:16*mb,seat:26*mb,table:27*mb};
 const flag=new Int32Array(bytes,5*mb,16),table=new Uint32Array(bytes,layout.table,8192);
 const map=new Float32Array(bytes,layout.seat,360*680);
 function mount(module,memory,top){
  const k=new WebAssembly.Instance(module,{env:{memory,angle:Math.atan2,hypot2:Math.hypot}}).exports;
  k.__stack_pointer.value=top;
  return k;
 }
 function thread(mount){
  onmessage=({data:{module,memory,flag,layout,job}})=>{
   const k=mount(module,memory,(61+job)*1048576);
   const {uv,faces,seat,table}=layout;
   Atomics.store(flag,job,0);
   for(;;){
    while(Atomics.load(flag,job)!==1)Atomics.wait(flag,job,0);
    if(job===0){
     const n=k.project102(table,flag[2],faces,uv);
     flag[3]=n;
     Atomics.store(flag,1,1);Atomics.notify(flag,1);
     k.refit101(faces,n);
    }else{
     k.raster(uv,flag[3],seat,360,680);
    }
    Atomics.store(flag,job,0);
   }
  };
 }
 const k=mount(module,memory,60*mb);
 const workers=[];
 let active=false;
 function halt(){
  for(const worker of workers)worker.terminate();
  window.chest102=null;
 }
 const url=URL.createObjectURL(new Blob(['('+thread+')('+mount+')'],{type:'text/javascript'}));
 try{
  for(let job=0;job<2;job++){
   flag[job]=-1;
   const w=new Worker(url);
   workers.push(w);
   w.postMessage({module,memory,flag,layout,job});
  }
 }catch(e){halt();console.warn(e);return null}
 finally{URL.revokeObjectURL(url)}
 const stats={fields:0,parallel:0,rayWait:0,mapWait:0};
 function wait(job){
  const t=performance.now();
  while(Atomics.load(flag,job)!==0){
   if(performance.now()-t>500){halt();throw Error('Chest worker timed out')}
  }
  stats[job?'mapWait':'rayWait']+=performance.now()-t;
 }

 return {stats,
  field(dst,m,transform,bones,ids,arm,side,lining){
   const {position:p,skinWeight:w,skinIndex:s}=m.geometry.attributes;
   if(!(p.array instanceof Float32Array)||!(w.array instanceof Float32Array)||
      p.isInterleavedBufferAttribute||s.isInterleavedBufferAttribute||w.isInterleavedBufferAttribute||
      p.itemSize!==3||w.itemSize!==4||s.itemSize!==4||m.skeleton.bones.length!==bones.length||
      m.boneTransform!==THREE.SkinnedMesh.prototype.boneTransform)return false;
   const mat=65*mb,pos=mat+128*(3+bones.length),weights=pos+p.array.byteLength;
   const indices=weights+w.array.byteLength,samples=indices+s.array.length*4;
   if(samples+4*(ids?.length||0)>94*mb)return false;
   const a=new Float64Array(bytes,mat,16*(3+bones.length));
   m.bindMatrix.toArray(a,0);m.bindMatrixInverse.toArray(a,16);transform.toArray(a,32);
   for(let i=0;i<bones.length;i++)bones[i].toArray(a,48+i*16);
   new Float32Array(bytes,pos,p.array.length).set(p.array);
   new Float32Array(bytes,weights,w.array.length).set(w.array);
   new Uint32Array(bytes,indices,s.array.length).set(s.array);
   if(ids)new Uint32Array(bytes,samples,ids.length).set(ids);
   const field=new Float32Array(bytes,64*mb,dst.length);
   field.set(dst);
   k.field104(64*mb,mat,pos,weights,indices,samples,lining?Math.ceil(p.count/2):ids.length,+arm,side,+lining);
   dst.set(field);
   stats.fields++;
   return true;
  },
  start(cloth,cache,frame,name){
   if(active||Atomics.load(flag,0)||Atomics.load(flag,1))return false;
   let total=0,offset=28*mb,entry=0;
   const skeletons=new Map();
   for(const piece of cloth){
    const {m,faces,used}=piece;
    if(!m.visible||!m.parent.visible)continue;
    const {position:p,skinWeight:w,skinIndex:s}=m.geometry.attributes;
    total+=faces.length;
    if(total>131072||entry+8>table.length||!(p.array instanceof Float32Array)||!(w.array instanceof Float32Array)||
       p.itemSize!==3||s.itemSize!==4||w.itemSize!==4||s.count!==p.count||w.count!==p.count||
       p.isInterleavedBufferAttribute||w.isInterleavedBufferAttribute||s.isInterleavedBufferAttribute)return false;
    const sk=m.skeleton;
    const index=piece.stream98??=Uint32Array.from([...used,faces.length,...faces.flat()]);
    const mat=offset,pos=mat+128*(4+sk.bones.length),weight=pos+12*p.count,ids=weight+16*p.count,idx=ids+16*p.count;
    const points=Math.ceil((idx+index.byteLength)/8)*8;
    offset=points+48*p.count;
    if(offset>58*mb)return false;
    const transforms=new Float64Array(bytes,mat,(4+sk.bones.length)*16);
    m.bindMatrix.toArray(transforms,0);m.bindMatrixInverse.toArray(transforms,16);
    m.matrixWorld.toArray(transforms,32);frame.toArray(transforms,48);
    let matrices=skeletons.get(sk);
    if(!matrices){
     let bones=cache.get(sk);
     if(!bones){bones=[];cache.set(sk,bones)}
     matrices=transforms.subarray(64);
     for(let i=0;i<sk.bones.length;i++){
      const b=bones[i]??=new THREE.Matrix4().multiplyMatrices(sk.bones[i].matrixWorld,sk.boneInverses[i]);
      b.toArray(matrices,16*i);
     }
     skeletons.set(sk,matrices);
    }else transforms.set(matrices,64);
    new Float32Array(bytes,pos,p.array.length).set(p.array);
    new Float32Array(bytes,weight,w.array.length).set(w.array);
    new Uint32Array(bytes,ids,s.array.length).set(s.array);
    new Uint32Array(bytes,idx,index.length).set(index);
    const sleeve=/^(Balloon sleeve|Puffed cotton|Shoulder facing)/.test(name(m));
    table.set([mat,pos,weight,ids,idx,used.size,points,+sleeve],entry);entry+=8;
   }
   flag[2]=entry/8;
   active=true;
   Atomics.store(flag,0,1);Atomics.notify(flag,0);
   return true;
  },
  ready(){
   wait(0);k.bind102(layout.faces);
   stats.faces=flag[3];stats.parallel++;
  },
  query(v,o,n,skip,d){return k.query(v.x,v.y,v.z,o.x,o.y,o.z,n.x,n.y,n.z,+skip,d)},
  finish(dst){wait(1);dst.set(map);active=false}
 };
})();
