const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const V=require('../../vendor/three.min.js').Vector3;
const room=process.argv[2], W=57,N=W*41;
const bytes=fs.readFileSync(path.join(room,'weave.wasm'));
assert(fs.readFileSync(path.join(room,'studio.js'),'utf8').includes(bytes.toString('base64')));
const api=new WebAssembly.Instance(new WebAssembly.Module(bytes)).exports;
const faces=[0,1].map(f=>new Float64Array(api.memory.buffer,api.buffer(f),3*N));
const axis=new V(1,2,3).normalize(),offset=new V(-1,2,1);
const pos=(j,r,f)=>new V(.005*j,.006*r,(r===40?0:.03*Math.sin(Math.PI*r/40))*(f?1:-1));
for(const [f,p] of faces.entries()){
 for(let i=0;i<N;i++)pos(i%W,Math.floor(i/W),f).toArray(p,i*3);
 api.pattern177(f);
}
const point=(p,i)=>new V().fromArray(p,3*i);
function peak(p){
 let m=0;
 for(let i=N-W+1;i<N;i++)m=Math.max(m,point(p,i).distanceTo(point(p,i-1)));
 return m;
}
function run(angle){
 for(const [f,p] of faces.entries())for(let i=0;i<N;i++){
  const j=i%W,r=Math.floor(i/W),pt=pos(j,r,f);
  if(j===28)pt.applyAxisAngle(new V(1,0,0),.12);
  pt.applyAxisAngle(axis,angle).add(offset).toArray(p,i*3);
 }
 const initial=faces.map(p=>p.slice());
 api.coupled182();
 const out=[];
 for(const [f,p] of faces.entries()){
  assert(p.every(Number.isFinite));
  assert(peak(p)<peak(initial[f])*.6);
  for(let c=0;c<W;c++){
   let l=0,rest=0;
   for(let i=c+W;i<N;i+=W){
    l+=point(p,i).distanceTo(point(p,i-W));
    rest+=point(initial[f],i).distanceTo(point(initial[f],i-W));
   }
   assert(Math.abs(l-rest)<.000081);
   assert.deepEqual(point(p,c),point(initial[f],c));
   assert.deepEqual(point(p,N-W+c),point(faces[1-f],N-W+c));
  }
  for(let i=0;i<N;i++)out.push(point(p,i).sub(offset).applyAxisAngle(axis,-angle));
 }
 return out;
}
const reference=run(0);
let drift=0;
for(const a of [.23,.9,2,3.14])run(a).forEach((v,i)=>drift=Math.max(drift,v.distanceTo(reference[i])));
console.log('Paired hem peak (m)',peak(faces[0]),'rotation drift (m)',drift);
assert(drift<1e-8);
