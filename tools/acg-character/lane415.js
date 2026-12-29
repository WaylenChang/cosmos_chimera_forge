// One synchronous consumer per private mailbox. Each garment owner has its own
// integrator. Do not read a worker output until its matching step is published.
// Rest-space hair masks are constant across steps. Keep the original
// four spring nodes, the radial projection and the crown weights.
const hairMasks415=new WeakMap();
function hair415(p,rest,weights,nodes){
 let table=hairMasks415.get(rest);
 if(!table){
  table=new Float64Array(rest.count*6);
  const S=THREE.MathUtils.smoothstep;
  for(let i=0;i<rest.count;i++){
   const x=rest.getX(i),y=(rest.getY(i)-1.535)*.82,z=rest.getZ(i);
   const l=Math.sqrt(x*x+y*y+z*z),k=6*i;
   table[k]=S(x,-.085,.085);table[k+1]=S(z,-.087,.056);
   table[k+2]=x/(l||1);table[k+3]=y/(l||1);table[k+4]=z/(l||1);
   table[k+5]=1-S(l,.096-.005,.096+.041);
  }
  hairMasks415.set(rest,table);
 }
 const [a,b,c,d]=nodes.map(n=>n.local),v=new THREE.Vector3(),u=v.clone(),n=v.clone();
 for(let i=0;i<rest.count;i++){
  const k=i*6,l=table[k],f=table[k+1];
  v.copy(a).lerp(b,f).lerp(u.copy(c).lerp(d,f),l);
  n.fromArray(table,k+2);
  u.fromBufferAttribute(rest,i).addScaledVector(v,weights[i]).addScaledVector(n,-weights[i]*table[k+5]*v.dot(n));
  p.setXYZ(i,u.x,u.y,u.z);
 }
 p.needsUpdate=true;
}
const live415=window.live415={};
const shared415=(n,T=Float64Array)=>new T(new SharedArrayBuffer(n*T.BYTES_PER_ELEMENT));
function lane415(kind,view,items,anchor){
 const body=view.meshes.find(e=>e.mesh.userData.fittingOnlyLayer==='body').mesh;
 const sk=body.skeleton,owner=sk.bones;
 const all=[...items,{m:body},...(anchor?[{m:anchor}]:[])];
 const bones=shared415(owner.length*16),flag=shared415(260,Int32Array),phases=shared415(8);
 const packet=all.map(({m,source},i)=>{
  if(m.skeleton!==sk)throw Error('Unexpected garment skeleton '+m.name);
  const a=m.geometry.attributes,src=source?.attributes.position??m.geometry.kneeSource?.attributes.position??a.position;
  return {name:m.name,part:m.userData.studyPart,rest:src.array,cut:m.geometry.userData.cut156?.array,
   ids:a.skinIndex.array,w:a.skinWeight.array,bind:m.bindMatrix.elements,
   transform:shared415(32),pos:i<items.length||m===anchor?shared415(3*a.position.count,Float32Array):null,
   index:kind==='waist'&&i<items.length?m.geometry.index.array:null};
 });
 const valid=all.map(({m})=>{
  const g=m.geometry,{skinIndex:i,skinWeight:w,position:p}=g.attributes,iv=i.version,wv=w.version;
  return ()=>m.geometry===g&&m.skeleton===sk&&i===g.attributes.skinIndex&&i.version===iv&&
   w===g.attributes.skinWeight&&w.version===wv&&p===g.attributes.position;
 });
 const worker=pool415.get(kind);
 if(!worker)throw Error('Missing garment worker');
 const stats=live415[kind]??={sent:0,done:0,wait:0,work:0,phases:Array(8).fill(0),errors:0};
 worker.onerror=e=>console.error(kind,e.message,e.lineno);
 const config={kind,bones,packet,names:owner.map(b=>b.name),inverse:sk.boneInverses.map(b=>b.elements),
  three:new URL('/vendor/three.min.js',location.href).href,phases};
 const input=shared415(1);
 let ticket=0,dead=false;
 function submit(dt){
  if(dead||Atomics.load(flag,0)||!valid.every(f=>f()))throw Error('Invalid '+kind+' assignment '+ticket+' '+flag[0]+' '+valid.findIndex(f=>!f()));
  for(let i=0;i<owner.length;i++)owner[i].matrixWorld.toArray(bones,i*16);
  all.forEach(({m},i)=>{
   const a=packet[i];
   m.bindMatrixInverse.toArray(a.transform);
   m.matrixWorld.toArray(a.transform,16);
   if(a.pos)a.pos.set(m.geometry.attributes.position.array);
  });
  const id=++ticket;
  input[0]=dt;
  Atomics.store(flag,0,id);
  if(id===1)worker.postMessage({flag,input,config});
  else Atomics.notify(flag,0);
  stats.sent++;
  return ()=>{
   const start=performance.now();
   let spins=0;
   while(Atomics.load(flag,0)!==-id){
    if(++spins%4096)continue;
    if(Atomics.load(flag,1)||performance.now()-start>10000){
     dead=true;worker.terminate();stats.errors++;
     throw Error('Incomplete '+kind+' job '+id+' '+String.fromCharCode(...flag.slice(2)));
    }
   }
   stats.wait+=performance.now()-start;
   stats.work+=phases[0];stats.done++;
   for(let j=0;j<phases.length;j++)stats.phases[j]+=phases[j];
   if(!valid.every(f=>f()))throw Error('Changed '+kind+' owner');
   items.forEach(({geo},i)=>{
    geo.attributes.position.array.set(packet[i].pos);
    geo.attributes.position.needsUpdate=true;
   });
   Atomics.store(flag,0,0);
  };
 }
 return {valid:()=>valid.every(f=>f()),submit,close(){
  if(dead)return;
  dead=true;
  Atomics.store(flag,0,-2147483648);
  Atomics.notify(flag,0);
 }};
}

