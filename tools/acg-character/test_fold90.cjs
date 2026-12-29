const assert=require('node:assert/strict');
const THREE=require('../../vendor/three.min.js');
const code=require('node:fs').readFileSync(__dirname+'/fold90.js','utf8');
const create=new Function('THREE','smooth26',code+'\nreturn fold90;')(THREE,(a,b,x)=>THREE.MathUtils.smoothstep(x,a,b));
const V=THREE.Vector3,N=2337;
function trial(angle,offset){
 const frame=new THREE.Matrix4().makeRotationY(angle).setPosition(offset);
 const inverse=new THREE.Matrix3().setFromMatrix4(frame).invert();
 const panels=[1,-1].map(sign=>{
  const vertices=[];
  for(let f=0;f<2;f++)for(let r=0;r<=40;r++)for(let c=0;c<=56;c++){
   const spread=(r===40||!r)?0:Math.sin(Math.PI*r/40);
   vertices.push(.004*Math.min(20,c)+.004*r,.01*(40-r)+.005*f,.004*Math.max(0,c-26)+.03*sign*spread);
  }
  const position=new THREE.BufferAttribute(new Float64Array(vertices),3);
  const base=Array.from({length:N},(_,i)=>new V().fromBufferAttribute(position,i).applyMatrix4(frame));
  return {base,p:base.map(v=>v.clone()),position,refs:Array(2*N).fill({m:frame,inv:inverse})};
 });
 const silk=panels.map(p=>({source:{attributes:{position:p.position.clone()}}}));
 const run=create(silk,panels);
 run();
 const first=panels.map(p=>p.position.array.slice());
 for(const [j,{p,base,position}] of panels.entries()){
  for(let i=0;i<N;i++){
   const vertex=k=>new V().fromBufferAttribute(position,k);
   if(i%57>=52||i%57<11)assert.ok(p[i].distanceTo(base[i])<1e-10);
   assert.ok(Math.abs(vertex(i).distanceTo(vertex(i+N))-.005)<1e-9);
   if(i>=2280||i<57)for(const k of [i,i+N])assert.ok(vertex(k).distanceTo(new V().fromBufferAttribute(panels[0].position,k))<1e-9);
  }
  assert.ok(p[30*57+28].distanceTo(base[30*57+28])>.02);
 }
 panels.forEach(({p,base,position},j)=>{
  p.forEach((v,i)=>v.copy(base[i]));
  position.array.set(silk[j].source.attributes.position.array);
 });
 run();
 panels.forEach((p,i)=>assert.deepEqual(p.position.array,first[i]));
 return first;
}
const a=trial(0,new V()),b=trial(.81,new V(1,2,-3));
a.forEach((p,j)=>p.forEach((x,k)=>assert.ok(Math.abs(x-b[j][k])<1e-8)));
console.log('Repeatability, seam, thickness, facing and world yaw passed');
