// The mount is private to a single worker. Only complete, current poses
// cross this boundary. Rebuild when a garment or its skin changes.
const window=self;
let run415,measures;
function mount415({kind,three,bones,packet,names,inverse,phases}){
 if(!self.THREE)importScripts(three);
 measures=phases;
 const M=THREE.Matrix4;
 const skeleton={bones:names.map(name=>({name,matrixWorld:new M()})),
  boneInverses:inverse.map(a=>new M().fromArray(a))};
 const items=packet.map(({name,part,rest,cut,ids,w,bind,pos,index})=>{
  const attr=(a,n)=>new THREE.BufferAttribute(a,n);
  const source={attributes:{position:attr(rest,3)}};
  const geo={attributes:{position:attr(pos||rest,3),skinIndex:attr(ids,4),skinWeight:attr(w,4)},
   index:index&&attr(index,1),userData:{cut156:cut?attr(cut,3):source.attributes.position}};
  const m={name,userData:{studyPart:part},parent:{visible:true},visible:true,geometry:geo,skeleton,bindMatrix:new M().fromArray(bind),
    bindMatrixInverse:new M(),matrixWorld:new M()};
  m.boneTransform=project95(m,new Map());
  return {mesh:m,m,geo,source};
 });
 const view={meshes:items};
 const body=items[packet.length-(kind==='waist'?1:2)].m;
 body.userData.fittingOnlyLayer='body';
 const palette=names.map(()=>new M());
 const cache=new Map([[skeleton,palette]]);
 for(const t of items)t.m.boneTransform=project95(t.m,cache);
 const update=()=>{
  for(let i=0;i<names.length;i++)skeleton.bones[i].matrixWorld.fromArray(bones,16*i);
  for(let j=0;j<names.length;j++)palette[j].multiplyMatrices(skeleton.bones[j].matrixWorld,skeleton.boneInverses[j]);
  for(let i=0;i<items.length;i++){
   const m=items[i].m;
   m.matrixWorld.fromArray(packet[i].transform,16);
   m.bindMatrixInverse.fromArray(packet[i].transform);

  }
 };
 update();
 const step=kind==='waist'?lower415(items.slice(0,-1),view):upper415(items.slice(0,2),view,kind);
 return dt=>{update();step(dt)};
}
self.onmessage=({data:{config,flag,input}})=>{
 try{
  run415=mount415(config);
  for(let id=1;;id++){
   // Observe and sleep on the same value so an early submit cannot be lost.
   for(;;){
    const state=Atomics.load(flag,0);
    if(state===-2147483648)return;
    if(state>0)break;
    Atomics.wait(flag,0,state);
   }
   const dt=input[0];
  if(Atomics.load(flag,0)!==id)throw Error('Stale input');
  const start=performance.now();
  run415(dt);
  measures[0]=performance.now()-start;
  Atomics.store(flag,0,-id);
  }
  }catch(e){
  for(let i=0;i<Math.min(e.stack.length,flag.length-2);i++)flag[2+i]=e.stack.charCodeAt(i);
  Atomics.store(flag,1,1);throw e
 }
};

function upper415(silk,view,kind){
 const {kernel,map}=grid415(),data=map(0,28044,Float32Array);
 window.batch98={fit(buffer,rest,width){
  if(width!==57||buffer.length!==14022)throw Error('Unexpected sleeve topology');
  data.set(buffer);data.set(rest,buffer.length);
  kernel.fit415();buffer.set(data.subarray(0,14022));
 }};
 const support=support73(view,'arm' ,kind==='Left'?1:-1);
 let solve;
 return dt=>{
  const t=performance.now();
  support.update();
  for(const q of silk)support.fit(q.mesh,q.geo.attributes.position,.014);
  solve??=sleevePanels(silk,view);
  measures[1]=performance.now()-t;
  solve(dt);
 };
}

