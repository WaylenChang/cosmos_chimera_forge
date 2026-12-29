const fs=require('node:fs'),assert=require('node:assert/strict'),THREE=require('../../vendor/three.min.js');
const five=process.argv.includes('--406');
const prefix=five||process.argv.includes('--387');
const V=THREE.Vector3,root=__dirname+'/../../Art/_incoming/astraArt18/fitting/';
function solver(room){
 const src=fs.readFileSync(root+room+'/studio.js','utf8');
 const section=(a,b)=>{
  const i=src.indexOf(a),j=src.indexOf(b,i);assert(i>=0&&j>i,a);
  return src.slice(i,j);
 };
 const trial=room!=='release-326',env={};
 const js=(trial?section('const module330=','function waistPanels('):'')+
  section(' function project296(',' function face309(')+section(' function relax305(',' function state318(')+
  section(' const tangentDir319=', ' function spread321(')+
  section(trial?' const stats332=':' function cloth290(',' function lining289(');
 const api=Function('V','THREE','window',js+(['perf356','perf360','perf373','perf386','perf387','perf406'].includes(room)?
  'return {run:cloth290,finishPool339,module330,finishLane339,panelWorker339,solveRing356}':'return {run:cloth290}'))(V,THREE,env);
 return {...api,env};
}
const file=fs.readFileSync(__dirname+'/test332.cjs','utf8');
const fixture=five?file.replace('[15,7,1,0,.05]','[15,7,1,0,.05],[9,13,1,0,.04]'):file;
const scene=Function('V',fixture.slice(file.indexOf('function scene('),fixture.indexOf('for(let seed='))+'return scene')(V);
const parallel=process.argv.includes('--parallel');
const solvers=['release-326','perf354',five?'perf406':prefix?'perf387':process.argv.includes('--386')?'perf386':process.argv.includes('--373')?'perf373':process.argv.includes('--split')?'perf360':parallel?'perf356':'perf355'].map(solver),times=[0,0,0];
const api=solvers[2];
let worker,callbacks=0;const workers=[];
try{
if(parallel){
 const src='const self=globalThis;'+api.solveRing356.toString()+';'+api.finishLane339.toString()+';('+api.panelWorker339.toString()+
  ')();require("node:worker_threads").parentPort.on("message",data=>self.onmessage({data}));';
 for(let j=0;j<(five?5:process.argv.includes('--split')?3:1);j++){
 worker=new (require('node:worker_threads').Worker)(src,{eval:true});
 workers.push(worker);
 const ready=new Int32Array(new SharedArrayBuffer(4));
 api.finishPool339.push({worker,ready});
 worker.postMessage({module:api.module330,ready});
 const begin=performance.now();
 while(!Atomics.load(ready,0)&&performance.now()-begin<5000)Atomics.wait(ready,0,0,10);
 assert.equal(ready[0],1);
 }
}
for(let seed=0;seed<12;seed++){
 const groups=solvers.map(()=>scene(seed));
 for(const pieces of groups){
  if((prefix||process.argv.includes('--373')||process.argv.includes('--386'))&&seed===11){
   for(const s of pieces)for(let i=0;i<s.n;i++){
    s.world[i].set(0,0,0);s.start301[i].set(0,0,0);s.length[i]=0;
   }
  }
  if(prefix&&seed===10){
   for(const s of pieces)for(let i=5*s.width;i<s.n;i++)s.length[i]=0;
  }
  if(seed%2)pieces.reverse();
  if(seed%3)for(const s of pieces)if(s.next)s.route319={
   a:new V(0,.012,0),axis:new V(0,-1,0),normal:new V(0,0,1),gain:.6
  };
  if(seed%4===0)for(const s of pieces)s.start301[2*s.width].copy(s.start301[s.width]);
 }
 for(const scale of [1,.35,.1,0]){
  for(const k of seed%2?[0,1,2]:[2,1,0]){
   const pieces=groups[k];
   for(const s of pieces)s.tension301=scale;
   const t=performance.now();
   solvers[k].run(pieces,48,()=>callbacks++);
   if(seed>1)times[k]+=performance.now()-t;
  }
  for(let i=0;i<groups[0].length;i++)for(const k of [1,2]){
   for(const key of ['world','offset'])assert.deepStrictEqual(groups[0][i][key],groups[k][i][key],key+' '+seed+' '+scale+' '+i);
  }
 }
}
const stats=solvers[2].env.coupledStats355;
assert.equal(stats.jobs,48);assert(stats.rows>0);
assert.equal(solvers[2].env.ringStats332.fallback,0);
console.log(times,stats);

if(parallel){
 console.log(api.env.ringStats356);
 assert.equal(callbacks,48);
 if(process.argv.includes('--373')||prefix){
  const {proved,ordered}=api.env.ringStats356;
  if(prefix)assert(api.env.ringStats356.resumed387>0);
  assert.equal(proved+ordered,48);assert(proved&&ordered);
 }
 assert.equal(api.env.ringStats356.remote,48);
}
 if(process.argv.includes('--split'))assert.equal(api.env.ringStats356.components,five?240:144);
}finally{for(const lane of workers)lane.terminate()}
