// Numeric regression checks without a new browser or a simulated clock.
const fs=require('node:fs');
const assert=require('node:assert/strict');
const path=require('node:path');
const root=path.join(__dirname,'../../Art/_incoming/astraArt18/fitting');
const THREE=require('../../vendor/three.min.js');
const read=file=>fs.readFileSync(path.join(root,file),'utf8');
function normal(version){
 const js=read('perf'+version+'/studio.js');
 const source=js.slice(js.indexOf('function normals94('),js.indexOf('// Only the grouping survives'));
 const extra=version===415?js.slice(js.indexOf('const face415='),js.indexOf('const workerSource415=')):'';
 return Function('THREE', extra+'\n'+source+'\nreturn normals94;')(THREE);
}
const first=normal(414),second=normal(415);
let seed=1991;
function number(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
for(const count of [3,21,570,1458,4674,42000,42001]){
 const g=new THREE.BufferGeometry();
 const values=Float32Array.from({length:count*3},()=>2*number()-1);
 const indices=Array.from({length:6*count},()=>Math.floor(number()*count));
 g.setAttribute('position',new THREE.BufferAttribute(values,3));
 g.setAttribute('normal',new THREE.BufferAttribute(new Float32Array(count*3),3));
 g.setIndex(indices);
 const other=g.clone();
 first(g);second(other);
 assert.deepEqual(other.attributes.normal.array,g.attributes.normal.array);
 assert.deepEqual(other.attributes.position.array,g.attributes.position.array);
}
const grid=new WebAssembly.Instance(new WebAssembly.Module(
 fs.readFileSync(path.join(root,'kernels415/grid415.wasm'))),{env:{angle:Math.atan2}}).exports;
assert.throws(()=>grid.waist415(0,3000,15,.01,1),WebAssembly.RuntimeError);
assert.throws(()=>grid.waist415(0,285,15,.01,1),WebAssembly.RuntimeError);
assert.throws(()=>grid.normal415(100,1),WebAssembly.RuntimeError);
console.log('7 matching normal buffers, 3 rejected invalid grids / layouts');