// Compute skinning only for the material stations used by the dynamic
// support. Interpolate the displacement in garment coordinates.
function frames415(nodes,pieces){
 const frames=new Set(nodes.map(n=>n.frame));
 const sk=pieces[0].t.m.skeleton, bones=sk.bones.map(()=>new THREE.Matrix4());
 const groups=[];
 for(const {t,table,skinIndex,skinWeight} of pieces){
  const ids=skinIndex.array,weights=skinWeight.array,rows=[],palette=new Map();
  for(const q of table.values()){
   if(!frames.has(q))continue;
   const blend=[];
   for(let j=q.offset;j<q.offset+4;j++){
    if(!weights[j])continue;
    const id=ids[j];
    if(!palette.has(id))palette.set(id,new THREE.Matrix4());
    blend.push({a:palette.get(id).elements,w:weights[j]});
   }
   rows.push({q,blend});
  }
  if(rows.length)groups.push({m:t.m,palette,rows});
 }
 const used=[...new Set(groups.flatMap(g=>[...g.palette.keys()]))];
 const outer=new THREE.Matrix4();
 return ()=>{
  for(const k of used)bones[k].multiplyMatrices(sk.bones[k].matrixWorld,sk.boneInverses[k]);
  for(let j=0;j<groups.length;j++){
   const {m,palette,rows}=groups[j];
   outer.multiplyMatrices(m.matrixWorld,m.bindMatrixInverse);
   for(const [id,f] of palette)f.multiplyMatrices(outer,bones[id]).multiply(m.bindMatrix);
   for(let r=0;r<rows.length;r++){
    const {q,blend}=rows[r],dst=q.m.elements,first=blend[0];
    for(let k=0;k<16;k++)dst[k]=first.a[k]*first.w;
    for(let z=1;z<blend.length;z++){
     const {a,w}=blend[z];
     for(let k=0;k<16;k++)dst[k]+=a[k]*w;
    }
    q.inv.setFromMatrix4(q.m);
    if(Math.abs(q.inv.determinant())<1e-9)throw Error('Singular material support');
    q.inv.invert();
   }
  }
 };
}

function lower415(items,view){
 const legs=support73(view,'legs',1),cuts=cuts413(items.filter(t=>!/^(Hem_piping|Embroidered_crest)/.test(t.m.name))),seams=seam415(items);
 const finish=finishWaist415(items,legs);
 return dt=>{
  const t=performance.now();
  legs.advance318();
  const a=performance.now(),support=[],moving=[];measures[5]=measures[6]=0;
  for(const solve of cuts)solve(dt,legs,support,moving,new Map());
  const b=performance.now();
  finish();
  const c=performance.now();
  seams();
  measures[1]=a-t;measures[2]=b-a;measures[3]=c-b;measures[4]=performance.now()-c;
 };
}

// Bind each piece of piping to its own moving cut once. At run time gather
// vertex displacements only from that cut, including the two ends of a pleat.
function seam415(items){
 const panels=items.filter(t=>[570,1458].includes(t.source.attributes.position.count));
 const trim=items.filter(t=>/^(Hem_piping|Embroidered_crest)/.test(t.m.name));
 const a=new THREE.Vector3(),b=a.clone(),c=a.clone();
 const read=(p,i,out)=>out.fromBufferAttribute(p,i);
 const bindings=trim.map(t=>{
  const p=t.source.attributes.position;
  let owner,best=Infinity;
  for(const q of panels){
   if(t.m.userData.studyPart!==q.m.userData.studyPart)continue;
   const cut=q.source.attributes.position,w=cut.count===570?15:27;
   let score=0;
   for(let i=0;i<p.count;i+=8){
    read(p,i,a);
    let closest=Infinity;
    for(let j=cut.count/2-w;j<cut.count/2;j++)closest=Math.min(closest,read(cut,j,b).distanceToSquared(a));
    score+=closest;
   }
   if(score<best){best=score;owner=q}
  }
  if(!owner)throw Error('Missing seam support '+t.m.name);
  const cut=owner.source.attributes.position,ix=owner.geo.index.array,tri=new THREE.Triangle();
  const ids=new Uint32Array(p.count*3),weights=new Float32Array(ids.length);
  for(let i=0;i<p.count;i++){
   read(p,i,a);let distance=Infinity;
   for(let k=0;k<ix.length;k+=3){
    if(Math.max(ix[k],ix[k+1],ix[k+2])>=cut.count/2)continue;
    read(cut,ix[k],tri.a);read(cut,ix[k+1],tri.b);read(cut,ix[k+2],tri.c);
    const d=tri.closestPointToPoint(a,b).distanceToSquared(a);
    if(d>=distance||tri.getArea()<1e-12)continue;
    distance=d;
    tri.getBarycoord(b,c).toArray(weights,3*i);
    ids.set(ix.subarray(k,k+3),3*i);
   }
   if(!Number.isFinite(distance))throw Error('No exterior support');
  }
  return {dst:t.geo.attributes.position.array,src:p.array,base:cut.array,
   live:owner.geo.attributes.position.array,ids,weights};
 });
 return ()=>{
  for(const {dst,src,base,live,ids,weights} of bindings)for(let i=0;i<ids.length;i+=3){
   const x=3*ids[i],y=3*ids[i+1],z=3*ids[i+2];
   for(let j=0;j<3;j++)dst[i+j]=src[i+j]+weights[i]*(live[x+j]-base[x+j])+
    weights[i+1]*(live[y+j]-base[y+j])+weights[i+2]*(live[z+j]-base[z+j]);
  }
 };
}

