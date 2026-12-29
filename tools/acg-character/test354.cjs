const assert=require('node:assert/strict'),fs=require('node:fs'),THREE=require('../../vendor/three.min.js');
const root=__dirname+'/../../Art/_incoming/astraArt18/fitting/';
function section(room,a,b){
 const s=fs.readFileSync(root+room+'/studio.js','utf8');
 const i=s.indexOf(a),j=s.indexOf(b,i);
 assert(i>=0&&j>i);return s.slice(i,j);
}
const wasm=new WebAssembly.Instance(new WebAssembly.Module(fs.readFileSync(root+'perf354/strip329.wasm'))).exports;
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
const row=i=>({m:meshes[i<4600?0:i%2+1],k:i*4,ids,w,f:new M(),inverse:new THREE.Matrix3()});
const env={phase105(){}};
const setup='const bone=new M(),thigh={update(){}};';
const source=section('perf354',' const blocks354=',' function finish346(');
const control=section('release-326',' return view=>{\n  thigh??=thigh301(view);','  for(const surface of surfaces){if(surface.tube){round164(surface);continue}');
const inputs=()=>new Map([[sk,new Map(Array.from({length:n},(_,i)=>[i,row(i)]))]]);
const a=inputs(),b=inputs();
const run=(code,rows)=>Function('M','frames','window','cloth331',setup+code)(M,rows,env,wasm);
const tests=[run(control+'};',a),run(source+'return prepare346;',b)],time=[0,0];
for(let j=0;j<27;j++){
 for(const [i,bone] of sk.bones.entries())bone.matrixWorld.makeRotationY(i*.13+j*.008).setPosition(j*.002,i*.03,i*.05);
 w.array[0]=.001*j;
 meshes[1].matrixWorld.makeRotationX(.017*j);
 for(const k of j%2?[0,1]:[1,0]){
  const start=performance.now();tests[k]({});
  if(j>=7)time[k]+=performance.now()-start;
 }
 for(let i=0;i<n;i++){
  const x=a.get(sk).get(i),y=b.get(sk).get(i);
  assert.deepStrictEqual(x.f.elements,y.f.elements);
  assert.deepStrictEqual(x.inverse.elements,y.inverse.elements);
 }
}
w.array.fill(0,0,4);
for(const test of tests)assert.throws(()=>test({}),/Invalid material frame/);
console.log('Exact frames and inverses',n*27,time,env.frameStats354);
