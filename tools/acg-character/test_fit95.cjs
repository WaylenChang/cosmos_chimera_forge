const assert=require('node:assert/strict');
const fs=require('node:fs');
const T=require('../../vendor/three.min.js');
const {pleats95,project95}=new Function('THREE',
 fs.readFileSync(__dirname+'/fit_kernels95.js','utf8')+'\nreturn {pleats95,project95}')(T);

let seed=95;
function rnd(){
 seed=(1664525*seed+1013904223)>>>0;
 return seed/4294967296;
}
const mesh=new T.SkinnedMesh(new T.BufferGeometry());
const bones=Array.from({length:9},()=>new T.Bone());
mesh.bind(new T.Skeleton(bones));
const geo=mesh.geometry,points=[],weights=[],ids=[];
for(let i=0;i<4096;i++){
 points.push(rnd()-.5,.5+.65*rnd(),rnd()-.5);
 const w=Array.from({length:4},(_,j)=>j<=i%4?rnd():0);
 const sum=w.reduce((x,y)=>x+y);
 weights.push(...w.map(x=>x/sum));
 for(let j=0;j<4;j++)ids.push(Math.floor(rnd()*bones.length));
}
geo.setAttribute('position',new T.Float32BufferAttribute(points,3));
geo.setAttribute('skinIndex',new T.Uint16BufferAttribute(ids,4));
geo.setAttribute('skinWeight',new T.Float32BufferAttribute(weights,4));
const source=geo.clone(),p=geo.attributes.position;
const left=new T.Vector3(-.03,.005,.008),right=new T.Vector3(.01,.012,-.012);
for(const depth of [.271,.229]){
 for(const bone of bones){
  bone.position.set(rnd(),rnd(),rnd());
  bone.rotation.set(rnd(),rnd(),rnd());
  bone.updateMatrixWorld();
 }
 const project=project95(mesh,new Map()),expected=p.clone();
 const v=new T.Vector3(),a=new T.Matrix4(),matrix=new T.Matrix4(),inv=new T.Matrix3();
 for(let i=0;i<p.count;i++){
  assert.deepEqual(project(i,new T.Vector3()),mesh.boneTransform(i,new T.Vector3()));
  const rest=source.attributes.position;
  const drop=T.MathUtils.smoothstep(1.071-rest.getY(i),0,depth);
  if(!drop)continue;
  const shift=v.lerpVectors(left,right,T.MathUtils.smoothstep(rest.getX(i),-.103,.103)).multiplyScalar(drop);
  a.elements.fill(0);
  for(let j=i*4;j<i*4+4;j++){
   const k=ids[j],w=geo.attributes.skinWeight.array[j];
   matrix.multiplyMatrices(bones[k].matrixWorld,mesh.skeleton.boneInverses[k]);
   for(let l=0;l<16;l++)a.elements[l]+=matrix.elements[l]*w;
  }
  inv.setFromMatrix4(a.multiply(mesh.bindMatrix).premultiply(mesh.matrixWorld));
  const out=new T.Vector3().fromBufferAttribute(p,i).add(shift.applyMatrix3(inv.invert()));
  expected.setXYZ(i,out.x,out.y,out.z);
 }
 pleats95({m:mesh,geo,source},[],left,right,depth);
 assert.deepEqual(p.array,expected.array);
}
console.log('8192 projections and skirt outputs match the original operations.');
