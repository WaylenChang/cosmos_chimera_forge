const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const V=require('../../vendor/three.min.js').Vector3,W=57,N=W*41;
const src=fs.readFileSync(process.argv[2],'utf8').replaceAll('\r\n','\n');
const slide=fs.readFileSync(path.join(__dirname,'slide188.js'),'utf8').replaceAll('\r\n','\n');
assert(src.includes(slide)&&(src.includes("transport181();slide188();weave('coupled');")||src.includes("transport181();slide188();weave('coupled',false,recover206);")||src.includes("transport181();slide188();weave('coupled',false,recover206,extra285);")));
const relax=Function('V','W','N','draw154','cut160','clear',slide+'slide188();');
for(const angle of [0,.4,1.8,3.14]){
 const axis=new V(2,-3,1).normalize(),offset=new V(.4,-1,2);
 const normal=new V(0,0,1).applyAxisAngle(axis,angle);
 const faces=[0,1].map(f=>Array.from({length:N},(_,i)=>{
  const r=Math.floor(i/W),c=i%W;
  return new V(.005*c,.005*r,c===15&&f===0?.06*Math.sin(Math.PI*r/40):0).applyAxisAngle(axis,angle).add(offset);
 }));
 const cuts=faces.map(face=>face.map((_,i)=>.005*Math.floor(i/W)));
 const before=faces.map(face=>face.map(p=>p.clone()));
 function length(){let sum=0;for(let i=15+W;i<N;i+=W)sum+=faces[0][i].distanceTo(faces[0][i-W]);return sum}
 assert(length()>.22);
 relax(V,W,N,faces,cuts,v=>v.addScaledVector(normal,.01));
 for(const [f,p] of faces.entries())for(let i=0;i<N;i++)assert(p[i].distanceTo(before[f][i])<1e-12);
 relax(V,W,N,faces,cuts,()=>{});
 assert(Math.abs(length()-.2)<.00008);
 for(const [f,p] of faces.entries())for(let i=0;i<N;i++){
  if(f||i%W!==15||i<W||i>=N-W)assert.deepEqual(p[i],before[f][i]);
  assert.equal(cuts[f][i],.005*Math.floor(i/W));
 }
}
console.log('Sliding yarn length, blocked motion, seam, rest and rotation checks passed');
