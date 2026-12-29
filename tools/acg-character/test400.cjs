const assert=require('node:assert/strict'),fs=require('node:fs'),THREE=require('../../vendor/three.min.js');
const root=__dirname+'/../../Art/_incoming/astraArt18/fitting/';
function section(room,a,b){
 const s=fs.readFileSync(root+room+'/studio.js','utf8');
 const i=s.indexOf(a),j=s.indexOf(b,i);
 assert(i>=0&&j>i);return s.slice(i,j);
}
const wasm=new WebAssembly.Instance(new WebAssembly.Module(fs.readFileSync(root+'perf400/strip329.wasm'))).exports;
const M=THREE.Matrix4;
const sk=new THREE.Skeleton(Array.from({length:12},()=>new THREE.Bone()));
const meshes=Array.from({length:3},(_,i)=>{
 const m=new THREE.SkinnedMesh();m.skeleton=sk;
 m.bindMatrix.makeRotationX(.17+i).setPosition(i,.15,.6);
 m.bindMatrixInverse.copy(m.bindMatrix).invert();
 m.matrixWorld.makeRotationZ(.83*i);
 return m;
});
const n=4096;
const w=new THREE.Float32BufferAttribute(Array.from({length:n*4},(_,i)=>(i%7)/20),4);
const ids=new THREE.Uint16BufferAttribute(Array.from({length:n*4},(_,i)=>(i*7)%12),4);
const env={waistStats351:{rows:0,forward400:0,packed400:0,used400:0,written384:0}};
const [frames,write]=Function('cloth331','window','THREE',section('perf400','const waistRows357=','function skirtMaterial(')+'\nreturn [frames357,write384]')(wasm,env,THREE);
const ref=section('release-326','   outer.multiplyMatrices(m.matrixWorld,m.bindMatrixInverse);\n   for(const {offset,m:frame,inv} of table.values()){','\n  }\n  for(const q of nodes)');
const control=Function('m','table','skinIndex','skinWeight','outer','bone',ref);
const rows=()=>new Map(Array.from({length:n},(_,i)=>[i,{offset:4*i,m:new M(),inv:new THREE.Matrix3()}]));
const a=rows(),b=rows(),outer=new M(),bone=new M();
b.inv400=new Float64Array(9*n);
for(let i=0;i<n;i++)b.get(i).node400=i%13===0;
for(let j=0;j<9;j++){
 const pose=new Map();
 for(const [i,q] of sk.bones.entries())q.matrixWorld.makeRotationY(i*.13+j*.008).setPosition(j*.002,i*.03,i*.05);
 w.array[0]=.001*j;
 for(const mesh of meshes){
  mesh.matrixWorld.makeRotationZ(.071*j);
  control(mesh,a,ids,w,outer,bone);
  frames(pose,mesh,b,ids,w,outer,bone);
  for(let i=0;i<n;i++){
   if(b.get(i).node400)assert.deepStrictEqual(a.get(i).m.elements,b.get(i).m.elements);
   assert.deepStrictEqual(a.get(i).inv.elements,Array.from(b.inv400.subarray(9*i,9*i+9)));
  }
 }
}
assert.equal(env.waistStats351.packed400,27*n);
assert.equal(env.waistStats351.forward400,27*Math.ceil(n/13));
w.array.fill(0,0,4);
assert.throws(()=>control(meshes[0],a,ids,w,outer,bone),/Singular waist support/);
assert.throws(()=>frames(new Map(),meshes[0],b,ids,w,outer,bone),/Singular waist support/);
console.log('Exact node frames and packed inverses',27*n);
{
const src=fs.readFileSync(root+'release-326/studio.js','utf8');
const i=src.indexOf('  for(const {map,p,t} of pieces){'),end=src.indexOf('   t.dirty=true;p.needsUpdate=true;',i);
assert(i>0&&end>i);
const ref=Function('V','pieces','nodes','columns','closed','const delta=new V(),tmp=new V();'+src.slice(i,end)+'}');
const V=THREE.Vector3,vec=i=>new V(Math.sin(i),Math.cos(i),i*.0002);
let written=0;
for(const closed of [false,true])for(const n of [1,4096,8301]){
 const frames=Array.from({length:63},()=>({inv:new THREE.Matrix3()}));
 const map=Array.from({length:n},(_,i)=>({i,index:i%72,next:(i+1)%72,a:i%17/16,b:i%13/12,frame:frames[i%63]}));
 map.table400=new Map(frames.slice(0,n).map((r,i)=>[i,r]));
 const a={},b={};
 for(let step=0;step<7;step++){
  const nodes=Array.from({length:80},(_,i)=>({x:vec(i+step),shift:vec(step*3-i)}));
  a.carrier322=b.carrier322=nodes.map((_,i)=>({x:vec(i-step)}));
  frames.forEach(({inv},i)=>inv.fromArray(Array.from({length:9},(_,j)=>Math.cos(i-j+step))));
  const p=new THREE.Float32BufferAttribute(Array.from({length:n*3},(_,i)=>Math.sin(step+i)),3),q=p.clone();
  ref(V,[{map,p,t:a}],nodes,8,closed);
  const table=map.table400,pose=new Map();
  table.inv400=Float64Array.from(Array.from(table.values()).flatMap(r=>r.inv.elements));
  table.pose400=pose;
  assert.throws(()=>write(map,nodes,8,closed,b,q,wasm,new Map()),/Stale/);
  assert(write(map,nodes,8,closed,b,q,wasm,pose));
  assert.deepEqual(p.array,q.array);assert.deepEqual(a.slip322,b.slip322);written+=n;
 }
}
assert.equal(env.waistStats351.written384,written);
console.log('Matched current vertices and slip',written);
}
