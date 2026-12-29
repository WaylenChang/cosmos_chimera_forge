const fs=require('node:fs'),assert=require('node:assert/strict');
const V=require('../../vendor/three.min.js').Vector3;
const src=fs.readFileSync(process.argv[2],'utf8');
const start=src.indexOf(' function bounded215('),stop=src.indexOf(' // Keep the original pressure-only',start);
assert(start>0&&stop>start);
const block=src.slice(start,stop);
assert(!/chr_|\.clip|\.motion/.test(block));
const make=x=>[[new V(x,0,0)],[new V(x,0,0)]];
const copy185=(a,b)=>a.forEach((s,f)=>s[0].copy(b[f][0]));
const build=Function('draw154','dirs172','prior215','seed215','copy185','make','trial',`
 const N=1,start201=make(0),stuck201=make(0),normal201=make(0);
 let slip201=0,current;
 function route185(){
  current=trial(draw154[0][0].x,slip201);
  draw154[0][0].x=current.id;
  dirs172[0][0].x=current.id;
 }
 const resolve196=()=>current.hits;
 const strain201=()=>current;
 ${block}
 return {contact201,bounded215,slip:()=>slip201};
`);
for(const [ready,good,expected] of [[false,true,1],[true,true,4],[true,false,1]]){
 const draw=make(0),dirs=make(0),prior=make(2);
 let calls=0;
 const solver=build(draw,dirs,prior,ready,copy185,make,(x,slip)=>{
  const id=++calls;
  assert.equal(slip,(id-1)%2);
  assert.equal(x,id<3?0:id<5?2:1);
  return {id,hits:id<=2?id:0,residual:good&&id===4?.00008:id>2?.001:.00008,energy:.1,load:.02};
 });
 assert.equal(solver.contact201().id,expected);
 assert.equal(draw[0][0].x,expected);
 assert.equal(dirs[0][0].x,expected);
 assert.equal(solver.slip(),0);
 assert.equal(prior[0][0].x,2);
 assert.equal(calls,ready?(good?4:6):2);
}
console.log('Prior state eligibility, rollback, candidate isolation and length rejection passed');

if(block.includes('best.load<=.04'))for(const key of ['accept','hem','hits','energy','residual','tension','disabled']){
 const draw=make(0),dirs=make(0),prior=make(2);
 let count=0;
 const solver=build(draw,dirs,prior,key!=='disabled',copy185,make,(x,slip)=>{
  const id=++count;
  assert.equal(x,id<=2?0:1);
  assert.equal(slip,(id-1)%2);
  const initial={hits:0,residual:0,load:.3,energy:1,peak:[.09,.01],tension:[.09,0],hem:.01,id};
  if(id<=2)return initial;
  const trial={...initial,load:.15,peak:[.045,.009],tension:[.045,0],energy:.5};
  if(key!=='accept')trial[key]=key==='tension'?[.045,.001]:2;
  return trial;
 });
 const id=key==='accept'?3:1;
 assert.equal(solver.contact201().id,id);
 assert.equal(draw[0][0].x,id);
 assert.equal(dirs[0][0].x,id);
 assert.equal(count,key==='disabled'?2:4);
 assert.equal(solver.slip(),0);
}
