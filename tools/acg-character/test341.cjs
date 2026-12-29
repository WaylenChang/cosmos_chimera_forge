const THREE=require('../../vendor/three.min.js'),assert=require('node:assert/strict');
const skin=Function('THREE','window',require('fs').readFileSync(__dirname+'/skin341.js','utf8')+';return skin341')(THREE,{});
const geo=new THREE.BufferGeometry(),mesh=new THREE.SkinnedMesh(geo),n=32768;
let seed=3301;
function random(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
mesh.skeleton=new THREE.Skeleton(Array.from({length:36},()=>new THREE.Bone()));
const p=new THREE.Float32BufferAttribute(Array.from({length:n*3},random),3);
geo.setAttribute('position',p);
geo.setAttribute('skinWeight',new THREE.Float32BufferAttribute(Array.from({length:n*4},(_,i)=>i%4<=((i>>2)%4)?random():0),4));
geo.setAttribute('skinIndex',new THREE.Uint16BufferAttribute(Array.from({length:n*4},()=>Math.floor(random()*36)),4));
mesh.normalizeSkinWeights();
mesh.bindMatrix.makeRotationX(.33).setPosition(.1,.2,.3);
mesh.bindMatrixInverse.copy(mesh.bindMatrix).invert();
const v=new THREE.Vector3(),out=new Float64Array(3*n),ref=out.slice();
const times=[[],[]];
for(let pass=0;pass<26;pass++){
 const bones=mesh.skeleton.bones.map((b,i)=>{
  b.matrixWorld.makeRotationY(random()).setPosition(random(),random(),random());
  return new THREE.Matrix4().multiplyMatrices(b.matrixWorld,mesh.skeleton.boneInverses[i]);
 });
 const reads=[(i,v)=>mesh.boneTransform(i,v.fromBufferAttribute(p,i)),skin(mesh,bones)];
 for(const k of pass%2?[0,1]:[1,0]){
  const a=performance.now(),dst=k?out:ref;
  for(let i=0;i<n;i++)reads[k](i,v).toArray(dst,i*3);
  if(pass>=6)times[k].push(performance.now()-a);
 }
 assert(Buffer.from(out.buffer).equals(Buffer.from(ref.buffer)));
}
console.log('Exact vertices',26*n,'median ms',times.map(a=>a.sort((x,y)=>x-y)[10]));
