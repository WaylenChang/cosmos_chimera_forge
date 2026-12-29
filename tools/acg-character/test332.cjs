const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const V=require('../../vendor/three.min.js').Vector3;
function solver(room){
 const src=fs.readFileSync(path.resolve(__dirname,'../../Art/_incoming/astraArt18/fitting',room,'studio.js'),'utf8');
 const section=(a,b)=>{
  const i=src.indexOf(a),j=src.indexOf(b,i);
  assert(i>=0&&j>i,a);
  return src.slice(i,j);
 };
 const candidate=room==='perf332';
 const js=(candidate?section('const module330=','function waistPanels('):'')+
  section(' function project296(',' function face309(')+section(' function relax305(',' function state318(')+
  section(candidate?' const stats332=':' function cloth290(',' function lining289(');
 return Function('V','window',js+'return {run:cloth290,stats:window.ringStats332}')(V,{});
}
const base=solver('release-326'),test=solver('perf332');
function scene(seed){
 const random=()=>((seed=Math.imul(seed,1664525)+1013904223)>>>0)/2**32-.5;
 const pieces=[];
 for(const [width,h,count,give,fold] of [[15,19,3,.08,.12],[27,27,2,0,.32],[4,10,1,0,0],[15,7,1,0,.05]]){
  const group=[];
  for(let m=0;m<count;m++){
   const n=width*h;
   const pattern=Array.from({length:n},(_,i)=>{
    const a=2*Math.PI*(m*width+i%width)/(width*count);
    return new V(.1*Math.cos(a),-.01*Math.floor(i/width),.1*Math.sin(a));
   });
   const world=pattern.map(v=>v.clone().add(new V(random(),random(),random()).multiplyScalar(.03)));
   if(m===0)world[width+1].copy(world[width]);
   group.push({n,width,pattern,world,length:pattern.map((p,i)=>i<width?0:p.distanceTo(pattern[i-width])),
     start301:world.map(p=>p.clone()),fabric:{give,fold}});
  }
  if(count>1)group.forEach((s,i)=>{s.next=group[(i+1)%count];s.prev=group[(i+count-1)%count]});
  pieces.push(...group);
 }
 return pieces;
}
for(let seed=0;seed<10;seed++){
 const a=scene(seed),b=scene(seed);
 if(seed%2){a.reverse();b.reverse()}
 for(const scale of [1,.35,.1,0]){
  for(const [api,s] of [[base,a],[test,b]]){
   for(const x of s)x.tension301=scale;
   api.run(s,48);
  }
  for(let j=0;j<a.length;j++){
   assert.deepStrictEqual(a[j].world,b[j].world,'world '+seed+' '+scale+' '+j);
   assert.deepStrictEqual(a[j].offset,b[j].offset,'offset '+seed);
  }
 }
}
assert.deepStrictEqual(test.stats,{jobs:40,fallback:0});
console.log(test.stats);
for(const api of [base,test,test,base]){
 const s=scene(42);
 const start=performance.now();
 for(let j=0;j<10;j++)api.run(s,48);
 console.log(api===base?'JS':'Wasm',(performance.now()-start)/10);
}
