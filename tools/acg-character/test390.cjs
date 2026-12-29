const assert=require('node:assert/strict'),fs=require('node:fs');
const root=__dirname+'/../../Art/_incoming/astraArt18/fitting/';
function solver(id){
 const k=new WebAssembly.Instance(new WebAssembly.Module(fs.readFileSync(root+'perf'+id+'/strip329.wasm'))).exports;
 const trig=new Float64Array(k.memory.buffer,k.circle(),24);
 for(let j=0;j<12;j++){trig[2*j]=Math.cos(j*Math.PI/6);trig[2*j+1]=Math.sin(j*Math.PI/6)}
 return (n,a,b,args)=>{
  const x=new Float64Array(k.memory.buffer,k.sleeve(0),n*10);
  const y=new Float64Array(k.memory.buffer,k.sleeve(1),n*10);
  x.set(a);y.set(b);k.shell(n,1,-1,...args);
  return {x,y,skips:k.skipped390?.()};
 };
}
const control=solver(389),test=solver(390);
let seed=781,checks=0,visited=0,ms=[0,0],skips;
const rand=()=>((seed=Math.imul(seed,1664525)+1013904223)>>>0)/2**32-.5;
for(const h of [2,3,8,41,64,4])for(const rough of [0,.0001,.001,.01]){
 const n=h*57,panels=[1,-1].map(sign=>{
  const a=new Float64Array(n*10);
  for(let i=0;i<n;i++){
   const v=[rand()*rough*100,rand()*rough*100,sign],l=Math.hypot(...v);
   const dir=v.map(x=>x/l);
   a.set([i%57*.004,Math.floor(i/57)*.004,rand()*rough,...dir,...dir,.0015+rand()*.0005],i*10);
  }
  if(rough===.001)a.copyWithin(10,0,3);
  return a;
 });
 for(const args of [[2,4,.35,0,0],[4,6,.84,1,0],[2,2,.84,1,1],[5,5,.45,1,0]]){
  const values=[];
  for(const j of checks%2?[0,1]:[1,0]){
   const t=performance.now();
   values[j]=[control,test][j](n,...panels,args);ms[j]+=performance.now()-t;
  }
  for(const key of ['x','y'])assert.deepEqual(values[0][key],values[1][key]);
  panels[0].set(values[0].x);panels[1].set(values[0].y);
  visited+=2*((n-114)*args[0]+57*args[1]);skips=values[1].skips;checks++;
 }
}
assert(skips>0&&skips<visited);console.log({checks,visited,skips,ms});
