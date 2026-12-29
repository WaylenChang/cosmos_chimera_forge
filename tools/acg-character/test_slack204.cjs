const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const V=require('../../vendor/three.min.js').Vector3;
const W=57,N=W*41,offset=new V(1,2,3),axis=new V(0,0,1);
const rest=(c,r,f)=>new V(.005*c,.006*r,(r===40?0:.03*Math.sin(Math.PI*r/40))*(f?1:-1));
const read=(p,i)=>new V().fromArray(p,i*3);
function edge(p){
 let length=0;
 for(let i=N-W+1;i<N;i++)length+=read(p,i).distanceTo(read(p,i-1));
 return length;
}
function solve(dir,angle){
 const bytes=fs.readFileSync(path.join(dir,'weave.wasm'));
 const api=new WebAssembly.Instance(new WebAssembly.Module(bytes)).exports;
 const faces=[0,1].map(f=>new Float64Array(api.memory.buffer,api.buffer(f),3*N));
 for(const [f,p] of faces.entries()){
  for(let i=0;i<N;i++)rest(i%W,Math.floor(i/W),f).toArray(p,i*3);
  api.pattern177(f);
  for(let i=0;i<N;i++){
   const c=i%W,pivot=rest(c,0,f);
   read(p,i).sub(pivot).applyAxisAngle(axis,(c-28)*angle).add(pivot).add(offset).toArray(p,i*3);
  }
 }
 const before=faces.map(p=>p.slice());
 api.coupled182();
 for(const [f,p] of faces.entries()){
  assert(p.every(Number.isFinite));
  for(let c=0;c<W;c++){
   assert.deepEqual(read(p,c),read(before[f],c));
   assert.deepEqual(read(p,N-W+c),read(faces[1-f],N-W+c));
   let change=0;
   for(let i=c+W;i<N;i+=W)change+=read(p,i).distanceTo(read(p,i-W))-read(before[f],i).distanceTo(read(before[f],i-W));
   assert(Math.abs(change)<.000081);
  }
 }
 return [edge(before[0]),edge(faces[0])];
}
for(const angle of [0,-.001,.001,.002]){
 const [start,end]=solve(process.argv[2],angle);
 console.log(angle,start,end);
 if(angle>0)assert(end>start&&Math.abs(end-.28)<.00008);
 else assert(Math.abs(end-start)<1e-10);
}
