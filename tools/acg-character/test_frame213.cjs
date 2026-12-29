const fs=require('node:fs'),assert=require('node:assert/strict');
const THREE=require('../../vendor/three.min.js'),V=THREE.Vector3;
const R=11,C=14,step=(a,b,x)=>THREE.MathUtils.smoothstep(x,a,b);
const points=[0,1].map(f=>Array.from({length:(R+1)*(C+1)},(_,i)=>{
 const r=Math.floor(i/(C+1)),c=i%(C+1);
 return new V(c*.013,r*.014+.007*Math.sin(.8*c),.014*(1-r/R)*(f?-1:1));
}));
function solve(src,rotation){
 function part(begin,end){
  const a=src.indexOf(begin),b=src.indexOf(end,a);
  assert(a>=0&&b>a,begin);
  return src.slice(a,b);
 }
 const old=src.includes('function release152(');
 const body=part(' const bends=[];',old?' // Let the hanging strip':' // Solve each continuous strip')+
  part(old?' const strips152=[];':' const returns=[];',' // Resolve the span between')+
  (old?part(' const folds=[];\n for(const sheet of sheets)',' let ready=false; const weave='):'')+
  'const d=new V(),correction=new V();'+(old?'for(const fold of folds)unroll(fold);':'')+
  'returnEdge();bend152();'+(old?'release152();hang152();':'');
 const sheets=points.map((face,f)=>Array.from({length:R+1},(_,r)=>Array.from({length:C+1},(_,c)=>{
  const i=r*(C+1)+c;
  return {i,f,pin:!r,inv:r?1/(1+i%5):0,x:face[i].clone().applyQuaternion(rotation)};
 })));
 sheets[1][R]=sheets[0][R];
 Function('V','rest','sheets','R','C','smooth26',body)(V,points,sheets,R,C,step);
 return sheets.flat(2).map(v=>v.x.clone().applyQuaternion(rotation.clone().invert()));
}
for(const file of process.argv.slice(2)){
 const src=fs.readFileSync(file,'utf8');
 const first=solve(src,new THREE.Quaternion());
 let peak=0;
 for(const axis of [new V(1,0,0),new V(0,0,1),new V(.3,.7,-.3).normalize()]){
  const second=solve(src,new THREE.Quaternion().setFromAxisAngle(axis,2.3));
  first.forEach((v,i)=>peak=Math.max(peak,v.distanceTo(second[i])*1000));
 }
 console.log('Maximum orientation-dependent displacement (mm)',peak);
 if(src.includes('function release152('))assert(peak>1);
 else assert(peak<1e-9);
}
