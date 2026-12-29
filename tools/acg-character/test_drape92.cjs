const assert=require('node:assert/strict');
const THREE=require('../../vendor/three.min.js');
const code=require('node:fs').readFileSync(__dirname+'/drape92.js','utf8');
const build=new Function('THREE','smooth26',code+'\nreturn drape92;')(THREE,(a,b,x)=>THREE.MathUtils.smoothstep(x,a,b));
const V=THREE.Vector3,M=THREE.Matrix4,W=57,N=W*41;
function run(forge,yaw,stretch){
 const frame=new M().makeRotationY(yaw).setPosition(2,1,-1);
 const inverse=frame.clone().invert();
 const skeleton={bones:[{name:'Hips',matrixWorld:frame}],boneInverses:[new M()]};
 const panels=[],silk=[];
 for(const sign of [-1,1]){
  const p=[],rest=[];
  for(let i=0;i<N;i++){
   const c=i%W,r=Math.floor(i/W);
   const v=new V(.27-.004*c,1.24-.012*r,.105+sign*.012*Math.sin(r*Math.PI/40));
   rest.push(...v.toArray());
   if(stretch)v.x-=.002*Math.max(0,Math.min(52,c)-32);
   p.push(v.applyMatrix4(frame));
  }
  panels.push({p,base:p.map(q=>q.clone())});
  silk.push({source:{attributes:{position:new THREE.Float64BufferAttribute(rest,3)}},mesh:{skeleton}});
 }
 const solve=build(silk,panels,forge);
 solve();
 const capture=()=>panels.flatMap(({p})=>p.map(q=>q.clone().applyMatrix4(inverse)));
 const first=capture();
 for(const {p,base} of panels)for(let i=0;i<N;i++){
  const r=Math.floor(i/W),c=i%W;
  if(!forge){
   assert.equal(p[i].y,base[i].y);
   if(!stretch||r<=10)assert.ok(p[i].distanceTo(base[i])<1e-9);
  }
  if(r===0||r===40)assert.ok(p[i].distanceTo(panels[0].p[i])<1e-10);
  if(c>52)assert.ok(Math.abs(p[i].distanceTo(p[i-1])-base[i].distanceTo(base[i-1]))<1e-10);
 }
 if(forge||stretch)assert.ok(panels[0].p[N-1].distanceTo(panels[0].base[N-1])>.002);
 for(const {p,base} of panels)p.forEach((v,i)=>v.copy(base[i]));
 solve();
 assert.deepEqual(capture(),first);
 return first;
}
for(const [forge,stretch] of [[false,false],[false,true],[true,false]]){
 const a=run(forge,0,stretch),b=run(forge,1.4,stretch);
 a.forEach((v,i)=>assert.ok(v.distanceTo(b[i])<1e-9));
}
console.log('Slack, tension, vertical drop, seams, facing width, repeatability and world yaw passed');
