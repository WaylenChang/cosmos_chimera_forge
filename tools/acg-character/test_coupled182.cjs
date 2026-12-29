const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const V=require('../../vendor/three.min.js').Vector3;
const room=process.argv[2], W=57,N=W*41;
const bytes=fs.readFileSync(path.join(room,'weave.wasm'));
assert(fs.readFileSync(path.join(room,'studio.js'),'utf8').includes(bytes.toString('base64')));
const api=new WebAssembly.Instance(new WebAssembly.Module(bytes)).exports;
const faces=[0,1].map(f=>new Float64Array(api.memory.buffer,api.buffer(f),3*N));
const axis=new V(1,2,3).normalize(),offset=new V(-1,2,1);
const pos=(j,r,f)=>new V(.005*j,.006*r,.1*f);
for(const [f,p] of faces.entries()){
 for(let i=0;i<N;i++)pos(i%W,Math.floor(i/W),f).toArray(p,i*3);
 api.pattern177(f);
}
const unpack=(p,i)=>new V().fromArray(p,3*i);
function strain(p){
 let e=0;
 for(let i=0;i<N;i++)if(i%W)e+=(unpack(p,i).distanceTo(unpack(p,i-1))-.005)**2;
 return e;
}
function run(angle){
 for(const [f,p] of faces.entries())for(let i=0;i<N;i++){
  const j=i%W,r=Math.floor(i/W),pt=pos(j,r,f);
  if(!f)pt.x+=.003*Math.sin(1.7*j);
  pt.applyAxisAngle(axis,angle).add(offset).toArray(p,i*3);
 }
 const initial=faces.map(p=>p.slice());
 api.coupled182();
 const results=[];
 for(const [f,p] of faces.entries()){
  assert(p.every(Number.isFinite));
  for(let i=0;i<N;i++){
   const pt=unpack(p,i),error=pt.distanceTo(unpack(initial[f],i));
   if(f)assert(error<1e-10);
   if(i<W||i>=N-W)assert.equal(error,0);
   results.push(pt.sub(offset).applyAxisAngle(axis,-angle));
  }
  if(!f)assert(strain(p)<strain(initial[f]));
  for(let c=0;c<W;c++){
   let s=0;
   for(let i=W+c;i<N;i+=W)s+=unpack(p,i).distanceTo(unpack(p,i-W));
   assert(Math.abs(s-.24)<.000081);
  }
 }
 return results;
}
const reference=run(0);
let peak=0;
for(const a of [.23,.9,2,3.14]){
 const rows=run(a);
 rows.forEach((v,i)=>peak=Math.max(peak,v.distanceTo(reference[i])));
}
console.log('Rigid transform residual in metres',peak);
assert(peak<1e-8);
