"""Start the two dedicated fine solvers before synchronous room evaluation."""
import perf329
import perf333
import perf337
from perf329 import release

room=release.BASE/'perf338'
port=19148


def transform(source,binary):
    src=perf337.transform(source,binary)
    i=src.index("  const source='const window=self;")
    j=src.index('  const config={ids,side,tri:',i)
    start=src[i:j]
    pool="""const pool338=new Map();
function acquire338(side){
 if(pool338.has(side))return pool338.get(side);
 START
 const record={worker,owner:null};
 pool338.set(side,record);
 worker.onerror=e=>{
  console.error('Sleeve worker error',side,e.message,e.lineno);
  worker.terminate();pool338.delete(side);
 };
 worker.postMessage({warm:new URL('/vendor/three.min.js',location.href).href});
 return record;
}
if(window.crossOriginIsolated&&typeof Worker==='function'&&location.search.includes('amemori_sumiha')){
 acquire338('Left');acquire338('Right');
}
""".replace(' START',start)
    src=src[:i]+'  const record=acquire338(side),worker=record.worker;\n'+src[j:]
    src=src.replace('function sleeveMaterial(',pool+'function sleeveMaterial(')
    src=src.replace('  importScripts(config.three);','  if(!self.THREE)importScripts(config.three);')
    src=src.replace('self.onmessage=({data:{ticket,config}})=>{','''self.onmessage=({data:{ticket,config,warm}})=>{
  if(warm){importScripts(warm);return;}''')
    src=src.replace('return {worker,data,ids,config,ticket:0};','return {record,worker,data,ids,config,ticket:0};')
    src=src.replace('lane335?.worker.terminate();lane335=null',
                    'if(lane335&&lane335.record.owner===lane335)lane335.record.owner=null;lane335=null')
    src=src.replace('worker.postMessage({ticket,config:lane.config})',
                    'worker.postMessage({ticket,config:lane.record.owner===lane?null:lane.config})')
    src=src.replace('lane.config=null;','lane.record.owner=lane;')
    src=src.replace('advance.dispose335();throw Error(\'Sleeve solver failed',
                    "worker.terminate();pool338.delete(side);advance.dispose335();throw Error('Sleeve solver failed")
    src=src.replace('advance.dispose335();stats335.stalled++;',
                    'worker.terminate();pool338.delete(side);advance.dispose335();stats335.stalled++;')
    return src


if __name__=='__main__':
    perf329.build(room,port,transform,lambda: perf333.compile_cloth(room))
