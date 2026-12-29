const assert=require('node:assert/strict'),fs=require('node:fs'),THREE=require('../../vendor/three.min.js');
const root=__dirname+'/../../Art/_incoming/astraArt18/fitting/';
function section(room,a,b){
 const s=fs.readFileSync(root+room+'/studio.js','utf8');
 const i=s.indexOf(a),j=s.indexOf(b,i);
 assert(i>=0&&j>i);return s.slice(i,j);
}
const shared=process.argv.includes("--363");
const wasm=shared?null:new WebAssembly.Instance(new WebAssembly.Module(fs.readFileSync(root+(process.argv.includes('--384')?'perf384':'perf357')+'/strip329.wasm'))).exports;
const M=THREE.Matrix4;
const sk=new THREE.Skeleton(Array.from({length:12},()=>new THREE.Bone()));
const meshes=Array.from({length:3},(_,i)=>{
 const m=new THREE.SkinnedMesh();m.skeleton=sk;
 m.bindMatrix.makeRotationX(.17+i).setPosition(i,.15,.6);
 m.bindMatrixInverse.copy(m.bindMatrix).invert();
 m.matrixWorld.makeRotationZ(.83*i);
 return m;
});
const n=5200;
const w=new THREE.Float32BufferAttribute(Array.from({length:n*4},(_,i)=>(i%7)/20),4);
const ids=new THREE.Uint16BufferAttribute(Array.from({length:n*4},(_,i)=>(i*7)%12),4);
const env={waistStats351:{rows:0}};
const frames=shared?Function('M','pose','m','table','skinIndex','skinWeight','outer','bone',
 section('perf363','   outer.multiplyMatrices(m.matrixWorld,m.bindMatrixInverse);\n   // This pose map','\n  }\n  for(const q of nodes)')).bind(null,M):Function('cloth331','window',fs.readFileSync(__dirname+'/waist357.js','utf8')+'\nreturn frames357')(wasm,env);
const ref=section('release-326','   outer.multiplyMatrices(m.matrixWorld,m.bindMatrixInverse);\n   for(const {offset,m:frame,inv} of table.values()){','\n  }\n  for(const q of nodes)');
const control=Function('m','table','skinIndex','skinWeight','outer','bone',ref);
const rows=()=>new Map(Array.from({length:n},(_,i)=>[i,{offset:4*i,m:new M(),inv:new THREE.Matrix3()}]));
const a=rows(),b=rows(),outer=new M(),bone=new M();
for(let j=0;j<9;j++){
 const pose=new Map();
 for(const [i,q] of sk.bones.entries())q.matrixWorld.makeRotationY(i*.13+j*.008).setPosition(j*.002,i*.03,i*.05);
 w.array[0]=.001*j;
 for(const mesh of meshes){
  mesh.matrixWorld.makeRotationZ(.071*j);
  control(mesh,a,ids,w,outer,bone);
  frames(pose,mesh,b,ids,w,outer,bone);
  for(let i=0;i<n;i++){
   assert.deepStrictEqual(a.get(i).m.elements,b.get(i).m.elements);
   assert.deepStrictEqual(a.get(i).inv.elements,b.get(i).inv.elements);
  }
 }
}
if(!shared)assert.equal(env.waistStats351.rows,27*n);
w.array.fill(0,0,4);
assert.throws(()=>control(meshes[0],a,ids,w,outer,bone),/Singular waist support/);
assert.throws(()=>frames(new Map(),meshes[0],b,ids,w,outer,bone),/Singular waist support/);
console.log('Exact waist frames and inverses',27*n);
