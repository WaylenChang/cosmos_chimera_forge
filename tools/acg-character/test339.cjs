/* Compare complete independently claimed panels with the exact 326 loop. */
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const THREE=require('../../vendor/three.min.js'),V=THREE.Vector3;
const {Worker}=require('node:worker_threads');
const source=room=>fs.readFileSync(path.resolve(__dirname,'../../Art/_incoming/astraArt18/fitting',room,'studio.js'),'utf8');
const section=(src,a,b)=>{
 const i=src.indexOf(a),j=src.indexOf(b,i);
 assert(i>=0&&j>i,a);return src.slice(i,j);
};
const release=source('release-326'),trial=source('perf339');
const init='const V=THREE.Vector3,vectors=n=>Array.from({length:n},()=>new V());';
const control=Function('THREE',init+section(release,'function limit313(','function piping313(')+
 section(release,' function face309(',' function relax305(')+section(release,' function lining289(',' ring290(surfaces);')+
 'return function(surface){balance313(surface);'+
 section(release,'   const {n,width,world,gap,lining,guide,innerCut}=surface;','    if(trace)trace[surface.t.m.name]')+'}')(THREE);
const env={crossOriginIsolated:false};
const api=Function('THREE','window',init+section(trial,'const module330=','function waistPanels(')+
 section(trial,' function init331(',' function inner292(')+
 'return {batch339,stats339,finishPool339,module330,finishLane339,panelWorker339}')(THREE,env);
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
 return s;
}
function group(){
 return Array.from({length:28},(_,i)=>build(i+1,[4,15,27,5][i%4],i+3));
}
function check(a,b){
 for(const s of a)control(s);
 assert(api.batch339(b));
 for(let i=0;i<a.length;i++){
  for(const key of ['world','lining','frame305','guide']){
   for(let j=0;j<a[i].n;j++){
    const x=a[i][key][j],y=b[i][key][j];
    if(!x.equals(y))throw Error([i,key,j,x.toArray(),y.toArray()].join(' '));
   }
  }
  const axes=s=>s.fans.map(star=>star.map(f=>f.axis));
  assert.deepStrictEqual(axes(a[i]),axes(b[i]));
 }
}
const a=group(),b=group();
check(a,b);
const workerSource='const self=globalThis;'+api.finishLane339.toString()+';('+api.panelWorker339.toString()+
 ')();require("node:worker_threads").parentPort.on("message",data=>self.onmessage({data}));';
try{
 for(let i=0;i<3;i++){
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
 console.log(api.stats339);
 assert(api.stats339.remote>0&&api.stats339.main>0&&!api.stats339.stalled&&!api.stats339.fallback);
 assert.equal(api.stats339.remote+api.stats339.main,196);
}finally{for(const lane of api.finishPool339)lane.worker.terminate()}
