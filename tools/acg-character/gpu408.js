// Hardware compute bridge for the original WebGL fitting room. Only the
// current posed surfaces cross the bridge. No baked poses or clock changes.
function create408(source,mode) {
 const sleeve=mode===409||mode===411, skirt=mode===410||mode===411;
 if(!crossOriginIsolated||!navigator.gpu)throw Error('Isolated hardware WebGPU required');
 const url=URL.createObjectURL(new Blob([source],{type:'text/javascript'}));
 const worker=new Worker(url);
 URL.revokeObjectURL(url);
 const shared=(T,n)=>new T(new SharedArrayBuffer(n*T.BYTES_PER_ELEMENT));
 const stats={mode,ticks:0,bodyMs:0,joinMs:0,arms:0,legs:0,armMs:0,legMs:0,contact:0,
  armRetry:0,legRetry:0,rejected:0,strainRetry:0,maxSkinError:0,faces:0,armFaces:0,thighFaces:0,links:0,depth:0};
 let serial=1,frame=null,owner,bodyData,registered=new Map();
 function send(kind,ticket,input){
  const flag=shared(Int32Array,4),text=shared(Uint8Array,1024);
  worker.postMessage({kind,ticket,flag,text,...input});
  let consumed=false;
  return ()=>{
   if(consumed)throw Error('Duplicate 408 job');
   consumed=true;
   const start=performance.now();
   while(Atomics.load(flag,0)===0){
    if(performance.now()-start>15000){
     worker.terminate();
     throw Error('GPU timeout '+kind+' '+ticket);
    }
   }
   stats.joinMs+=performance.now()-start;
   const message=new TextDecoder().decode(text.slice()).split(String.fromCharCode(0))[0];
   if(flag[0]!==ticket)throw Error('GPU '+kind+' '+message);
   if(ticket!==serial)throw Error('Stale pose '+ticket);
   if(kind==='init')stats.adapter=message;
   else if(kind==='pose'){
    stats.bodyMs+=flag[3]*.001;stats.links=flag[1];stats.ticks++;
   }else{
    const arm=input.name!=='skirt';
    stats[arm?'arms':'legs']++;
    stats[arm?'armMs':'legMs']+=flag[3]*.001;
    stats.contact+=flag[2];
   }
  };
 }
 let boot=send('init',serial,{});
 function prepare(mesh,g,index){
  registered.clear();
  const a=g.attributes,n=a.position.count,j=a.skinIndex,w=a.skinWeight;
  const weights=new Uint32Array(n*8),floats=new Float32Array(weights.buffer);
  const region=new Uint8Array(n);
  for(let i=0;i<n;i++){
   let best=-1;
   for(let k=0;k<4;k++){
    const id=j.array[4*i+k],weight=w.array[4*i+k];
    weights[8*i+k]=id;floats[8*i+k+4]=weight;
    if(weight<=best)continue;
    best=weight;
    const name=mesh.skeleton.bones[id].name;
    region[i]=/UpperLeg/.test(name)?4:/UpperArm|LowerArm|ForeArm/.test(name)?(name.startsWith('Left')?1:2):0;
   }
  }
  const faces=[],indices=[];
  stats.armFaces=stats.thighFaces=0;
  for(let i=0;i<index.length;i+=3){
   const x=index[i],y=index[i+1],z=index[i+2],r=region[x]|region[y]|region[z];
   if(!r)continue;
   if(r&4)stats.thighFaces++;
   if(r&3)stats.armFaces++;
   faces.push(x,y,z,r);indices.push(x,y,z);
  }
  if(!stats.armFaces||!stats.thighFaces)throw Error('Missing contact mesh');
  stats.faces=faces.length/4;stats.points=n;
  return {mesh,g,index,j,w,jVersion:j.version,wVersion:w.version,
   positions:shared(Float32Array,n*3),matrices:shared(Float32Array,mesh.skeleton.bones.length*16),
   out:mode===408?shared(Float32Array,4*n):null,
   first:{weights,faces:new Uint32Array(faces),indices:new Uint32Array(indices)}};
 }
 function begin(view){
  if(boot){boot();boot=null}
  if(frame)throw Error('Unjoined body');
  const mesh=view.meshes.find(r=>r.mesh.userData.fittingOnlyLayer==='body').mesh;
  // The draw clone owns corrected knees and elbows. Its source owns the unmasked index.
  const g=mesh.geometry,idx=window.armSurface196(g.fittingSource||g);
  const {position,skinIndex,skinWeight}=g.attributes;
  const b=bodyData;
  if(!b||owner!==view||b.mesh!==mesh||b.g!==g||b.index!==idx||b.j!==skinIndex||b.w!==skinWeight||
      b.jVersion!==skinIndex.version||b.wVersion!==skinWeight.version){
   if(position.isInterleavedBufferAttribute||skinIndex.isInterleavedBufferAttribute||
      skinWeight.isInterleavedBufferAttribute||skinWeight.normalized)throw Error('Incompatible body layout');
   bodyData=prepare(mesh,g,idx);owner=view;
  }
  const {positions,matrices,first,out}=bodyData;
  const m=new THREE.Matrix4(),base=m.clone().multiplyMatrices(mesh.matrixWorld,mesh.bindMatrixInverse);
  const sk=mesh.skeleton;
  for(let i=0;i<sk.bones.length;i++){
   m.multiplyMatrices(sk.bones[i].matrixWorld,sk.boneInverses[i]).multiply(mesh.bindMatrix).premultiply(base);
   m.toArray(matrices,16*i);
  }
  positions.set(position.array);
  frame=send('pose',++serial,{positions,matrices,out,...first});bodyData.first=null;
 }
 function finish(){
  if(!frame)throw Error('No body pose');
  frame();frame=null;
  if(mode===408){
   const {mesh,g,out}=bodyData;
   const a=new THREE.Vector3(),b=a.clone();
   let peak=0;
   for(let i=0;i<g.attributes.position.count;i++){
    mesh.boneTransform(i,a.fromBufferAttribute(g.attributes.position,i)).applyMatrix4(mesh.matrixWorld);
    peak=Math.max(peak,a.distanceTo(b.fromArray(out,4*i)));
   }
   stats.depth++;
   if(!(peak<.00002))throw Error('World skin error '+peak);
   stats.maxSkinError=Math.max(stats.maxSkinError,peak);
  }
 }
 function build(name,panels){
  let count=0;
  const offsets=new Map();
  for(const s of panels){
   if(s.n%s.width||s.world.length!==s.n)throw Error('Invalid panel '+s.n);
   offsets.set(s,count);count+=2*s.n;
  }
  const points=new Uint32Array(4*count),adj=Array.from({length:count},()=>[]);
  function edge(a,b,len,alpha){
   if(!(len>=0&&Number.isFinite(len)))throw Error('Bad rest edge');
   adj[a].push([b,len,alpha]);adj[b].push([a,len,alpha]);
  }
  const arm=name!=='skirt';
  for(const s of panels){
   const {n,width:w,pattern:p}=s,base=offsets.get(s);
   for(let f=0;f<2;f++)for(let i=0;i<n;i++){
    const j=base+i+n*f,c=i%w;
    const cut=f?s.innerCut:p;
    const length=k=>cut[i].distanceTo(cut[k]);
    points[4*j+2]=arm?(name==='Left'?1:2):4;
    points[4*j+3]=base+i+n*(1-f);
    if(i>=w)edge(j-w,j,length(i-w),.003);
    if(c)edge(j-1,j,length(i-1),s.part==='Red skirt'?.65:.018);
    if(i>=w&&c)edge(j-w-1,j,length(i-w-1),2);
    if(i>=w&&c<w-1)edge(j-w+1,j,length(i-w+1),2);
    if(i>=2*w)edge(j-2*w,j,length(i-2*w),4);
    if(!arm&&s.next&&c===w-1){
     const k=i-w+1,t=offsets.get(s.next);
     if(t===undefined)throw Error('Missing panel neighbour');
     edge(j,t+n*f+k,cut[i].distanceTo((f?s.next.innerCut:s.next.pattern)[k]),-.12);
    }
    if(arm&&s===panels[0]&&(i<w||i>=n-w))edge(j,offsets.get(panels[1])+n*f+i,0,0);
   }
  }
  const edges=new Uint32Array(adj.reduce((n,a)=>n+a.length*4,0)),ef=new Float32Array(edges.buffer);
  let k=0;
  for(const [i,a] of adj.entries()){
   points[i*4]=k/4;
   for(const [j,len,alpha] of a){
    edges[k++]=i;edges[k++]=j;ef[k++]=len;ef[k++]=alpha;
   }
   points[i*4+1]=k/4;
  }
  return {keys:panels.map(s=>s.pattern),first:{points,edges},data:shared(Float32Array,4*count),
          guide:shared(Float32Array,4*count),out:shared(Float32Array,4*count)};
 }
 function submit(name,panels){
  if(!frame||!panels.length)throw Error('GPU solve without current support');
  let l=registered.get(name);
  if(!l||l.keys.length!==panels.length||panels.some((s,i)=>s.pattern!==l.keys[i])){
   l=build(name,panels);registered.set(name,l);
  }
  const {data,guide,out}=l;
  let j=0;
  for(const s of panels)for(let f=0;f<2;f++)for(let i=0;i<s.n;i++){
   const v=s.world[i],g=s.guide[i],d=s.gap[i];
   const pin=name==='skirt'?i<s.width:i<8*s.width||(i%s.width===0&&i<20*s.width);
   const sign=f?1:-1;
   const h=f?d:0;
   data[j]=v.x+h*g.x;data[j+1]=v.y+h*g.y;data[j+2]=v.z+h*g.z;data[j+3]=pin?0:1;
   guide[j]=sign*g.x;guide[j+1]=sign*g.y;guide[j+2]=sign*g.z;guide[j+3]=d;
   j+=4;
  }
  const join=send('solve',serial,{name,data,guide,out,...l.first});l.first=null;
  return ()=>{
   join();
   // Reject the complete proposal before editing any CPU surface. A local
   // projection beyond 30 mm is not a fine adjustment to the coarse solve.
   for(let i=0;i<out.length;i+=4){
    const dx=out[i]-data[i],dy=out[i+1]-data[i+1],dz=out[i+2]-data[i+2];
    if(!Number.isFinite(dx+dy+dz))throw Error('Nonfinite '+name+' proposal at '+i/4);
    if(dx*dx+dy*dy+dz*dz>.0009){stats.rejected++;return false}
   }
   let k=0;
   for(const s of panels){
    const delta=new THREE.Vector3();
    for(let i=0;i<s.n;i++){
     const a=k+i*4,b=a+s.n*4;
     if(data[a+3])s.world[i].fromArray(out,a);
     delta.fromArray(out,b).sub(s.world[i]);
     if(s.lining)s.lining[i].copy(s.world[i]).addScaledVector(delta.normalize(),s.gap[i]);
     else if(delta.lengthSq()>1e-15)s.guide[i].copy(delta).normalize();
    }
    k+=8*s.n;
   }
   return true;
  };
 }
 return {stats,begin,finish,submit,sleeve,skirt};
}
