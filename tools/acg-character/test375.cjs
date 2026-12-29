// Validate against the unmodified 326 write, not the paired switch.
const fs=require('node:fs'),assert=require('node:assert/strict'),THREE=require('../../vendor/three.min.js');
const V=THREE.Vector3,M=THREE.Matrix4;
function build(room){
 const src=fs.readFileSync(__dirname+'/../../Art/_incoming/astraArt18/fitting/'+room+'/studio.js','utf8');
 const part=(a,b)=>{
  const i=src.indexOf(a),j=src.indexOf(b,i);
  assert(i>=0&&j>i);return src.slice(i,j);
 };
 const env={},fast=room!=='release-326';
 return Function('window','THREE',[
 'const T=THREE,skin=new T.Matrix4(),bone=skin.clone(),rain=true,frame=skin.clone();',
 part('function groups94(','\n(()=>{'),
 part('  const identity96=', '  const previous75='),
 fast?part('function skin341(','function skirt56(')+'function make375(body172,attr172){'+part('  const sk=body172.skeleton;','  stats335.armPoints375')+'return read375;}':'',
 'return {write,begin(q){frame.copy(q);projected95=new Map()},env:window,read:'+(fast?'make375':'null')+'};'
 ].join('\n'))(env,THREE);
}
const [a,b]=['release-326',process.argv.includes('--377')?'perf377':'perf375'].map(build);
const m=new THREE.SkinnedMesh(),sk=m.skeleton=new THREE.Skeleton(Array.from({length:8},()=>new THREE.Bone()));
const n=2400,attr=(size,dim)=>new THREE.Float32BufferAttribute(new Float32Array(size*dim),dim);
const other=attr(n,3),w=attr(n,4),idx=attr(n,4),p=attr(n,3),q=p.clone();
m.geometry.setAttribute('position',attr(n,3)).setAttribute('skinWeight',w).setAttribute('skinIndex',idx);
m.bindMatrix.makeRotationZ(.05);m.bindMatrixInverse.copy(m.bindMatrix).invert();
for(let i=0;i<n;i++){
 idx.setXYZW(i,i%5,0,i%7,1);w.setXYZW(i,.25,0,.5,.25);
 other.setXYZ(i,Math.cos(i),.01*i,Math.sin(i));
}
for(let j=0;j<12;j++){
 sk.bones.forEach((x,k)=>x.matrixWorld.makeRotationY(j*.07+k*.08).setPosition(.02*j,k*.002,.03));
 const pose=new M().makeRotationX(.03*j);
 m.matrixWorld.makeRotationZ(j*.13);
 for(const api of [a,b])api.begin(pose);
 if(j===4){w.setXYZW(24,.4,.3,0,.3);w.needsUpdate=true}
 if(j===8){m.geometry.setAttribute('skinIndex',idx.clone());w.setXYZW(0,0,0,0);w.needsUpdate=true}
 m.geometry.attributes.position.array.set(other.array);
 m.geometry.attributes.position.setX(0,j+2);
 if(j===11)m.boneTransform=(i,v)=>v.addScalar(.31);
 const read=b.read(m,{position:other});
 for(let i=0;i<n;i++){
  const v=new V().fromBufferAttribute(other,i);
  assert.deepStrictEqual(read(i,new V()),m.boneTransform(i,v.clone()));
  a.write(m,p,i,v.clone());b.write(m,q,i,v.clone());
 }
 assert.deepStrictEqual(p.array,q.array);
}
const stats=b.env.bandStats375;
assert(stats.vertices===12*n&&stats.inverses<stats.vertices/20);
console.log(stats);
