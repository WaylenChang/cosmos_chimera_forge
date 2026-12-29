"""Validate per-row convergence across the split skirt components."""
import perf329
import perf360
import perf370
from perf329 import release,here

room=release.BASE/'perf373'
port=19183


def panel(folder):
    return perf360.panel(folder,'sweep373.c',',--export=buf365,--export=refit365,--export=check365,--export=sweep373')


def transform(source,binary,room=room):
    src=perf370.transform(source,binary,room)
    return add_sweeps(src)


def add_sweeps(src):
    def change(a,b):
        nonlocal src
        release.require(src.count(a)==1,a)
        src=src.replace(a,b)
    change('window.ringStats356={components:0','window.ringStats356={proved:0,ordered:0,components:0')
    change('  points.set(v);\n  Atomics.store(flag,0,-ticket);',"""  points.set(v);
  if(job.proof){
   const address=api.sweep373(count,n);
   job.proof.set(new Uint8Array(mem,address,32));
   job.trial.set(v);
  }
  Atomics.store(flag,0,-ticket);""")
    change(' const jobs=partition360(layout,count,lanes);',""" const jobs=partition360(layout,count,lanes);
 let height=0;
 for(let i=0;i<count;i++)height=Math.max(height,layout[10*i+1]/layout[10*i+2]);""")
    change('  Atomics.store(flag,0,ticket);\n  lane.worker.postMessage({ring:{flag,points,layout:sub,raw,routes,count:ids.length,n:size,passes,ticket,split:true}});',"""  if(height<=32){
   const need=32+size*88;
   if(!lane.output373||lane.output373.byteLength<need)lane.output373=new SharedArrayBuffer(need);
   job.proof=new Uint8Array(lane.output373,0,32);
   job.trial=new Float64Array(lane.output373,32,size*11);
  }
  Atomics.store(flag,0,ticket);
  lane.worker.postMessage({ring:{flag,points,layout:sub,raw,routes,count:ids.length,n:size,passes,ticket,split:true,proof:job.proof,trial:job.trial}});""")
    change(' for(const {ids,points} of jobs){',""" // If even one row might have stopped early, discard all speculative
 // positions. The ordered solver starts at the untouched relaxed state.
 let proved=height<=32;
 for(let r=1;proved&&r<height;r++){
  let bits=0;
  for(const job of jobs)bits|=job.proof[r];
  proved=(bits&127)===127;
 }
 for(const job of jobs){
  const {ids}=job,points=proved?job.trial:job.points;""")
    change(' api.finish360(count,n);',""" if(proved)ringStats356.proved++;
 else{ringStats356.ordered++;api.finish360(count,n)}""")
    return src


if __name__=='__main__':
    perf329.build(room,port,transform,lambda:perf370.compile_cloth(room,panel))
