const fs=require('node:fs'),assert=require('node:assert/strict'),THREE=require('../../vendor/three.min.js');
const {Worker}=require('node:worker_threads');
const root=__dirname+'/../../Art/_incoming/astraArt18/fitting/';
let lane,signal,source;
class BrowserWorker{
 constructor(){
  lane=new Worker(`
   const {parentPort}=require('node:worker_threads');
   global.self=global;
   ${source}
   parentPort.on('message',data=>self.onmessage({data}));
  `,{eval:true});
 }
 postMessage(data){
  if(data.flag)signal=data.flag;
  if(data.ticket===2)return setTimeout(()=>lane.postMessage(data),60);
  lane.postMessage(data);
 }
}
function player(id){
 const text=fs.readFileSync(root+id+'/studio.js','utf8');
 const start=text.indexOf('window.chest102='),end=text.indexOf('\n})();',start);
 assert(start>0&&end>start);
 const window={};
 Function('window','THREE','crossOriginIsolated','Worker','URL','Blob',text.slice(start,end+6))(
  window,THREE,true,BrowserWorker,{createObjectURL:()=>'',revokeObjectURL(){}},class{constructor(parts){source=parts.join('')}});
 return window.chest102;
}
const ref=player('release-326'),test=player(process.argv.includes('--385')?'perf385':'perf358');
const V=THREE.Vector3,M=THREE.Matrix4,mesh=new THREE.SkinnedMesh();
mesh.skeleton=new THREE.Skeleton([new THREE.Bone()]);
const p=new THREE.Float32BufferAttribute([.05,1.30,.08,.12,1.30,.08,.05,1.40,.08],3);
mesh.geometry.setAttribute('position',p);
mesh.geometry.setAttribute('skinWeight',new THREE.Float32BufferAttribute([1,0,0,0,1,0,0,0,1,0,0,0],4));
mesh.geometry.setAttribute('skinIndex',new THREE.Uint16BufferAttribute(new Uint16Array(12),4));
new THREE.Group().add(mesh);
const cloth=[{m:mesh,used:new Set([0,1,2]),faces:[[0,1,2]]}];
function run(api){
 const map=new Float32Array(360*680);
 assert(api.start(cloth,new Map(),new M(),()=>'Balloon sleeve'));assert(!api.start(cloth,new Map(),new M(),()=>'Balloon sleeve'));
 api.ready();
 const rays=[false,true].map(skip=>api.query(new V(.06,1.31,.09),new V(.06,1.31,0),new V(0,0,1),skip,1));
 api.finish(map);
 assert.equal(api.stats.faces,1);assert(map.some(v=>v>0));
 return {map,rays};
}
(async()=>{
 const start=performance.now();
 while(!Atomics.load(signal,4)){
  if(performance.now()-start>5000)throw Error('Worker startup');
  await new Promise(r=>setTimeout(r,10));
 }
 let prev,priorHit;
 for(let i=0;i<32;i++){
  p.setZ(0,.08+i*.001);
  const a=run(ref),b=run(test);
  assert.deepStrictEqual(a,b);
  assert(a.rays[0]>.07&&a.rays[0]<.12&&a.rays[1]===1);
  if(prev)assert.notEqual(a.rays[0],priorHit);
  priorHit=a.rays[0];
  if(i===1)await new Promise(r=>setTimeout(r,75));
  if(prev)assert.notDeepStrictEqual(b.map,prev);
  prev=b.map;
 }
 assert.equal(test.stats.chestRemote,31);
 assert.equal(test.stats.chestLocal,1);
 console.log(test.stats);
})().finally(()=>lane.terminate());
