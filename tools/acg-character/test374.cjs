/* Compare complete independently claimed panels with the exact 326 loop. */
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const THREE=require('../../vendor/three.min.js'),V=THREE.Vector3;
const {Worker}=require('node:worker_threads');
const source=room=>fs.readFileSync(path.resolve(__dirname,'../../Art/_incoming/astraArt18/fitting',room,'studio.js'),'utf8');
const section=(src,a,b)=>{
 const i=src.indexOf(a),j=src.indexOf(b,i);
 assert(i>=0&&j>i,a);return src.slice(i,j);
};
const release=source('release-326'),folded=process.argv.includes('--folded');
const five=process.argv.includes('--406');
const candidate=source(five?'perf406':process.argv.includes('--377')?'perf377':process.argv.includes('--383')?'perf383':process.argv.includes('--393')?'perf393':'perf374');
const trial=folded?candidate.replace('api.finish339(n,w,faces,flag[3]&1);','lining.set(guide.subarray(0,3*n));'):candidate;
const init='const V=THREE.Vector3,vectors=n=>Array.from({length:n},()=>new V());';
const control=Function('THREE',init+section(release,'function limit313(','function piping313(')+
 section(release,' function face309(',' function relax305(')+section(release,' function lining289(',' ring290(surfaces);')+
 'return function(surface){balance313(surface);'+
 section(release,'   const {n,width,world,gap,lining,guide,innerCut}=surface;','    if(trace)trace[surface.t.m.name]')+'}')(THREE);
const env={crossOriginIsolated:false};
const count=s=>Number(++s.queries===s.block);
const thigh={intersects:s=>!!count(s)};
const recovery=Function('V','THREE',section(release,'function recover317(',' function count317(')+'return recover317')(V,THREE);
const unfold=Function('V','thigh',section(release,' function unfold320(',' function tangent318(')+'return unfold320')(V,thigh);

const api=Function('THREE','window','thigh',init+section(trial,'const module330=','function waistPanels(')+
 section(trial,' function init331(',' function inner292(')+
 section(trial,' const stats347=',' function tangent318(')+'return {init331,commit374,solveRing356,batch339,stats339,finishPool339,module330,finishLane339,panelWorker339}')(THREE,env,thigh);
env.crossOriginIsolated=true;
const file=fs.readFileSync(path.join(__dirname,'test328.cjs'),'utf8');
const fixture=Function('V',file.slice(file.indexOf('function fixture('),file.indexOf('let moves'))+'return fixture')(V);
function build(seed,width,height){
 const s=fixture(seed,width,height);s.n=s.world.length;
 s.fabric={give:seed%3===0?.08:0};
 s.length=s.pattern.map((p,i)=>i<width?0:p.distanceTo(s.pattern[i-width]));
 if(seed%4===0)s.world[3].copy(s.world[2]);
 if(seed%5===0)s.gap[2]=0;
 if(seed%7===0)s.t.geo.index.array.reverse();
 s.t.geo.index.array.push(0,1,s.n);
 s.next=seed%6!==0;return s;
}
function group(){
 return Array.from({length:28},(_,i)=>build(i+1,[4,15,27,5][i%4],i+3));
}
function check(a,b){
 if(folded){for(const s of a)api.init331(s);for(const s of b)s.guide=s.lining.map(p=>p.clone())}else for(const s of a)control(s);
 assert(api.batch339(b));
 for(let i=0;i<a.length;i++){
  for(const key of folded?['world','lining']:['world','lining','frame305','guide']){
   for(let j=0;j<a[i].n;j++){
    const x=a[i][key][j],y=b[i][key][j];
    if(!x.equals(y))throw Error([i,key,j,x.toArray(),y.toArray()].join(' '));
   }
  }
  const axes=s=>s.fans.map(star=>star.map(f=>f.axis));
  if(!folded)assert.deepStrictEqual(axes(a[i]),axes(b[i]));
  const x=a[i],y=b[i];
  x.queries=y.queries=0;
  x.block=y.block=1+i%3;
  // Both initial probes are certified clear by the first contact loop.
  let first=true;
  recovery(x,s=>{if(first){first=false;return 0}return count(s)},()=>null);
  first=true;
  thigh.intersects=s=>{if(first){first=false;return false}return !!count(s)};
  unfold(x);
  thigh.intersects=s=>!!count(s);
  api.commit374(y);
  for(const key of ['world','lining','queries'])assert.deepStrictEqual(x[key],y[key],key+' '+i);

 }
}
const a=group(),b=group();
check(a,b);
const workerSource='const self=globalThis;'+api.solveRing356.toString()+';'+api.finishLane339.toString()+';('+api.panelWorker339.toString()+
 ')();require("node:worker_threads").parentPort.on("message",data=>self.onmessage({data}));';
try{
 for(let i=0;i<(five?5:3);i++){
  const worker=new Worker(workerSource,{eval:true}),ready=new Int32Array(new SharedArrayBuffer(4));
  api.finishPool339.push({worker,ready,owner:i+1});
  worker.postMessage({module:api.module330,ready});
  const begin=performance.now();
  while(!Atomics.load(ready,0)&&performance.now()-begin<5000)Atomics.wait(ready,0,0,10);
  assert.equal(ready[0],1);
 }
 for(let round=0;round<6;round++){
  for(const group of [a,b])for(const s of group){
   s.world[1].z+=.003;s.guide[5].x-=.001;
  }
  check(a,b);
 }
 console.log(api.stats339,env.recovery372,env.unfoldStats347);
 if(five)assert(api.stats339.fourth406>0&&api.stats339.fifth406>0);
 assert.equal(env.recovery372.parallel,196);
 if(folded)assert(env.recovery372.reverted>0&&env.unfoldStats347.reverted>0);
 assert(api.stats339.remote>0&&api.stats339.main>0&&!api.stats339.stalled&&!api.stats339.fallback);
 assert.equal(api.stats339.remote+api.stats339.main,196);
}finally{for(const lane of api.finishPool339)lane.worker.terminate()}
