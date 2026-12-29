const fs=require('node:fs'),assert=require('node:assert/strict'),path=require('node:path');
const dir=process.argv[2],N=57*41,W=57;
const blob=fs.readFileSync(path.join(dir,'weave.wasm'));
assert(fs.readFileSync(path.join(dir,'studio.js'),'utf8').includes(blob.toString('base64')));
const api=new WebAssembly.Instance(new WebAssembly.Module(blob)).exports;
const faces=[0,1].map(f=>new Float64Array(api.memory.buffer,api.buffer(f),N*3));
function yarns(p){
 const sums=new Float64Array(W);
 let error=0;
 for(let i=W;i<N;i++){
  let d=0;
  for(let k=0;k<3;k++)d+=(p[i*3+k]-p[(i-W)*3+k])**2;
  sums[i%W]+=Math.sqrt(d);
  error+=(Math.sqrt(d)-.01)**2;
 }
 return {sums,error};
}
let peak=0;
for(let t=0;t<12;t++){
 for(const [f,p] of faces.entries()){
  for(let i=0;i<N;i++)p.set([.006*(i%W),.01*Math.floor(i/W),1+f],i*3);
  api.pattern177(f);
  for(let i=W;i<N-W;i++){
   const r=Math.floor(i/W),c=i%W;
   p[i*3+1]+=.003*Math.sin(2*r+t);
   p[i*3+2]+=.001*Math.sin(.2*c+.6*r+.1*t);
  }
 }
 const saved=faces.map(p=>p.slice());
 api.redistribute179();
 for(const [f,p] of faces.entries()){
  const original=saved[f],a=yarns(original),b=yarns(p);
  assert.deepEqual(p.slice(0,3*W),original.slice(0,3*W));
  assert.deepEqual(p.slice(-3*W),original.slice(-3*W));
  assert(b.error<a.error);
  for(let c=0;c<W;c++)peak=Math.max(peak,Math.abs(a.sums[c]-b.sums[c]));
 }
}
console.log('Peak drift across 1368 yarns (m)',peak);
assert(peak<1e-11);
