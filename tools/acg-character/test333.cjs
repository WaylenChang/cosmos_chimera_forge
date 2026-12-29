const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const V=require('../../vendor/three.min.js').Vector3;
function solver(room){
 const src=fs.readFileSync(path.resolve(__dirname,'../../Art/_incoming/astraArt18/fitting',room,'studio.js'),'utf8');
 const section=(a,b)=>{
  const i=src.indexOf(a),j=src.indexOf(b,i);
  assert(i>=0&&j>i,a);
  return src.slice(i,j);
 };
 const candidate=room==='perf333';
 const js=(candidate?section('const module330=','function waistPanels('):'')+
  section(candidate?' const shellStats333=':' function shell210(',' function span270(');
 return Function('V','window',js+'return {run:shell210,stats:window.shellStats333}')(V,{});
}
const base=solver('release-326'),test=solver('perf333');
const source=fs.readFileSync(path.join(__dirname,'test328.cjs'),'utf8');
const fixture=Function('V',source.slice(source.indexOf('function fixture('),source.indexOf('let moves'))+'return fixture')(V);
function input(seed,height){
 const a=fixture(seed,57,height),b=fixture(seed+55,57,height);
 const grid=[a.world,b.world],field=[a.guide,b.guide],gauge=[a.gap,b.gap],sign=seed%2?[1,-1]:[-1,1];
 for(const i of [0,(height-1)*57])for(let j=i;j<i+57;j++){
  b.world[j].copy(a.world[j]);b.guide[j].copy(a.guide[j]);
 }
 if(seed%3===0)a.world[116].copy(a.world[115]);
 if(seed%4===0)for(let f=0;f<2;f++)for(const v of field[f])v.set(0,0,sign[f]);
 const original=field.map(face=>face.map(v=>v.clone()));
 return {grid,field,gauge,sign,original};
}
function step(api,s,pass,seams,limit,finish,exact){
 api.run(s.grid,s.field,s.gauge,s.sign,pass,seams,limit,s.original,finish,exact);
}
const modes=[[2,4,.35,false,false],[4,6,.84,true,false],[2,2,.84,true,true]];
for(let seed=1;seed<=12;seed++){
 const a=input(seed,seed+3),b=input(seed,seed+3);
 for(const args of modes){
  step(base,a,...args);step(test,b,...args);
  assert.deepStrictEqual(b.field,a.field,'director '+seed+' '+args);
  assert.deepStrictEqual(b.grid,a.grid);assert.deepStrictEqual(b.original,a.original);
 }
}
assert.deepStrictEqual(test.stats,{jobs:36,fallback:0});console.log(test.stats);
for(const api of [base,test,test,base]){
 const s=input(17,41);
 const start=performance.now();
 for(const args of modes)step(api,s,...args);
 console.log(api===base?'JS':'Wasm',performance.now()-start);
}
