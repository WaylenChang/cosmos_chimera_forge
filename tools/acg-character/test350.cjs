const assert=require('node:assert/strict'),fs=require('node:fs'),THREE=require('../../vendor/three.min.js');
const root=__dirname+'/../../Art/_incoming/astraArt18/fitting/';
function section(room,a,b){
 const s=fs.readFileSync(root+room+'/studio.js','utf8');
 const i=s.indexOf(a),j=s.indexOf(b,i);
 assert(i>=0&&j>i);
 return s.slice(i,j);
}
const sk=new THREE.Skeleton([new THREE.Bone(),new THREE.Bone()]);
const M=THREE.Matrix4;
const mesh=new THREE.SkinnedMesh();
mesh.skeleton=sk;
mesh.bindMatrix.makeRotationX(.17);
mesh.bindMatrixInverse.copy(mesh.bindMatrix).invert();
mesh.matrixWorld.makeRotationZ(.83);
const w={array:new Float32Array([.3,.7,0,0])},ids={array:[1,0,0,0]};
const row=()=>({m:mesh,k:0,ids,w,f:new M(),inverse:new THREE.Matrix3()});
let reads=0,updates=0;
const env={phase105(){},get baseline329(){reads++;return false}};
const setup='const bone=new M(),thigh={update(){count()}};';
const source=section('perf350',' function prepare346(view){',' function finish346(');
const control=section('release-326',' return view=>{\n  thigh??=thigh301(view);','  for(const surface of surfaces){if(surface.tube){round164(surface);continue}');
const inputs=()=>new Map([[sk,new Map(Array.from({length:77},(_,i)=>[i,row()]))]]);
const a=inputs(),b=inputs();
const run=(code,rows)=>Function('M','frames','window','count',setup+code)(M,rows,env,()=>updates++);
const reference=run(control+'};',a),trial=run(source+'return prepare346;',b);
for(let j=0;j<35;j++){
 sk.bones[0].matrixWorld.makeRotationY(j*.041);
 sk.bones[1].matrixWorld.makeTranslation(.003*j,.19,.36);
 reference({});
 const pose=trial({});
 assert.equal(pose.get(sk).length,2);
 for(let i=0;i<77;i++){
  const x=a.get(sk).get(i),y=b.get(sk).get(i);
  assert.deepStrictEqual(x.f.elements,y.f.elements);
  assert.deepStrictEqual(x.inverse.elements,y.inverse.elements);
 }
}
assert.equal(reads,35);assert.equal(updates,70);
console.log('2695 frame and inverse pairs exact, reference switch reads',reads);
