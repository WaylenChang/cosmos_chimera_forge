// Materialize the small set of packed W edges actually requested by the user.
// Standalone clips retain ordinary glTF animation channels.
async function installW(pack,row){
 const meta=pack.parser.json.asset.extras;
 if(meta.revision!==32||meta.stage!=='SQW')throw Error('W 版本不符');
 const buffer=await pack.parser.getDependency('bufferView',meta.edgeView);
 const nodes=pack.parser.json.nodes;
 const stride=215+10*meta.props.length;
 for(const [id,e] of Object.entries(meta.edges)){
  const label=(e.mode==='out'?'收勢':e.mode==='in'?'入勢':e.swaps.length?'換握':'帶勢')+' → '+row.clips[e.last].label;
  const edge={...e,label,id,transition:true,combo:e.mode==='queue',event:{},duration:(e.frames-1)/120,working:row.clips[e.last].event.key,start:e.first,end:e.last};
  Object.defineProperty(row.clips,id,{value:edge,enumerable:false});
 }
 row.expand=id=>{
  const e=meta.edges[id];
  if(!e||T.AnimationClip.findByName(pack.animations,id))return;
  const n=1+(e.frames-1)*e.density,times=Float32Array.from({length:n},(_,i)=>i/(120*e.density));
  const x=new Float32Array(buffer,4*e.offset,n*stride),tracks=[];
  function put(node,prop,k,size){
   const values=new Float32Array(n*size);
   for(let i=0;i<n;i++)for(let j=0;j<size;j++)values[i*size+j]=x[i*stride+k+j];
   const Key=size===4?T.QuaternionKeyframeTrack:T.VectorKeyframeTrack;
   tracks.push(new Key(nodes[node].name+'.'+prop,times,values));
  }
  put(1,'position',0,3);
  for(let i=0;i<53;i++)put(i,'quaternion',3+4*i,4);
  for(let i=0;i<meta.props.length;i++){
   const k=215+10*i;
   put(54+i,'position',k,3);put(54+i,'quaternion',k+3,4);put(54+i,'scale',k+7,3);
  }
  pack.animations.push(new T.AnimationClip(id,(e.frames-1)/120,tracks));
 };
}
// Keep the V side on its own authored cut and resume frames, including its
// earlier roll markers. Never modify or time-stretch V to match the new cut.
function referenceW(v,time,advance=false){
 const ref=flow.ref,from=ref.startV||0;
 const id='sq_'+S.role+'__'+flow.destination;
 const cut=flow.combo?v.row.clips[id]:null;
 const cur=v.row.clips[S.role],stop=cut?cut.depart:cur.frames-1;
 const length=(stop-from)/120;
 if(advance){
  ref.startV=cut?cut.resume:0;
  ref.offset.add(new T.Vector3().fromArray((cut||cur).delta));
  return;
 }
 const edge=cut&&time>=length;
 const clip=edge?cut:cur;
 bindPart(v,edge?id:S.role);
 v.root.position.copy(ref.offset);
 v.el.querySelector('p').textContent=clip.label;
 return [edge?Math.min(clip.duration,time-length):Math.min(stop/120,time+from/120),clip.duration];
}