// The fast surface fit sees the posed skeleton of the current step. Cache
// topology and cut lengths, never deformed points from a previous action.
function grid415(){
 const kernel=new WebAssembly.Instance(new WebAssembly.Module(Uint8Array.from(
  atob('BINARY415'),c=>c.charCodeAt(0))),{env:{angle:Math.atan2}}).exports;
 const buffer=kernel.memory.buffer;
 const map=(id,n,type=Float64Array)=>new type(buffer,kernel.ptr415(id),n);
 return {kernel,map};
}
function finishSilk415(rest,joints){
 const {kernel,map}=grid415(),n=2337,xyz=map(5,6*n),pattern=map(6,6*n),arm=map(7,9);
 let init=true;
 function store(grid,buffer){
  for(let f=0;f<2;f++)for(let i=0;i<n;i++)grid[f][i].toArray(buffer,3*(f*n+i));
 }
 store(rest,pattern);
 return grid=>{
  for(let i=0;i<3;i++)joints[i].at.toArray(arm,3*i);
  store(grid,xyz);
  kernel.silk415(+init);init=false;
  for(let f=0;f<2;f++)for(let i=0;i<n;i++)grid[f][i].fromArray(xyz,3*(f*n+i));
 };
}
function finishWaist415(items,legs){
 const {kernel,map}=grid415(),tmp=new THREE.Matrix4(),world=new THREE.Matrix4();
 const ids=map(1,11*42000,Int32Array),data=map(1,11*42000,Float32Array);
 const packed=map(0,3*42000,Float32Array),matrices=map(2,16*512);
 const field=map(3,4160,Float32Array),liner=map(4,4160,Float32Array);
 let count=0,init=true;
 const panels=[];
 const hips=map(8,12),v=new THREE.Vector3();
 const bones=items[0].m.skeleton.bones;
 const thighs=['LeftUpperLeg','LeftLowerLeg','RightUpperLeg','RightLowerLeg'].map(n=>bones.find(b=>b.name===n));
 for(const {m,geo} of items){
  const {position:p,skinIndex:si,skinWeight:sw}=geo.attributes;
  const w=p.count===570?15:p.count===1458?27:/^(Pennant|Prayer_slip)/.test(m.name)?4:0;
  if(!w)continue;
  const cut=geo.userData.cut156;
  if(count+p.count>42000||p.count%(2*w)!==0)throw Error('Grid layout '+m.name);
  for(let i=0;i<p.count;i++){
   const k=11*(count+i);
   for(let t=0;t<4;t++){ids[k+t]=si.array[4*i+t];data[k+t+4]=sw.array[4*i+t]}
   for(let t=0;t<3;t++)data[k+t+8]=cut.array[3*i+t];
  }
  const gap=m.userData.studyPart==='Red skirt'?.012:m.userData.studyPart==='Over skirt'?.025:.035;
  panels.push({p,w,m,offset:count,gap,used:[...new Set(si.array)]});count+=p.count;
 }
 panels.sort((a,b)=>a.gap-b.gap);
 return ()=>{
  field.set(legs.field);liner.fill(0);
  for(let k=0;k<4;k++)v.setFromMatrixPosition(thighs[k].matrixWorld).applyMatrix4(legs.inv).toArray(hips,3*k);
  for(const {p,w,m,offset,gap,used} of panels){
   world.multiplyMatrices(legs.inv,m.matrixWorld).multiply(m.bindMatrixInverse);
   for(const id of used)tmp.multiplyMatrices(world,legs.bones[id]).multiply(m.bindMatrix).toArray(matrices,id*16);
   packed.set(p.array,3*offset);
   kernel.waist415(offset,p.count/2,w,gap,+init);
   p.array.set(packed.subarray(3*offset,3*(offset+p.count)));
  }
  init=false;
 };
}
