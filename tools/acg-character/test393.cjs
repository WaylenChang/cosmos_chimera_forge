const fs=require('node:fs'),assert=require('node:assert/strict');
const root=__dirname+'/../../Art/_incoming/astraArt18/fitting/';
function solver(id){
 const api=new WebAssembly.Instance(new WebAssembly.Module(fs.readFileSync(root+'perf'+id+'/strip329.wasm'))).exports;
 const block=(k,count)=>new Float64Array(api.memory.buffer,api.panelBuffer(k),count);
 return ({n,w,faces,tri,fields})=>{
  for(const [k,data] of fields.entries())block(k,data.length).set(data);
  new Int32Array(api.memory.buffer,api.panelBuffer(6),tri.length).set(tri);
  api.panel(n,w,faces);
  return [block(1,n*3),block(4,n*3),block(7,faces*3)];
 };
}
function fixture(w,h,seed){
 const n=w*h,tri=[],fields=Array.from({length:6},(_,i)=>new Float64Array((i===5?1:3)*n));
 const rnd=()=>((seed=Math.imul(seed,1664525)+1013904223)>>>0)/2**32-.5;
 for(let i=0;i<n;i++){
  const c=i%w,r=Math.floor(i/w),x=c*.009,y=-r*.01,z=Math.cos(.05*c)*.02;
  fields[0].set([x,y,z],3*i);
  fields[1].set([x+.0002*rnd(),y,z+.003+.0003*rnd()],3*i);
  fields[2].set([x+.001*rnd(),y,z+.0001*rnd()],3*i);
  fields[3].set([0,0,1],3*i);
  fields[5][i]=i%251?.003:0;
  if(r&&c)tri.push(i-w-1,i,i-w,1,i-w-1,i-1,i,1);
 }
 return {n,w,tri:Int32Array.from(tri),faces:tri.length/4,fields};
}
const a=solver(387),b=solver(393);
const samples=[1,2,3,4,5,15,27,57].flatMap(w=>[1,2,9,27,41].map(h=>fixture(w,h,h+w)));
for(const item of samples)assert.deepEqual(a(item),b(item));
const live=samples.filter(q=>q.n>=300);
for(const solve of [a,b,b,a,b,a,a,b]){
 const t=performance.now();
 for(let i=0;i<8;i++)for(const sample of live)solve(sample);
 console.log(solve===a?387:393,performance.now()-t);
}
