const assert=require('node:assert/strict'),fs=require('node:fs');
const THREE=require('../../vendor/three.min.js');
const code=fs.readFileSync(__dirname+'/swing114.js','utf8');
const solve=new Function('THREE','smooth26',code+'\nreturn swing114;')(THREE,(a,b,x)=>THREE.MathUtils.smoothstep(x,a,b));
const W=57,N=41*W,V=THREE.Vector3;
function trial(yaw,aligned){
 const m=new THREE.Matrix4().makeRotationY(yaw).setPosition(3,2,-1);
 const inv=new THREE.Matrix3().setFromMatrix4(m).invert();
 const panels=[-1,1].map(sign=>{
  const raw=[],base=[];
  for(let j=0;j<2*N;j++){
   const r=Math.floor(j%N/W),c=j%W;
   const p=new V(c*.005,1-(aligned?.01:.002)*r,(aligned?0:.01)*r+sign*.004*Math.sin(Math.PI*r/40)+(j>=N?.001:0));
   raw.push(...p.toArray());
   if(j<N)base.push(p.applyMatrix4(m));
  }
  return {base,refs:Array(2*N).fill({m,inv}),position:new THREE.Float64BufferAttribute(raw,3),raw};
 });
 const swing=solve(panels);
 swing({drop:v=>v.set(0,-.35,0)});
 const out=[];
 for(const {raw,position} of panels){
  for(let j=0;j<2*N;j++){
   const r=Math.floor(j%N/W),c=j%W;
   const p=new V().fromBufferAttribute(position,j),q=new V().fromArray(raw,3*j);
   if(r<=10||c<=14||aligned)assert.ok(p.distanceTo(q)<1e-10);
   if(!aligned&&r===40&&c===56)assert.ok(p.y<q.y-.05);
   if(j<N)assert.ok(Math.abs(p.distanceTo(new V().fromBufferAttribute(position,j+N))-.001)<1e-10);
   if(r===40)assert.ok(p.distanceTo(new V().fromBufferAttribute(panels[0].position,j))<1e-10);
   out.push(p);
  }
 }
 return out;
}
trial(0,true);
const a=trial(0,false),b=trial(1.3,false);
a.forEach((p,j)=>assert.ok(p.distanceTo(b[j])<1e-10));
console.log('Support, drop, seam, lining thickness, alignment and yaw passed');
