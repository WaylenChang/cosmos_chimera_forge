const fs=require('node:fs'),assert=require('node:assert/strict'),THREE=require('../../vendor/three.min.js');
const V=THREE.Vector3,dir=__dirname+'/../../Art/_incoming/astraArt18/fitting/';
function solver(room){
 const src=fs.readFileSync(dir+room+'/studio.js','utf8');
 const start=src.indexOf('function armContact196(',room!=='release-326'?src.indexOf('function worker335('):0);
 const end=src.indexOf('function sleevePaths(',start);
 assert(start>=0&&end>start);
 const packed=room!=='release-326';
 const body=packed?src.slice(start,end).replace('const k=4*results[2*i]', 'seen.push(results[2*i+1]);const k=4*results[2*i]'):
  src.slice(start,end).replace('visit(root);if(best===Infinity)continue;', 'visit(root);if(best===Infinity)continue;seen.push(best);');
 assert(body.includes('seen.push('));
 const seen=[];
 const api=packed?new WebAssembly.Instance(new WebAssembly.Module(fs.readFileSync(dir+room+'/strip329.wasm'))).exports:null;
 const make=Function('seen','cloth331','data',body+';return armContact196')(seen,api,{pose:new Float64Array(27)});
 return {make,seen};
}
const a=solver('release-326'),b=solver(process.argv.includes('--378')?'perf378':'perf365');
let seed=345;
const rnd=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296-.5)*.08;
const v=()=>new V(rnd(),rnd(),rnd());
const points=Array.from({length:300},v);
const triangles=Array.from({length:100},(_,i)=>[3*i,3*i+1,3*i+2]);
triangles.unshift(triangles[7],triangles[7]);
const faces=Array.from({length:2},()=>[Array.from({length:150},(_,i)=>i)]);
const args=[THREE,triangles,faces,(i,p)=>p.copy(points[i]),'Left'];
const control=a.make(...args),trial=b.make(...args);
let queries=0,hits=0;
for(let round=0;round<12;round++){
 for(const p of points)p.copy(v());
 if(round%3===1)for(let i=0;i<points.length;i+=3)points[i].set(-.05,-.05,-.05);
 if(round%3===2)for(const p of points)p.x=0;
 control.invalidate();trial.invalidate();
 const x=Array.from({length:2},()=>Array.from({length:4674},v));
 const y=x.map(f=>f.map(p=>p.clone()));
 for(const probe of [true,false,true]){
  a.seen.length=b.seen.length=0;
  const n=control(x,probe);
  assert.equal(trial(y,probe),n);
  assert.deepStrictEqual(b.seen,a.seen);
  hits+=n;queries+=a.seen.length;
 }
 assert.deepStrictEqual(x,y);
}
assert(queries>100&&hits>100);
console.log({matchedTriangleIds:queries,hits});
