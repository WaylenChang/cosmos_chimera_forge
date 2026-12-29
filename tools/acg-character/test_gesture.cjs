const assert=require('node:assert/strict'),fs=require('node:fs');
const THREE=require('../../vendor/three.min.js');
const version=Number(process.argv[2]);
const code=fs.readFileSync(__dirname+'/action'+version+'.js','utf8');
const solve=new Function('THREE','smooth26',code+'\nreturn action127;')(THREE,(a,b,x)=>THREE.MathUtils.smoothstep(x,a,b));
const W=57,N=W*41,V=THREE.Vector3;
function trial(yaw,pressure){
 const m=new THREE.Matrix4().makeRotationY(yaw).setPosition(3,2,-1);
 const inv=new THREE.Matrix3().setFromMatrix4(m).invert();
 const panels=[-1,1].map(sign=>{
  const raw=[],base=[];
  for(let j=0;j<2*N;j++){
   const r=Math.floor(j%N/W),c=j%W;
   const p=new V(c*.005-.005*r,1-.008*r,.01*r+sign*.004*Math.sin(Math.PI*r/40)+(j>=N?.001:0));
   raw.push(...p.toArray());
   if(j<N)base.push(p.applyMatrix4(m));
  }
  return {base,refs:Array(2*N).fill({m,inv}),position:new THREE.Float64BufferAttribute(raw,3),raw,read(){}};
 });
 const silk=[{key:'Left',mesh:{skeleton:{bones:[{name:'Hips',matrixWorld:m}],boneInverses:[new THREE.Matrix4()]}}}];
 const correct=solve(silk,panels);
 correct({depth:()=>pressure});
 const out=[];
 for(const {raw,position} of panels){
  for(let j=0;j<2*N;j++){
   const r=Math.floor(j%N/W),c=j%W;
   const p=new V().fromBufferAttribute(position,j),q=new V().fromArray(raw,3*j);
   if(r<=10||c<=14)assert.ok(p.distanceTo(q)<1e-10);
   if(r===40&&c===52){
    assert.ok(Math.abs(p.y-q.y)<1e-10);
    assert.equal(p.distanceTo(q)>.001,pressure>0);
   }
   if(j<N)assert.ok(Math.abs(p.distanceTo(new V().fromBufferAttribute(position,j+N))-.001)<1e-10);
   if(r===40)assert.ok(p.distanceTo(new V().fromBufferAttribute(panels[0].position,j))<1e-10);
   out.push(p);
  }
 }
 return out;
}
trial(0,0);
const a=trial(0,.05),b=trial(1.3,.05);
a.forEach((p,j)=>assert.ok(p.distanceTo(b[j])<1e-10));
console.log('Support, free drop, pressure release, seam, lining thickness and yaw passed');
