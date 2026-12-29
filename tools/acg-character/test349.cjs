const assert=require('node:assert/strict'),fs=require('node:fs'),THREE=require('../../vendor/three.min.js');
const src=fs.readFileSync(__dirname+'/../../Art/_incoming/astraArt18/fitting/perf349/studio.js','utf8');
const skin=fs.readFileSync(__dirname+'/skin341.js','utf8');
const start=src.indexOf(' function snapshot349()'),end=src.indexOf(' function pressure337(',start);
assert(start>=0&&end>start);
const make=Function('THREE','window','targets','parts',skin+
 'const v=new THREE.Vector3(),M=THREE.Matrix4;'+src.slice(start,end)+'return snapshot349');
const sk=new THREE.Skeleton([new THREE.Bone(),new THREE.Bone()]);
function mesh(){
 const geo=new THREE.BufferGeometry(),m=new THREE.SkinnedMesh(geo);
 m.skeleton=sk;
 geo.setAttribute('position',new THREE.Float32BufferAttribute([.2,.3,.4, .1,.2,.3],3));
 geo.setAttribute('skinIndex',new THREE.Uint16BufferAttribute([0,1,0,0,1,0,0,0],4));
 geo.setAttribute('skinWeight',new THREE.Float32BufferAttribute([.2,.8,0,0,.7,.3,0,0],4));
 return {m,geo};
}
const targets=[mesh(),mesh()],parts=[{geo:mesh().geo,binding:mesh().geo}];
const sample=make(THREE,{},targets,parts);
for(let j=0;j<50;j++){
 sk.bones[0].matrixWorld.makeRotationY(j*.05);
 sk.bones[1].matrixWorld.makeRotationZ(j*.013);
 targets[0].geo.attributes.position.setX(0,.02*j);
 targets[1].m.matrixWorld.makeTranslation(j/10,0,0);
 assert.equal(sample().size,1);
 for(const t of targets){
  const v=new THREE.Vector3();
  for(let i=0;i<2;i++){
   t.m.boneTransform(i,v).applyMatrix4(t.m.matrixWorld);
   assert.deepStrictEqual(Array.from(t.world349.slice(3*i,3*i+3)),v.toArray());
  }
 }
}
parts[0].binding=targets[0].geo;
assert.equal(sample(),null);
parts.length=0;
targets.push(targets[1]);
assert.equal(sample(),null);
console.log('200 current positions matched, both alias cases declined.');
