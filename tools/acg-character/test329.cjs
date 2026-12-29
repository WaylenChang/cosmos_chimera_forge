const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path');
const V=require('../../vendor/three.min.js').Vector3;
const src=fs.readFileSync(path.resolve(__dirname,'../../Art/_incoming/astraArt18/fitting/perf329/studio.js'),'utf8');
const api=Function('V','window',src.slice(src.indexOf(' function project296('),src.indexOf(' function precondition291('))+
 'return {strip291,originalStrip329,stats329}')(V,{});
function fixture(seed,width,closed,scale,height=10){
 const random=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/2**32-.5);
 const group=Array.from({length:closed?3:1},(_,k)=>{
  const n=width*height;
  const world=Array.from({length:n},(_,i)=>new V((i%width+width*k+random())*.01,Math.floor(i/width)*.01,random()*.02));
  if(seed%2===0)world[width].copy(world[0]);
  return {world,start301:world.map(v=>v.clone()),n,width,fabric:{give:k?.03:0},tension301:scale,
   length:world.map(()=>.01),restWidth:world.map(()=>.01),join:world.map(()=>.01)};
 });
 group.forEach((s,i)=>s.prev=group[(i+group.length-1)%group.length]);
 return group;
}
for(const closed of [true,false])for(const w of [1,2,3,8,17,33,57,129])
 for(const scale of [0,.1,.35,1])for(const passes of [0,1,48]){
  const a=fixture(42,w,closed,scale),b=fixture(42,w,closed,scale);
  api.originalStrip329(a,closed,passes);
  api.strip291(b,closed,passes);
  for(let j=0;j<a.length;j++)assert.deepStrictEqual(a[j].world,b[j].world);
 }
assert.equal(api.stats329.fallback,0);
console.log('192 configurations passed',api.stats329);
for(const name of ['originalStrip329','strip291','strip291','originalStrip329']){
 const inputs=Array.from({length:8},(_,i)=>fixture(i,57,true,1,40));
 const t=performance.now();
 for(const a of inputs)api[name](a,true,48);
 console.log(name,(performance.now()-t)/inputs.length);
}
