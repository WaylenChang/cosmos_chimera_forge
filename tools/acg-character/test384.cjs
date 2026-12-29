const assert=require('node:assert/strict'),fs=require('node:fs'),THREE=require('../../vendor/three.min.js');
const root=__dirname+'/../../Art/_incoming/astraArt18/fitting/';
const api=new WebAssembly.Instance(new WebAssembly.Module(fs.readFileSync(root+'perf384/strip329.wasm'))).exports;
const window={waistStats351:{written384:0}};
const write=Function('THREE','window',fs.readFileSync(__dirname+'/cut384.js','utf8')+'\nreturn write384')(THREE,window);
const src=fs.readFileSync(root+'release-326/studio.js','utf8');
const i=src.indexOf('  for(const {map,p,t} of pieces){'),end=src.indexOf('   t.dirty=true;p.needsUpdate=true;',i);
assert(i>0&&end>i);
const ref=Function('V','pieces','nodes','columns','closed','const delta=new V(),tmp=new V();'+src.slice(i,end)+'}');
const V=THREE.Vector3,vec=i=>new V(Math.sin(i),Math.cos(i),i*.0002);
let written=0;
for(const closed of [false,true])for(const n of [1,4096,8301]){
 const frames=Array.from({length:63},()=>({inv:new THREE.Matrix3()}));
 const map=Array.from({length:n},(_,i)=>({i,index:i%72,next:(i+1)%72,a:i%17/16,b:i%13/12,frame:frames[i%63]}));
 const a={},b={};
 for(let step=0;step<7;step++){
  const nodes=Array.from({length:80},(_,i)=>({x:vec(i+step),shift:vec(step*3-i)}));
  a.carrier322=b.carrier322=nodes.map((_,i)=>({x:vec(i-step)}));
  frames.forEach(({inv},i)=>inv.fromArray(Array.from({length:9},(_,j)=>Math.cos(i-j+step))));
  const p=new THREE.Float32BufferAttribute(Array.from({length:n*3},(_,i)=>Math.sin(step+i)),3),q=p.clone();
  ref(V,[{map,p,t:a}],nodes,8,closed);
  assert(write(map,nodes,8,closed,b,q,api));
  assert.deepEqual(p.array,q.array);assert.deepEqual(a.slip322,b.slip322);written+=n;
 }
}
assert.equal(window.waistStats351.written384,written);
console.log('Matched current vertices and slip',written);
