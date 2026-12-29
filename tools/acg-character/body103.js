// Pipeline the live body correction against the independent sleeve work.
window.body103=(()=>{
 if(!window.crossOriginIsolated)return null;
 const module=new WebAssembly.Module(Uint8Array.from(atob('BODY103'),c=>c.charCodeAt(0)));
 const memory=new WebAssembly.Memory({initial:512,maximum:512,shared:true});
 const flag=new Int32Array(memory.buffer,2<<20,16);
 const data=new Float64Array(memory.buffer,3<<20);
 function thread(){
  onmessage=({data:{module,memory,flag}})=>{
   const env={memory,atan98:Math.atan2,tanh98:Math.tanh,sin98:Math.sin};
   const k=new WebAssembly.Instance(module,{env}).exports;
   k.__stack_pointer.value=1<<20;
   Atomics.store(flag,0,0);
   for(;;){
    while(Atomics.load(flag,0)!==1)Atomics.wait(flag,0,0);
    flag[1]=k.body103(3<<20,(2<<20)+8);
    Atomics.store(flag,0,0);
   }
  };
 }
 const url=URL.createObjectURL(new Blob(['('+thread+')()'],{type:'text/javascript'}));
 let worker,layout;
 try{
  flag[0]=-1;worker=new Worker(url);
  worker.postMessage({module,memory,flag});
 }catch(e){worker?.terminate();return null}
 finally{URL.revokeObjectURL(url)}
 const stats={body:0,bodyWait:0};
 function buffers(view,p,w,s,out){
  const arms=view.bendBands,folds=[...view.axillaBands,...view.hipBands];
  const n=arms.reduce((r,b)=>r+b.ids.length,0),indices=n*9;
  let part=indices+n,i=0;
  for(const b of arms){
   for(const [id,u,t] of b.ids){
    data[indices+i]=id;
    const o=i++*9;
    for(let k=0;k<3;k++)data[o+k]=p.array[3*id+k];
    data[o+6]=u;data[o+7]=t;data[o+8]=part;
   }
   part+=43;
  }
  const identity=part;
  new THREE.Matrix4().toArray(data,part);part+=16;
  const count=view.knees.mesh.skeleton.bones.length;
  const bones=part;part+=32*count;
  const params=part;part+=8*folds.length;
  const records=part;
  let axilla=0;
  for(let f=0;f<folds.length;f++){
   const b=folds[f];
   for(const [id,a,t] of b.ids){
    if(f<2)axilla++;
    data[part++]=id;data[part++]=a;data[part++]=t;data[part++]=b.sign||0;
    data[part++]=bones+(f<2?0:16*count);data[part++]=params+8*f;
    for(let k=0;k<4;k++)data[part++]=s.array[id*4+k];
    for(let k=0;k<4;k++)data[part++]=w.array[id*4+k];
   }
  }
  const length=Math.ceil(p.array.length/2);
  if(part+2*length>data.length)throw Error('Body capacity');
  flag.set([n,identity,records,axilla,(part-records)/14,part,part+length,indices],2);
  new Float32Array(data.buffer,data.byteOffset+8*part,p.array.length).set(p.array);
  const result=new Float32Array(data.buffer,data.byteOffset+8*(part+length),p.array.length);
  return {arms,folds,part:indices+n,bones,params,result,p,w,s,pv:p.version,wv:w.version,sv:s.version,count};
 }
 return {stats,start(view,mat){
  if(Atomics.load(flag,0)!==0||!view.axillaBands||!view.hipBands||view.clip?.name==='chr_mine_pick')return false;
  const {position:p,skinWeight:w,skinIndex:s}=view.knees.source.attributes;
  const out=view.knees.mesh.geometry.attributes.position;
  if(!(out.array instanceof Float32Array)||!(p.array instanceof Float32Array))return false;
  if(!layout||layout.arms!==view.bendBands||p!==layout.p||w!==layout.w||s!==layout.s||
     layout.pv!==p.version||layout.wv!==w.version||layout.sv!==s.version)
   layout=buffers(view,p,w,s,out);
  const {arms,folds,bones,params,count,result}=layout;
  const V=THREE.Vector3,M=THREE.Matrix4,Q=THREE.Quaternion;
  const smooth=x=>THREE.MathUtils.smoothstep(x,0,1);
  let j=layout.part;
  for(const {a,b,sign,center,leg} of arms){
   const rel=mat(a).invert().multiply(mat(b));
   const axis=leg?new V(0,-1,0):new V(sign,0,0),end=axis.clone().transformDirection(rel);
   const along=axis.clone().add(end).normalize(),inside=end.clone().sub(axis).normalize();
   const cos=along.dot(axis),sin=inside.dot(end);
   const twist=new Q().setFromUnitVectors(end,axis).multiply(new Q().setFromRotationMatrix(new M().extractRotation(rel))).normalize();
   const delta=center.clone().applyMatrix4(rel).sub(center);
   for(const v of [center,axis,inside,along,delta]){v.toArray(data,j);j+=3}
   new Q().setFromUnitVectors(axis,along).toArray(data,j);twist.toArray(data,j+4);j+=8;
   data[j++]=cos;data[j++]=sin;data[j++]=smooth((.94-cos)/.38);data[j++]=+leg;
   rel.toArray(data,j);j+=16;
  }
  const skin=view.knees.mesh.skeleton;
  const id=name=>skin.bones.findIndex(b=>b.name===name);
  const frames=[mat(id('UpperChest')).invert(),mat(id('Hips')).invert()];
  const local=new M();
  for(let i=0;i<count;i++){
   const b=mat(i);
   for(let f=0;f<2;f++)local.multiplyMatrices(frames[f],b).toArray(data,bones+(i+f*count)*16);
  }
  for(let f=0;f<4;f++){
   const b=folds[f],q=params+8*f;
   if(f<2){
    const dir=new V(b.sign,0,0).transformDirection(local.fromArray(data,bones+b.upper*16));
    data[q]=smooth((.48-dir.x*b.sign)/.42);
   }else{
    const rel=local.fromArray(data,bones+(count+b.leg)*16);
    data[q]=smooth((-new V(0,-1,0).transformDirection(rel).z-.10)/.45);
    b.pivot.toArray(data,q+1);
    new Q().setFromRotationMatrix(new M().extractRotation(rel)).normalize().toArray(data,q+4);
   }
  }
  result.set(out.array);
  Atomics.store(flag,0,1);Atomics.notify(flag,0);
  view.join103=()=>{
   const start=performance.now();
   while(Atomics.load(flag,0)!==0)if(performance.now()-start>500)throw Error('Body worker timeout');
   if(!flag[1])throw Error('Invalid body matrix');
   stats.bodyWait+=performance.now()-start;stats.body++;
   out.array.set(result);out.needsUpdate=true;
   view.join103=null;
  };
  return true;
 }};
})();
