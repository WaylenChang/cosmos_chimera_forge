const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const V=require('../../vendor/three.min.js').Vector3;
const code=fs.readFileSync(path.join(process.argv[2],'studio.js'),'utf8');
const start=code.indexOf(' function project296('),end=code.indexOf(' function ring290(',start);
assert(start>0&&end>start);
const kernel=code.slice(start,end);
assert(!/chr_|\.clip|\.motion/.test(kernel));
const project=Function(kernel+';return project296')();
const axis=new V(1,2,3).normalize(),offset=new V(.14,-.28,.31);
function apply(p){return p.applyAxisAngle(axis,.71).add(offset)}
function solve(raw){
 const x=raw.map(p=>p.clone()),line=new V(),d=new V();
 for(let i=1;i<x.length;i++){
  project(x,raw,i,1,.012,line,d);
  const edge=x[i].clone().sub(x[i-1]),t=raw[i].clone().sub(raw[i-1]);
  assert(Math.abs(edge.length()-.012)<1e-12);
  if(t.lengthSq()>1e-16)assert(edge.dot(t)>0);
 }
 assert.deepEqual(x[0],raw[0]);
 return x;
}
for(const scale of [.01,.1,.25,.5,.99,1,1.2,2]){
 const raw=Array.from({length:35},(_,i)=>new V(scale*.012*i,scale*.006*Math.sin(i*.5),scale*.008*Math.cos(i*.8)));
 const x=solve(raw),y=solve(raw.map(p=>apply(p.clone())));
 x.forEach((p,i)=>assert(apply(p).distanceTo(y[i])<1e-10));
}
console.log('Compressed and stretched curves preserve forward progress, pitch, anchors and rigid transforms');
