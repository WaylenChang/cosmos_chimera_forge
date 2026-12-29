// One FIFO per mounted model. The next dispatch cannot see an incomplete body.
function gpuWorker408(common,bodySource,clothSource){
 'use strict';
 let device,pose,grid,project,contact,gauge,depth,texture,scene,active=0,fault;
 const lanes=new Map(),U=GPUBufferUsage;
 async function shader(source){
  const module=device.createShaderModule({code:common+source});
  const errors=(await module.getCompilationInfo()).messages.filter(m=>m.type==='error');
  if(errors.length)throw Error(errors.map(m=>m.lineNum+' '+m.message).join(' / '));
  return module;
 }
 async function initialize(){
  const adapter=await navigator.gpu.requestAdapter({powerPreference:'high-performance'});
  if(!adapter||adapter.info.isFallbackAdapter)throw Error('Hardware WebGPU adapter required');
  device=await adapter.requestDevice({requiredLimits:{maxStorageBuffersPerShaderStage:11}});
  device.lost.then(r=>{fault=Error(r.message||r.reason)});
  device.onuncapturederror=e=>{fault=e.error};
  device.pushErrorScope('validation');
  const body=await shader(bodySource),cloth=await shader(clothSource);
  const pipeline=(module,entryPoint)=>device.createComputePipelineAsync({layout:'auto',compute:{module,entryPoint}});
  [pose,grid,project,contact,gauge]=await Promise.all([
   pipeline(body,'pose'),pipeline(body,'grid'),pipeline(cloth,'project'),
   pipeline(cloth,'contact'),pipeline(cloth,'gauge')]);
  depth=await device.createRenderPipelineAsync({layout:'auto',
   vertex:{module:body,entryPoint:'depth',buffers:[{arrayStride:16,attributes:[{shaderLocation:0,offset:0,format:'float32x4'}]}]},
   depthStencil:{format:'depth24plus',depthWriteEnabled:true,depthCompare:'less'}});
  texture=device.createTexture({size:[560,650],format:'depth24plus',usage:GPUTextureUsage.RENDER_ATTACHMENT});
  const error=await device.popErrorScope();
  if(error)throw error;
  return adapter.info.vendor+'/'+adapter.info.architecture;
 }
 const storage=U.STORAGE|U.COPY_DST|U.COPY_SRC;
 function buffer(owner,data,usage=storage){
  const size=typeof data==='number'?data:data.byteLength;
  const b=device.createBuffer({size,usage});
  owner.buffers.push(b);
  if(typeof data!=='number')device.queue.writeBuffer(b,0,data);
  return b;
 }
 function group(p,list){
  const entries=[];
  list.forEach((b,binding)=>{if(b)entries.push({binding,resource:{buffer:b}})});
  return device.createBindGroup({layout:p.getBindGroupLayout(0),entries});
 }
 function dispatch(pass,p,g,count){
  pass.setPipeline(p);
  pass.setBindGroup(0,g);
  pass.dispatchWorkgroups(Math.ceil(count/128));
 }
 function dispose(o){for(const b of o?.buffers||[])b.destroy()}
 function reset(m){
  dispose(scene);for(const l of lanes.values())dispose(l);lanes.clear();
  const s=scene={buffers:[],n:m.positions.length/3,f:m.faces.length/4};
  s.local=buffer(s,m.positions.byteLength);
  s.skin=buffer(s,m.weights);
  s.matrices=buffer(s,m.matrices.byteLength);
  s.body=buffer(s,16*s.n,storage|U.VERTEX);
  s.tri=buffer(s,m.faces,storage|U.INDEX);
  s.index=buffer(s,m.indices,U.COPY_DST|U.INDEX);
  s.heads=buffer(s,262144*4);
  s.links=buffer(s,2097152*8);
  s.meter=buffer(s,16);
  s.pose=group(pose,[s.local,s.skin,s.matrices,s.body]);
  s.grid=group(grid,[,,,s.body,s.tri,s.heads,s.links,s.meter]);
  s.read=buffer(s,16+s.n*16,U.MAP_READ|U.COPY_DST);
 }
 async function submit(cmd,read,m,len){
  device.queue.submit([cmd.finish()]);
  const validation=device.popErrorScope();
  await read.mapAsync(GPUMapMode.READ,0,16+len);
  try{
   const error=await validation;
   if(error||fault)throw error||fault;
   const range=read.getMappedRange(0,16+len);
   const counts=new Uint32Array(range,0,4);
   if(!counts[0]||counts[1])throw Error('Invalid collision grid '+counts);
   m.flag[1]=counts[0];m.flag[2]=counts[2];
   if(len)m.out.set(new Float32Array(range,16,len/4));
  }finally{read.unmap()}
 }
 async function update(m){
  device.pushErrorScope('validation');
  if(m.faces)reset(m);
  const s=scene;
  device.queue.writeBuffer(s.local,0,m.positions);
  device.queue.writeBuffer(s.matrices,0,m.matrices);
  const cmd=device.createCommandEncoder();
  cmd.clearBuffer(s.meter);cmd.clearBuffer(s.heads);
  const pass=cmd.beginComputePass();
  dispatch(pass,pose,s.pose,s.n);dispatch(pass,grid,s.grid,s.f);
  pass.end();
  if(m.out){
   const render=cmd.beginRenderPass({colorAttachments:[],depthStencilAttachment:{
    view:texture.createView(),depthLoadOp:'clear',depthClearValue:1,depthStoreOp:'store'}});
   render.setPipeline(depth);render.setVertexBuffer(0,s.body);render.setIndexBuffer(s.index,'uint32');
   render.drawIndexed(s.f*3);render.end();
   cmd.copyBufferToBuffer(s.body,0,s.read,16,s.n*16);
  }
  cmd.copyBufferToBuffer(s.meter,0,s.read,0,16);
  active=m.ticket;
  await submit(cmd,s.read,m,m.out?s.n*16:0);
 }
 function register(m){
  const s=scene,l={buffers:[],n:m.data.length/4};
  dispose(lanes.get(m.name));lanes.set(m.name,l);
  const a=l.a=buffer(l,m.data.byteLength),b=buffer(l,m.data.byteLength);
  const points=buffer(l,m.points),edges=buffer(l,m.edges);
  const lambda=l.lambda=buffer(l,m.edges.byteLength/4);
  l.guides=buffer(l,m.guide.byteLength);
  l.p=[group(project,[a,b,points,edges,lambda]),group(project,[b,a,points,edges,lambda])];
  l.c=group(contact,[a,b,points,,,s.body,s.tri,s.heads,s.links,s.meter]);
  l.g=group(gauge,[b,a,points,,,,,,,,l.guides]);
  l.read=buffer(l,16+m.data.byteLength,U.MAP_READ|U.COPY_DST);
 }
 async function solve(m){
  if(active!==m.ticket)throw Error('Stale cloth ticket');
  device.pushErrorScope('validation');
  if(m.points)register(m);
  const l=lanes.get(m.name);
  if(l.n*4!==m.data.length)throw Error('Cloth layout drift');
  device.queue.writeBuffer(l.a,0,m.data);
  device.queue.writeBuffer(l.guides,0,m.guide);
  const cmd=device.createCommandEncoder();
  cmd.clearBuffer(l.lambda);
  cmd.clearBuffer(scene.meter,8,4);
  const pass=cmd.beginComputePass();
  for(let r=0;r<3;r++){
   for(let j=0;j<8;j++)dispatch(pass,project,l.p[j&1],l.n);
   dispatch(pass,contact,l.c,l.n);
   dispatch(pass,gauge,l.g,l.n);
  }
  pass.end();
  cmd.copyBufferToBuffer(scene.meter,0,l.read,0,16);
  cmd.copyBufferToBuffer(l.a,0,l.read,16,m.data.byteLength);
  await submit(cmd,l.read,m,m.data.byteLength);
 }
 let chain=Promise.resolve();
 onmessage=({data:m})=>{
  chain=chain.then(async()=>{
   const start=performance.now();
   try{
    if(fault)throw fault;
    if(m.kind==='init')m.text.set(new TextEncoder().encode(await initialize()));
    else if(m.kind==='pose')await update(m);
    else await solve(m);
    m.flag[3]=Math.round((performance.now()-start)*1000);
    Atomics.store(m.flag,0,m.ticket);
   }catch(e){
    fault=e;
    m.text.set(new TextEncoder().encode(String(e.message||e)).slice(0,m.text.length-1));
    Atomics.store(m.flag,0,-m.ticket);
   }
  });
 };
}
