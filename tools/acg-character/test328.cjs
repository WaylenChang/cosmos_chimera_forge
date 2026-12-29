/* Differential checks for the modified Release 326 cloth loops. */
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const THREE = require('../../vendor/three.min.js');
const V = THREE.Vector3;
function kernels(room) {
  const source = fs.readFileSync(path.resolve(__dirname,
    '../../Art/_incoming/astraArt18/fitting',room,'studio.js'),'utf8');
  function block(start,end) {
    const i = source.indexOf(' function '+start+'(');
    const j = source.indexOf(' function '+end+'(',i);
    assert(i>=0 && j>i);
    return source.slice(i,j);
  }
  return Function('THREE','V',block('inner292','relax305')+block('fold212','relax212')+
    'return {inner292,orient291,fold212}')(THREE,V);
}
const control = kernels('release-326'), candidate = kernels('perf328');
function fixture(seed,width,height) {
  const rand = () => ((seed = (Math.imul(seed,1664525)+1013904223)>>>0)/2**32-.5);
  const n = width*height, index = [];
  const pattern = Array.from({length:n},(_,i)=>{
    if(i>=width && i%width)index.push(i-width-1,i-width,i,i-width-1,i,i-1);
    return new V(i%width*.01,Math.floor(i/width)*.01,0);
  });
  const jitter = scale => new V(rand()*scale,rand()*scale,rand()*scale);
  const gap = pattern.map(()=>.002+.001*rand());
  const innerCut = pattern.map((p,i)=>p.clone().add(new V(0,0,gap[i])));
  const world = pattern.map(p=>p.clone().add(jitter(.005)));
  const guide = pattern.map(()=>new V(0,0,1).add(jitter(3)).normalize());
  const lining = world.map((p,i)=>p.clone().addScaledVector(guide[i],gap[i]));
  return {width,pattern,innerCut,world,lining,gap,guide,t:{geo:{index:{array:index}}}};
}
let moves = 0;
for(let seed=1;seed<=40;seed++){
  const a=fixture(seed,5+seed%10,9), b=fixture(seed,a.width,9);
  for(let round=0;round<2;round++){
    for(const [fn,arg] of [['orient291',false],['inner292',6],['orient291',true]]){
      control[fn](a,arg);
      candidate[fn](b,arg);
      assert.deepStrictEqual(a.lining,b.lining,fn+' seed '+seed);
    }
    for(const s of [a,b])s.world[seed].z+=.003;
  }
  const x=fixture(seed,57,6), y=fixture(seed,57,6);
  const before=x.world.map(p=>p.clone());
  for(const [k,s] of [[control,x],[candidate,y]])
    k.fold212(s.world,s.pattern,s.guide,s.gap,1,3,true,true);
  assert.deepStrictEqual(x.world,y.world,'fold seed '+seed);
  moves+=x.world.filter((p,i)=>!p.equals(before[i])).length;
}
assert(moves>0);
console.log('40 differential fixtures passed, sleeve vertices changed:',moves);
