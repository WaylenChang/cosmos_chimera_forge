const fs=require('node:fs'),assert=require('node:assert/strict');
const THREE=require('../../vendor/three.min.js'),V=THREE.Vector3;
const src=fs.readFileSync(process.argv[2],'utf8');
const start=src.indexOf(' function damp214('),end=src.indexOf(' function bend152(',start);
assert(start>=0&&end>start);
const damp=Function('V','bends','const delta152=new V();'+src.slice(start,end)+'return damp214;');
const norm=a=>a.reduce((sum,p)=>sum+p.v.lengthSq(),0);
const sum=a=>a.reduce((out,p)=>out.add(p.v),new V());
function test(vel,t,pin,rate){
 const [a,b,d]=vel.map((v,i)=>({v:v.clone(),pin:pin&&i===0}));
 const q=[a,b,d],initial=sum(q),energy=norm(q);
 const before=vel[0].clone().lerp(vel[2],t).distanceTo(vel[1]);
 damp(V,[{a,b,d,t}])(1/120,rate);
 const residual=a.v.clone().lerp(d.v,t).distanceTo(b.v);
 assert(Math.abs(residual-before*Math.exp(-rate/120))<1e-10);
 if(pin)assert(a.v.equals(vel[0]));
 else{
  assert(initial.distanceTo(sum(q))<1e-10);
  assert(norm(q)<=energy+1e-10);
 }
 if(!before)q.forEach((p,i)=>assert(p.v.distanceTo(vel[i])<1e-10));
 return q.map(p=>p.v);
}
const offset=new V(2,-.5,1.5),spin=new THREE.Quaternion().setFromAxisAngle(new V(.2,.7,-.4).normalize(),1.05);
for(const t of [.1,.25,.5,.85])for(const pin of [false,true])for(const rate of [0,6,180,600]){
 test([offset,offset,offset],t,pin,rate);
 const input=[new V(1,0,0),new V(0,-1,.2),new V(.1,.2,.3)];
 const transform=p=>p.clone().applyQuaternion(spin).add(offset);
 const expected=test(input,t,pin,rate).map(transform);
 test(input.map(transform),t,pin,rate).forEach((p,i)=>assert(p.distanceTo(expected[i])<1e-10));
}
console.log('Curvature damping, momentum, energy, fixed anchors and moving-frame checks passed');
