const assert=require('node:assert/strict');
const THREE=require('../../vendor/three.min.js');
const code=require('node:fs').readFileSync(__dirname+'/tension91.js','utf8');
const create=new Function('THREE','smooth26',code+'\nreturn tension91;')(THREE,(a,b,x)=>THREE.MathUtils.smoothstep(x,a,b));
const V=THREE.Vector3,N=2337;
function run(angle,offset){
 const frame=new THREE.Matrix4().makeRotationY(angle).setPosition(offset);
 const panels=[1,-1].map(sign=>{
  const p=Array.from({length:N},(_,i)=>{
   const row=Math.floor(i/57);
   return new V(.005*(i%57),-.01*row,sign*.02*Math.sin(Math.PI*row/40));
  });
  const position=new THREE.Float64BufferAttribute(p.flatMap(v=>v.toArray()),3);
  p.forEach(v=>v.applyMatrix4(frame));
  return {source:{attributes:{position}},p};
 });
 const solve=create(panels,panels);
 const original=panels.map(({p})=>p.map(v=>v.clone()));
 solve();
 for(const [f,{p}] of panels.entries())for(const [i,v] of p.entries()){
  assert.ok(v.distanceTo(original[f][i])<1e-10);
  if(i%57===35)v.y-=.05;
 }
 solve();
 const inverse=frame.clone().invert();
 return panels.flatMap(({p},f)=>p.map((v,i)=>{
  if(i%57<=9||i%57>=52)assert.ok(v.distanceTo(original[f][i])<1e-10);
  if(i<57||i>=2280)assert.ok(v.distanceTo(panels[0].p[i])<1e-10);
  if(i%57===35)assert.ok(v.distanceTo(p[i+1])<.02);
  return v.clone().applyMatrix4(inverse);
 }));
}
const a=run(0,new V()),b=run(.7,new V(1,2,3));
a.forEach((v,i)=>assert.ok(v.distanceTo(b[i])<1e-9));
console.log('Unloaded cut, isolated overload, seams, support, facing and rigid transform passed');
