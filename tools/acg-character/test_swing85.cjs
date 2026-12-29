const assert=require('node:assert/strict');
const THREE=require('../../vendor/three.min.js');
const source=require('node:fs').readFileSync(__dirname+'/swing85.js','utf8');
const create=new Function('THREE',source+'\nreturn bob85;')(THREE);
const V=THREE.Vector3,vertical=new V(0,-1,0);
function trial(hz,root,limb){
 const b=create(20,.04);
 for(let i=0;i<=hz;i++){
  const t=i/hz;
  b.step(new V(root*t*t/2,0,limb*t*t/2),vertical,i?1/hz:-1);
 }
 return b;
}
for(const hz of [24,30,60,120]){
 const b=trial(hz,3,-4);
 assert.ok(Math.abs(b.x.x+3/400)<1e-5&&Math.abs(b.x.z-4/400)<1e-5);
 assert.ok(b.x.clone().sub(trial(hz,3,0).x).sub(trial(hz,0,-4).x).length()<1e-9);
 const x=b.x.clone();
 b.step(new V(1.5,0,-2),vertical,0);assert.deepEqual(b.x,x);
 b.step(new V(20,0,0),vertical,1/hz);assert.equal(b.x.length(),0);
 b.step(new V(),new V(1,0,0),-1);assert.equal(b.x.y,-9.81/400);
 const rot=create(20,.04);
 for(let i=0;i<=hz;i++){
  const a=i/hz;
  rot.step(new V(.1*Math.cos(a),0,.1*Math.sin(a)),vertical,1/hz);
 }
 assert.ok(rot.x.x>0&&rot.x.z>0);
}
console.log('Gravity, translation, local acceleration, rotation, pause and teleport passed at 24/30/60/120 Hz');
