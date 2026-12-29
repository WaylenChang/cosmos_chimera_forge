/* Differential test of both lining passes, including material-frame output. */
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const V=require('../../vendor/three.min.js').Vector3;
function solver(room){
 const src=fs.readFileSync(path.resolve(__dirname,'../../Art/_incoming/astraArt18/fitting',room,'studio.js'),'utf8');
 const section=(a,b)=>{
  const i=src.indexOf(a),j=src.indexOf(b,i);
  assert(i>=0&&j>i,a);
  return src.slice(i,j);
 };
 const candidate=room==='perf331';
 const js=candidate?section('const module330=','function waistPanels(')+section(' function init331(',' function inner292('):
  section(' function inner292(',' function relax305(')+section(' function lining289(',' ring290(surfaces);');
 const body=section('   const {n,width,world,gap,lining,guide,innerCut}=surface;','    face309(surface);');
 return Function('V','window','const vectors=n=>Array.from({length:n},()=>new V());'+js+
  'return {run(surface){'+body+'},stats:window.panelStats331}')(V,{});
}
const base=solver('release-326'),test=solver('perf331');
const fixtureSource=fs.readFileSync(path.join(__dirname,'test328.cjs'),'utf8');
const fixture=Function('V',fixtureSource.slice(fixtureSource.indexOf('function fixture('),fixtureSource.indexOf('let moves'))+'return fixture')(V);
function input(seed,width,height){
 const s=fixture(seed,width,height);
 s.n=s.world.length;
 if(seed%3===0)s.world[2].copy(s.world[1]);
 if(seed%5===0)s.gap[2]=0;
 if(seed%7===0)s.t.geo.index.array.reverse();
 s.t.geo.index.array.push(0,1,s.n);
 return s;
}
for(const w of [2,3,5,11,19,57])for(let seed=1;seed<=18;seed++){
 const a=input(seed,w,seed+2),b=input(seed,w,seed+2);
 for(let round=0;round<2;round++){
  for(const [k,s] of [[base,a],[test,b]]){
   s.world[1].z+=.004;
   k.run(s);
  }
  for(const key of ['world','guide','lining','frame305'])assert.deepStrictEqual(b[key],a[key],key+' '+w+' '+seed);
  const axes=s=>s.fans.map(f=>f.map(t=>t.axis));
  assert.deepStrictEqual(axes(a),axes(b));
 }
}
assert.deepStrictEqual(test.stats,{jobs:216,fallback:0});
console.log(test.stats);
for(const k of [base,test,test,base]){
 const s=input(3,33,40);
 k.run(s);
 const start=performance.now();
 for(let j=0;j<12;j++)k.run(s);
 console.log(k===test?'Wasm':'JS',(performance.now()-start)/12);
}
