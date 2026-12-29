const assert=require('node:assert/strict'),fs=require('node:fs');
const THREE=require('../../vendor/three.min.js'),V=THREE.Vector3;
const code=fs.readFileSync(process.argv[2],'utf8');
const a=code.indexOf(' const axis258='),b=code.indexOf(' function returnEdge()',a);
assert(a>0&&b>a);
const src=code.slice(a,b);
assert(!/clip|chr_|Left|Right|motion/.test(src));
const transport=Function('V','smooth26','C',src+'return transport258;')(V,THREE.MathUtils.smoothstep,14);
const rotation=new THREE.Quaternion().setFromAxisAngle(new V(1,3,-1).normalize(),1.2);
const frame=()=>({warp:new V(),span:new V()});
for(let test=0;test<100;test++){
 const f=frame(),g=frame(),support=new V(1,.05,.02).normalize();
 for(let r=1;r<=10;r++){
  const t=.025*r*(1+test%10),warp=new V(Math.sin(t),-Math.cos(t),.3*Math.sin(t*2)).normalize();
  const span=support.clone(),rotated=support.clone().applyQuaternion(rotation);
  const prev=f.warp.clone(),expected=f.span.clone();
  transport(f,warp,span,r);
  transport(g,warp.clone().applyQuaternion(rotation),rotated,r);
  assert(Math.abs(f.span.dot(warp))<1e-10);
  assert(Math.abs(span.length()-1)<1e-10);
  assert(span.clone().applyQuaternion(rotation).distanceTo(rotated)<1e-10);
  if(r>1){
   expected.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(prev,warp));
   assert(expected.distanceTo(f.span)<1e-10);
  }
 }
}
const f=frame(),x=new V(1,0,0),y=new V(0,1,0);
transport(f,x,x.clone(),1);
assert(!f.warp.lengthSq());
transport(f,y,x.clone(),2);
transport(f,y.clone().negate(),x.clone(),3);
assert(f.span.distanceTo(x)<1e-10);
console.log('1000 rotated segments, parallel support and reversed tangent passed');
