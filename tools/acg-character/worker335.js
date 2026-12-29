function worker335(){
 let solve,data;
 function prepare(config){
  importScripts(config.three);
  const V=THREE.Vector3,W=57,N=W*41,side=config.side;
  const smooth26=(a,b,x)=>THREE.MathUtils.smoothstep(x,a,b);
  const cloth331=new WebAssembly.Instance(config.module330).exports;
  const silk=config.source.map(array=>({source:{attributes:{position:new THREE.BufferAttribute(array,3)}}}));
  const rest=silk.map(q=>Array.from({length:N},(_,i)=>new V().fromBufferAttribute(q.source.attributes.position,i)));
  const draw154=rest.map(face=>face.map(()=>new V()));
  const panels=rest.map((face,f)=>({refs:face.map((_,i)=>{
   const start=12*(f*N+i);
   return {m:{elements:data.refs.subarray(start,start+12)}};
  })}));
  const joints=Array.from({length:3},()=>({at:new V()}));
  const segments=[0,1].map(i=>({i,axis:new V(),origin:joints[i].at}));
  const along=new V(),fore=new V(),across=new V(),inside=new V(),u=new V(),axis164=new V();
  const ids172=config.upper,points=new Map(config.ids.map((id,i)=>[id,i*3]));
  function index(id){
   const j=points.get(id);
   if(j===undefined)throw Error('Missing arm support');
   return j;
  }
  const attr172={position:{getX:i=>data.points[index(i)],getY:i=>data.points[index(i)+1],getZ:i=>data.points[index(i)+2]}};
  const body172={matrixWorld:new THREE.Matrix4(),boneTransform:(i,v)=>v};
  const trace163=()=>{};
  // SOLVER335
  return ()=>{
   const begin=performance.now();
   const folds=window.foldStats330.jobs,shells=window.shellStats333.jobs;
   for(let i=0;i<3;i++)joints[i].at.fromArray(data.pose,i*3);
   for(const seg of segments){
    seg.axis.subVectors(joints[seg.i+1].at,seg.origin);seg.inv=1/seg.axis.lengthSq();
   }
   along.fromArray(data.pose,9);fore.fromArray(data.pose,12);across.fromArray(data.pose,15);axis164.fromArray(data.pose,18);
   read335(data.pre,draw154);
   contact196.invalidate();binned226=false;seed215=!!data.pose[21];routed162=false;
   if(seed215)read335(data.prior,prior215);
   // CURRENT335
   store335(data.out,draw154);store335(data.dir,dirs172);store335(data.support,support242);
   if(window.foldStats330.fallback||window.shellStats333.fallback)throw Error('Fine solve fallback');
   data.flag[1]=+valid215;data.flag[2]=window.foldStats330.jobs-folds;data.flag[3]=window.shellStats333.jobs-shells;
   data.pose[22]=performance.now()-begin;
  };
 }
 self.onmessage=({data:{ticket,config}})=>{
  if(config)data=buffers335(2337,config.ids.length,config.storage);
  if(Atomics.compareExchange(data.flag,0,ticket,ticket+0x40000000)!==ticket)return;
  try{
   if(config)solve=prepare(config);
   solve();
   Atomics.store(data.flag,0,-ticket);
  }catch(error){
   Atomics.store(data.flag,0,-2147483648);
   throw error;
  }
 };
}
