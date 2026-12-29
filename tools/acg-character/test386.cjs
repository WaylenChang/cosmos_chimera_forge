// Compare every lane of the strip buffer, including signed zero, before timing.
const fs=require('node:fs'),assert=require('node:assert/strict');
const base=__dirname+'/../../Art/_incoming/astraArt18/fitting/';
function load(id){
 const api=new WebAssembly.Instance(new WebAssembly.Module(fs.readFileSync(base+'perf'+id+'/strip329.wasm'))).exports;
 return {api,row:new Float64Array(api.memory.buffer,api.buffer(),8*api.capacity()),id};
}
const control=load(380),candidate=load(386);
function fixture(n,seed){
 const values=new Float64Array(8*n);
 const random=()=>((seed=Math.imul(1664525,seed)+1013904223)>>>0)/2**32;
 for(let i=0;i<n;i++){
  const angle=i*2*Math.PI/n,x=.12*Math.sin(angle),z=.12*Math.cos(angle);
  values.set([x+.012*random(),.54+.003*random(),z,x,.55,z,.01,.72/n],8*i);
 }
 return values;
}
function solve({api,row},values,closed,passes,scale){
 row.set(values);api.solve(values.length/8,closed,passes,scale);
 return row.subarray(0,values.length);
}
let checks=0;
for(const n of [1,2,3,8,17,33,57,129,512,8192])for(const closed of [0,1])for(const scale of [0,.1,.35,1])for(const passes of [0,1,2,48]){
 const data=fixture(n,42);
 if(n>2)data.copyWithin(8,0,8);
 data[1]=data[4];data[0]=data[3];data[2]=data[5];data[6]=-0;
 assert.deepEqual(solve(candidate,data,closed,passes,scale),solve(control,data,closed,passes,scale));checks++;
}
console.log('Matched strip buffers',checks);
const data=Array.from({length:128},(_,i)=>fixture([45,54,108,135][i%4],i));
function bench(target){
 const t=performance.now();
 for(let j=0;j<6;j++)for(const v of data)solve(target,v,1,48,1);
 return performance.now()-t;
}
bench(control);bench(candidate);
for(const target of [control,candidate,candidate,control])console.log(target.id,bench(target));

const common=fs.readFileSync(__dirname+'/test355.cjs','utf8');
const {solver,scene}=Function('require','__dirname',common.slice(0,common.indexOf('const parallel='))+'return {solver,scene}')(require,__dirname);
const a=solver('perf380'),b=solver('perf386');
function measure(api){
 const groups=Array.from({length:64},(_,i)=>scene(i));
 const start=performance.now();
 for(const group of groups){
  for(const s of group)s.tension301=1;
  api.run(group,48);
 }
 const ms=performance.now()-start;
 return {ms,groups};
}
const x=measure(a),y=measure(b);
for(let i=0;i<x.groups.length;i++)for(let j=0;j<x.groups[i].length;j++)for(const k of ['world','offset'])
 assert.deepEqual(x.groups[i][j][k],y.groups[i][j][k]);
for(const q of [a,b,b,a])console.log('Coupled',q===a?380:386,measure(q).ms);
