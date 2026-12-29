// Validate the browser import contract in memory. No test data is stored in the lab.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const vm=require('node:vm');
const source=fs.readFileSync(path.join(__dirname,'..','animation-lab.js'),'utf8');
const start=source.indexOf(' const wheelKeys='),end=source.indexOf(' function gpuRecords()');
assert(start>0&&end>start);
const {checkGPU,gpuRevs}=vm.runInNewContext("(()=>{const storage='';"+source.slice(start,end)+";return {checkGPU,gpuRevs}})()");
const key='nio42',data={frames:[[0],[67]],sha256:'contract-test'};
const xyz=Array.from({length:51},(_,i)=>i<3?0:i*.006);
for(const method of ['gvhmr','sam3d']){
 const sample=[1,131071,xyz];
 const layers={[method]:[sample,null]};
 if(method==='gvhmr')layers.gvworld=[sample,sample];
 else sample.push([[13,Array(63).fill(0)]]);
 const r={key,schema:1,revision:gpuRevs[method],method,times:[0,67],sha256:data.sha256,layers};
 assert.equal(checkGPU(r,key,data),layers);
 for(const alter of [
  d=>d.revision='old',d=>d.sha256='mismatch',d=>d.times[1]++,d=>d.layers[method].pop(),
  d=>d.layers[method][0][2].pop(),d=>d.layers[method][0][2][15]=NaN,
  d=>d.layers[method][0][2].fill(0),d=>d.layers[method][0][2][0]=5,
  d=>d.layers[method][0][3]=[[13,[0,0]]],d=>d.layers.extra=[]
 ]){
  const bad=structuredClone(r);alter(bad);assert.throws(()=>checkGPU(bad,key,data));
 }
}
console.log('Import schema accepted both model layouts and rejected 20 invalid records.');
