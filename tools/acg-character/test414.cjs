// Compare the original 412 cuts with a real 414 worker, including ownership
// changes. No renderer or precomputed motion is needed for these fixtures.
const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path');
const {Worker:Thread}=require('node:worker_threads');
const threePath=require.resolve('../../vendor/three.min.js'),THREE=require(threePath);
const root=path.join(__dirname,'../../Art/_incoming/astraArt18/fitting');
const M=THREE.Matrix4;
const threads=[];
let omit=false;
class Worker {
 constructor(js){
  const pre="globalThis.THREE=require("+JSON.stringify(threePath)+");globalThis.self=globalThis;\n";
  const post="\nrequire('node:worker_threads').parentPort.on('message',data=>self.onmessage({data}));";
  const ready=new Int32Array(new SharedArrayBuffer(4));
  const init="const ready=require('node:worker_threads').workerData;Atomics.store(ready,0,1);Atomics.notify(ready,0);";
  this.inner=new Thread(pre+"(()=>{"+js+"})();"+post+init,{eval:true,workerData:ready});
  Atomics.wait(ready,0,0,5000);assert.equal(Atomics.load(ready,0),1);
  threads.push(this.inner);
 }
 postMessage(data){if(!omit)this.inner.postMessage(data)}
 terminate(){this.inner.terminate()}
}
class Source { constructor(parts){this.code=parts.join('')} }
class LocalURL extends URL {
 static createObjectURL(blob){return blob.code}
 static revokeObjectURL(){}
}
function finish(targets){
 const table=new Map();
 for(const {m,geo} of targets){
  const {skinIndex:ids,skinWeight:w}=geo.attributes;
  table.set(m,{m,k:0,ids,w,f:new M(),inverse:new THREE.Matrix3()});
 }
 return {frames413:new Map([[0,table]])};
}
function make(version){
 const s=fs.readFileSync(path.join(root,'perf'+version,'studio.js'),'utf8');
 function block(a,b){
  const i=s.indexOf(a),j=s.indexOf(b,i);
  assert(i>=0&&j>i);return s.slice(i,j);
 }
 const source=block('function clothStep174','function limit313')+
  block('function slip322','function finishLane339')+
  block(version===412?'function waistPanels':'function cuts413','function armContact196');
 const env={crossOriginIsolated:true,frameStats354:{rows:0,batches:0}};
 const step=Function('window','THREE','skirtFinish','Blob','URL','Worker','location',
  source+'\nreturn waistPanels();')(env,THREE,finish,Source,LocalURL,Worker,{href:'http://localhost/'});
 const skeleton={bones:[{matrixWorld:new M()},{matrixWorld:new M()}],boneInverses:[new M(),new M()]};
 const targets=['Red skirt','Over skirt','Apron'].map((part,k)=>{
  const n=k===2?80:320;
  const xyz=new Float32Array(n*3),ids=new Uint16Array(n*4),weights=new Float32Array(n*4);
  for(let i=0;i<n;i++){
   const a=(i%32)/32*Math.PI*2,r=.14+.018*k;
   xyz.set([r*Math.sin(a),1.071-.025*Math.floor(i/(n/10)),r*Math.cos(a)],i*3);
   const w=(i%23)/32;
   ids.set([0,1,0,0],4*i);weights.set([1-w,w,0,0],4*i);
  }
  const geo=new THREE.BufferGeometry();
  for(const [key,array,size] of [['position',xyz,3],['skinIndex',ids,4],['skinWeight',weights,4]])
   geo.setAttribute(key,new THREE.BufferAttribute(array,size));
  const m={name:part,userData:{studyPart:part},skeleton,geometry:geo,visible:true,
   matrixWorld:new M(),bindMatrix:new M(),bindMatrixInverse:new M()};
  return {geo,m,source:geo.clone()};
 });
 const fields=new Float32Array(8320).fill(.151);
 const legs={frame318(){},snapshot413(a,b){new M().toArray(a);new M().toArray(a,16);b.set(fields)},
  export362(a,b){for(let j=0;j<3;j++)new M().toArray(a,16*j);if(b)b.set(fields)}};
 function advance(k,dt,early){
  skeleton.bones[1].matrixWorld.makeRotationX(.021*k).setPosition(.01*Math.sin(k),.008*k,0);
  for(const t of targets){
   t.geo.attributes.position.array.set(t.source.attributes.position.array);
   t.dirty=false;
  }
  targets[2].m.visible=k<6||k>=8;
  if(k===10){
   const w=targets[0].geo.attributes.skinWeight;
   for(let i=0;i<w.count;i+=23)w.setXYZW(i,.875,.125,0,0);
   w.needsUpdate=true;
  }
  if(early)step.early413?.(targets,dt,legs);
  const result=step(targets,dt,legs);
  if(result.packed413){
   for(const row of result.frames413.get(0).values()){
    const expect=new M();expect.elements.fill(0);
    for(let j=0;j<4;j++){
     const weight=row.w.array[j],bone=skeleton.bones[row.ids.array[j]].matrixWorld;
     if(weight)for(let i=0;i<16;i++)expect.elements[i]+=bone.elements[i]*weight;
    }
    assert.deepEqual(row.f.elements,expect.elements);
    assert.deepEqual(row.inverse.elements,new THREE.Matrix3().setFromMatrix4(expect).invert().elements);
   }
  }
  return targets.map(t=>[t.dirty,t.geo.attributes.position.array,t.motion413?
   [...t.motion413]:t.slip322?.flatMap(v=>v.toArray())]);
 }
 return {advance,env,skeleton};
}
async function main(){
 const control=make(412),candidate=make(414);
 const steps=[0,1/30,1/30,0,1/30,.04,1/30,1/30,-1,1/30,1/30,1/30];
 for(const [i,dt] of steps.entries()){
  omit=i===4;
  const expected=control.advance(i,dt,false);
  const actual=candidate.advance(i,dt,i!==3);
  assert.deepEqual(actual,expected,'Cut, velocity history or displacement drift at step '+i);
  assert.deepEqual(candidate.env.waistStats351,control.env.waistStats351);
 }
 const stats=candidate.env.transfer413;
 assert.equal(stats.local,1);
 assert.equal(stats.sent,stats.done+1);
 assert(stats.done>=4&&stats.restored>=3);
 const singular=make(414);
 singular.skeleton.bones[0].matrixWorld.makeScale(0,0,0);
 assert.throws(()=>singular.advance(0,0,false),/Singular waist support/);
 console.log('12 matched poses, pause, handoff, timeout, visibility, skin edit, reset and singular rejection',stats);
}
main().catch(e=>{console.error(e);process.exitCode=1}).finally(()=>Promise.all(threads.map(t=>t.terminate())));
