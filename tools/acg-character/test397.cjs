const fs=require('node:fs'),assert=require('node:assert/strict'),THREE=require('../../vendor/three.min.js');
const root=__dirname+'/../../Art/_incoming/astraArt18/fitting/';
const control=fs.readFileSync(__dirname+'/test381.cjs','utf8');
const ref=Function('fs','root','THREE','assert',control.slice(control.indexOf('function player('),control.indexOf('const ref='))+"return player('release-326')")(fs,root,THREE,assert);
const {mesh,position,skinIndex,skinWeight,legs,hip,ids,overlap}=require('./body404.cjs');
const src=fs.readFileSync(root+'perf397/studio.js','utf8'),env={};
const {batch,skin}=Function('THREE','window',src.slice(src.indexOf('function skinBatch396('),src.indexOf('function skirt56('))+
 'return {batch:current396,skin:skin341}')(THREE,env);
const M=THREE.Matrix4,v=new THREE.Vector3(),a=new Float64Array(ids.length*3),b=a.slice();
const bones=legs.map(()=>new M());
for(let t=0;t<16;t++){
 const token={},map=new M().makeRotationY(.007*t).setPosition(.001*t,0,.001);
 mesh.matrixWorld.makeRotationZ(-t*.01);
 bones.forEach((m,i)=>m.makeRotationX(.03*Math.sin(t+i)));
 const left=new Float32Array(4160),right=left.slice();
 assert(ref.field(left,mesh,map,bones,hip,false,0,false));
 assert(batch(mesh,bones,hip,right,'hip',token,map));
 assert.deepEqual(right,left);assert(right.some(x=>x>0));
 const before=env.skinStats396.shared;
 if(t===4){position.setX(ids[0],.13);position.needsUpdate=true}
 assert(batch(mesh,bones.slice(),ids,a,'leg',t===6?{}:token));
 const current=skin(mesh,bones);
 for(let j=0;j<ids.length;j++)current(ids[j],v).applyMatrix4(mesh.matrixWorld).toArray(b,3*j);
 assert.deepEqual(a,b);assert.equal(env.skinStats396.shared-before,t===4||t===6?0:overlap);
}
console.log('Matched 16 maps and leg streams',hip.length,ids.length,overlap,env.skinStats396);
