const fs=require('node:fs'),assert=require('node:assert/strict'),T=require('../../vendor/three.min.js');
const root=__dirname+'/../../Art/_incoming/astraArt18/fitting/'+(process.argv.includes('--405')?'perf405/':'perf396/');
const text=fs.readFileSync(root+'studio.js','utf8'),env={};
const {batch,read}=Function('THREE','window',text.slice(text.indexOf('function skinBatch396('),text.indexOf('function skirt56('))+
 'return {batch:current396,read:skin341}')(T,env);
const bones=Array.from({length:120},(_,i)=>new T.Bone());
const skeleton=new T.Skeleton(bones);
function mesh(n){
 const g=new T.BufferGeometry(),m=new T.SkinnedMesh(g);m.skeleton=skeleton;
 const pos=new T.Float32BufferAttribute(Array.from({length:3*n},(_,i)=>Math.sin(i*.1)),3);
 const idx=new T.Uint16BufferAttribute(Array.from({length:4*n},(_,i)=>(i*37)%120),4);
 const weights=new T.Float32BufferAttribute(Array.from({length:4*n},(_,i)=>[.4,.55,0,.05][i%4]),4);
 g.setAttribute('position',pos).setAttribute('skinIndex',idx).setAttribute('skinWeight',weights);
 m.bindMatrix.makeRotationZ(.01);m.bindMatrixInverse.copy(m.bindMatrix).invert();
 m.matrixWorld.makeRotationY(.13).setPosition(.1,.4,-.3);
 return m;
}
const body=mesh(147624),skirt=mesh(1485);
const jobs=[['arm',7824],['arm',7933],['leg',26943],['skirt',0]].map(([role,n],i)=>{
 const m=role==='skirt'?skirt:body;
 const ids=n?Uint32Array.from({length:n},(_,j)=>(j*37+i*2347)%147624):null;
 return {m,role,ids,dst:new Float64Array(3*(n||1485))};
});
function direct({m,ids,dst},pose,raw){
 const v=new T.Vector3(),fetch=raw?(i,v)=>m.boneTransform(i,v):read(m,pose);
 for(let k=0;k<dst.length/3;k++)fetch(ids?ids[k]:k,v).applyMatrix4(m.matrixWorld).toArray(dst,3*k);
}
function fast({m,ids,dst,role},pose){assert(batch(m,pose,ids,dst,role))}
let pose;
for(let t=0;t<12;t++){
 bones.forEach((b,i)=>b.matrixWorld.makeRotationY(i*.023+t*.01).setPosition(t*.01,.08*i,.1));
 pose=bones.map((b,i)=>new T.Matrix4().multiplyMatrices(b.matrixWorld,skeleton.boneInverses[i]));
 for(const job of jobs){
  const a=job.m.geometry.attributes;
  a.position.array[(job.ids?.[0]??0)*3]+=.003;
  if(t===4){a.skinIndex.array[0]=42;a.skinIndex.needsUpdate=true}
  if(t===5){a.skinWeight.array[0]=.2;a.skinWeight.needsUpdate=true}
  if(t===6){a.skinWeight.array=a.skinWeight.array.slice();a.skinWeight.array[0]=.4}
  direct(job,pose,true);const ref=job.dst.slice();fast(job,pose);assert.deepEqual(job.dst,ref);
 }
}
console.log('Matched 48 streams',env.skinStats396);
for(const f of [direct,fast,fast,direct]){
 const t=performance.now();
 for(let k=0;k<40;k++){
  const frame=pose.slice();
  for(const job of jobs)f(job,frame);
 }
 console.log(f.name,(performance.now()-t)/40);
}
const {ids,dst}=jobs[0];
body.geometry.attributes.skinWeight.normalized=true;
assert.equal(batch(body,pose,ids,dst,'arm'),false);
