const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const THREE=require('../../vendor/three.min.js'),V=THREE.Vector3;
function load(room){
 const source=fs.readFileSync(path.resolve(__dirname,'../../Art/_incoming/astraArt18/fitting',room,'studio.js'),'utf8');
 const block=(a,b)=>source.slice(source.indexOf(a),source.indexOf(b,source.indexOf(a)));
 const test=room==='perf330';
 const js=(test?block('const module330=','function waistPanels('):'')+
   block(test?' const sleeve330=':' function fold212(',' function relax212(');
 return Function('V','THREE','window',js+'return {fold212,stats:window.foldStats330}')(V,THREE,{});
}
const base=load('release-326'),test=load('perf330');
const fixtureSource=fs.readFileSync(path.join(__dirname,'test328.cjs'),'utf8');
const fixture=Function('V',fixtureSource.slice(fixtureSource.indexOf('function fixture('),fixtureSource.indexOf('let moves'))+'return fixture')(V);
let moved=0;
for(const sign of [-1,1])for(const [paired,tension] of [[false,false],[true,false],[true,true]]){
 for(let seed=1;seed<=40;seed++){
  const a=fixture(seed,57,seed+3),b=fixture(seed,57,seed+3);
  if(seed%2===0)for(const s of [a,b])s.world[66].copy(s.world[65]);
  const before=a.world.map(p=>p.clone());
  for(const [api,s] of [[base,a],[test,b]])api.fold212(s.world,s.pattern,s.guide,s.gap,sign,3,paired,tension);
  assert.deepStrictEqual(a.world,b.world,'seed '+seed);
  moved+=a.world.filter((p,i)=>!p.equals(before[i])).length;
 }
}
assert.equal(test.stats.jobs,240);assert.equal(test.stats.fallback,0);assert(moved>0);
console.log(test.stats,moved);
for(const k of [base,test,test,base]){
 const inputs=Array.from({length:15},(_,i)=>fixture(i,57,41));
 const t=performance.now();
 for(const s of inputs)k.fold212(s.world,s.pattern,s.guide,s.gap,1,3,true,false);
 console.log(k===test?'Wasm':'JS',(performance.now()-t)/inputs.length);
}
