// Check the actual compiled kernels independently of rendered images.
const fs=require('node:fs'),assert=require('node:assert/strict');
const module97=new WebAssembly.Module(fs.readFileSync(process.argv[2]));
const k=new WebAssembly.Instance(module97).exports;
k.memory.grow(16);
const ptr=Number(k.__heap_base),buf=new Float64Array(k.memory.buffer,ptr);
const face=[0,0,0, .04,0,0, 0,.04,0, 1];
for(let i=0;i<17;i++)buf.set(face,10*i);
k.refit(ptr,17);
for(const x of [0,.01,.02]){
 assert.equal(k.query(x,.01,0,x,.01,.046,0,0,-1,0,.084),.046);
 assert.equal(k.query(x,.01,0,x,.01,.046,0,0,-1,1,.084),.084);
}
assert.equal(k.query(.01,.01,0,.01,.01,.046,1,0,0,0,.084),.084);
let seed=713;
const rand=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
const src=fs.readFileSync(process.argv[3],'utf8');
const resolve=Function('contacts95','rain','return '+src.slice(src.indexOf('function resolve95('),src.indexOf('function contact95(')));
for(let run=0;run<128;run++){
 const n=50,nodes=Array.from({length:n},(_,i)=>({d:0,active:i>=2&&i<n-2}));
 const contacts=Array.from({length:250},(_,i)=>{
  const start=2*Math.floor(rand()*24),w=[0,1,2,3].map(j=>nodes[start+j].active?rand():0);
  const [a,b,c,d]=w,norm=w.reduce((s,x)=>s+x*x,0),need=rand()*.12-.028;
  buf.set([start,norm,need,...w],3*n+7*i);
  return {start,norm,need,a,b,c,d};
 });
 buf.fill(0,0,n);buf.set(nodes.map(o=>+o.active),n);
 resolve(contacts,true)(nodes,contacts.length);
 k.solve(ptr,ptr+n*8,ptr+n*16,n,ptr+n*24,contacts.length);
 assert.deepEqual([...buf.slice(0,n)],nodes.map(o=>o.d));
}
console.log('Boundary, parallel and sleeve filtering checks passed. 128 rail solves matched exactly.');