// The same posed fabric drives both the strap profile and inter-row tests.
// Splat samples in the unwrapped chest coordinates used by the 414 raster.
function chest415(cloth,frame,cache,project95){
 const W=112,H=216,scale=200,field=new Float32Array(W*H),p=new THREE.Vector3();
 function read(v){
  const y=v.y-1.25,z=v.z;
  const row=y>0?.15*Math.atan2(z,y):Math.sign(z)*(.15*Math.PI/2-y);
  return W*(Math.floor(H/2+row*scale))+Math.floor(W/2+v.x*scale);
 }
 for(const {m,used} of cloth){
  if(!m.visible||!m.parent.visible)continue;
  const skin=project95(m,cache);
  const samples=m.geometry.userData.bands415??=Uint32Array.from(used).filter((i,j)=>j%6===0);
  for(const i of samples){
   skin(i,p).applyMatrix4(m.matrixWorld).applyMatrix4(frame);
   if(Math.abs(p.x)>.205||p.y<1.025)continue;
   const at=read(p),r=Math.sqrt(p.z*p.z+Math.max(0,p.y-1.25)**2);
   if(r>field[at])field[at]=r;
  }
 }
 return v=>{
  const k=read(v);
  let r=0;
  for(let j=-1;j<=1;j++)for(let i=-1;i<=1;i++){
   const value=field[k+W*j+i]-.0011*(i*i+j*j);
   if(value>r)r=value;
  }
  return r;
 };
}


const face415=(()=>{
 const wasm=new WebAssembly.Instance(new WebAssembly.Module(Uint8Array.from(
 atob('BINARY415'),c=>c.charCodeAt(0))),{env:{angle:Math.atan2}}).exports;
 const memory=wasm.memory.buffer;
 const xyz=new Float32Array(memory,wasm.ptr415(0),126000);
 const indices=new Uint32Array(memory,wasm.normal415(-1,0),252000);
 return (v,a,ids)=>{
  if(v.length>xyz.length||ids.length>indices.length)return false;
  xyz.set(v);indices.set(ids);
  const ptr=wasm.normal415(v.length/3,ids.length);
  a.set(new Float32Array(memory,ptr,v.length));
  return true;
 };
})();
