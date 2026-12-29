const fs=require('node:fs'),assert=require('node:assert/strict'),THREE=require('../../vendor/three.min.js');
const root=__dirname+'/../../Art/_incoming/astraArt18/fitting/',V=THREE.Vector3,N=2337;
const room=process.argv.includes('--401')?'perf401':'perf391';
const wasm=new WebAssembly.Instance(new WebAssembly.Module(fs.readFileSync(root+room+'/strip329.wasm'))).exports;
const load=id=>fs.readFileSync(root+id+'/studio.js','utf8');
const ref=load('release-326'),src=load(room),window={sleeveStats335:{rows:0,panels375:0,packed401:0}};
function part(s,a,b){const i=s.indexOf(a),j=s.indexOf(b,i);assert(i>=0&&j>i,a);return s.slice(i,j)}
const setup='const smooth26=THREE.MathUtils.smoothstep,sleeveMaterial=(_,panels)=>panels;'+
 part(ref,'function loft156(','// Resolve residual webbing');
const original=Function('THREE',setup+part(ref,'function sleevePanels(','function motion88(')+
 'return {build:sleevePanels,write(silk,panels,draw154,dirs172){'+
 'const W=57,N=41*W,d=new THREE.Vector3(),air=d.clone(),u=d.clone(),wind=d.clone(),sheets=[[],[]];'+
 part(ref,'  for(const [f,{position,refs,base}] of panels.entries()){','\n }\n return advance;')+
 '}};')(THREE);
const compile=src=>Function('THREE','window','cloth331',setup+part(src,'const waistRows357=','// Topology belongs')+
 part(src,'function write391(','function motion88(')+'return {build:sleevePanels,write:write391,loft:loft156};')(THREE,window,wasm);
const fast=compile(src);
const sk=new THREE.Skeleton(Array.from({length:10},()=>new THREE.Bone()));
function make(f){
 const mesh=new THREE.SkinnedMesh(),geo=mesh.geometry;mesh.skeleton=sk;
 mesh.bindMatrix.makeRotationX(.4*f+.2);mesh.bindMatrixInverse.copy(mesh.bindMatrix).invert();
 const pos=new THREE.Float32BufferAttribute(Array.from({length:6*N},(_,i)=>.2*Math.sin(i*.03+f)),3);
 const ids=new THREE.Uint16BufferAttribute(Array.from({length:8*N},(_,i)=>(i*3+f)%10),4);
 const w=new THREE.Float32BufferAttribute(new Float32Array(8*N),4);
 for(let i=0;i<2*N;i++){const a=f?(i+1)/(3*N):.34;w.setXYZW(i,a,0,1-a,0)}
 geo.setAttribute('position',pos).setAttribute('skinIndex',ids).setAttribute('skinWeight',w);
 return {mesh,geo,source:geo.clone()};
}
const a=[make(0),make(1)],b=[make(0),make(1)],left=original.build(a),right=fast.build(b);
const gauge=b.map(({source:{attributes:{position:p}}})=>Array.from({length:N},(_,i)=>
 new V().fromBufferAttribute(p,i).distanceTo(new V().fromBufferAttribute(p,i+N))+fast.loft(Math.floor(i/57),i%57)));
for(let k=0;k<10;k++){
 sk.bones.forEach((bone,i)=>bone.matrixWorld.makeRotationZ(.012*i*k).setPosition(i*.1,k*.1,.2));
 const pose=new Map(),draw=[],dirs=[];
 for(let f=0;f<2;f++){
  for(const m of [a[f],b[f]])m.mesh.matrixWorld.makeRotationY(k*.06+f);
  left[f].read();right[f].read(pose);
  assert.deepEqual(left[f].p,right[f].p);
  if(room==='perf401')for(let i=0;i<2*N;i++){
   const x=left[f].refs[i],y=right[f].refs[i];
   assert.deepEqual(x.m.elements,Array.from(y.m.elements));
   assert.deepEqual(x.inv.elements,Array.from(y.inv.elements));
  }
  draw[f]=left[f].p.map((v,i)=>v.clone().addScalar(.001*Math.cos(i+k)));
  dirs[f]=draw[f].map((v,i)=>i%39?v.clone().normalize():new V());
  for(const q of right[f].base)q.setScalar(100);
  fast.write(right[f],draw[f],dirs[f],gauge[f],new V(),new V(),new V());
 }
 original.write(a,left,draw,dirs);
 for(let f=0;f<2;f++)assert.deepEqual(left[f].position.array,right[f].position.array);
}
console.log('Exact sleeve writes',10*4*N,window.sleeveStats335);
if(room==='perf401'){
 assert.equal(window.sleeveStats335.rows,window.sleeveStats335.packed401);
 for(let f=0;f<2;f++){
  left[f].read();right[f].read(null);
  assert.deepEqual(left[f].p,right[f].p);
 }
}

if(process.argv.includes('--time')){
 const control=compile(load('perf392'));
 const cases=[control,fast].map(fn=>{
  const pieces=[make(0),make(1)],panels=fn.build(pieces);
  const draw=panels.map(q=>q.p.map((_,i)=>new V(Math.sin(i),.3,.1)));
  const dirs=draw.map(row=>row.map(v=>v.clone().normalize()));
  const u=new V(),air=new V(),wind=new V();
  return (steps)=>{
   let read=0,write=0;
   for(let k=0;k<steps;k++){
    sk.bones.forEach((bone,i)=>bone.matrixWorld.makeRotationZ(.001*i*k).setPosition(i*.1,k*.001,.2));
    for(const [i,m] of pieces.entries())panels[i].position.array.set(m.source.attributes.position.array);
    const start=performance.now(),pose=new Map();
    for(const p of panels)p.read(pose);
    const mid=performance.now();
    for(let i=0;i<2;i++)fn.write(panels[i],draw[i],dirs[i],gauge[i],u,air,wind);
    read+=mid-start;write+=performance.now()-mid;
   }
   return [read,write];
  };
 });
 const result=[[0,0],[0,0]];
 for(const run of cases)run(60);
 for(const index of [0,1,1,0,1,0,0,1]){
  const sample=cases[index](100);
  console.log(index?room:'perf392',sample);
  sample.forEach((t,k)=>result[index][k]+=t);
 }
 console.log('400 two-panel reads and writes',result);
}
