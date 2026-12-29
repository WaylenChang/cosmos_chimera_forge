const assert=require('node:assert/strict');
const THREE=require('../../vendor/three.min.js');
const source=require('node:fs').readFileSync(__dirname+'/motion88.js','utf8');
const create=new Function('THREE',source+'\nreturn bob88;')(THREE);
const V=THREE.Vector3,origin=new V(),axis=new V(0,-1,0);
function near(x,y){assert.ok(Math.abs(x-y)<1e-8,x+' vs '+y)}
for(const a of [-3,0,4]){
 const bob=create(25,.028,()=>origin);
 let t=0;
 for(let i=0;i<80;i++){
  const dt=i%2?1/30:1/70;
  t+=dt;
  origin.set(1.5*t*t,0,0);
  const p=new V((3+a)*t*t/2,0,0);
  bob.step(p,axis,dt);
  if(i<2)continue;
  near(bob.actorA.x,3);near(bob.localA.x,a);
  near(bob.velocity.x,(3+a)*(t-dt/2));
  near(bob.force.x,-3-a-.65*bob.velocity.x);
  near(bob.load.y,-9.81);
  if(a===-3)near(bob.x.length(),0);
  const x=bob.x.clone();bob.step(p,axis,0);assert.deepEqual(x,bob.x);
 }
 bob.step(new V(30,0,0),axis,.03);
 near(bob.velocity.length()+bob.acceleration.length()+bob.x.length(),0);
}
console.log('Relative motion, drag, gravity, pause and reset passed');
