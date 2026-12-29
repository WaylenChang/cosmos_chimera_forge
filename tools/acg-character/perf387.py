"""Accept only a proven leading run of independent ring rows."""
import perf329
import perf370
import perf372
import perf373
import perf379
import perf380
from perf329 import release

room=release.BASE/'perf387'
port=19197


def compile_cloth():
    path=room/'solver379.c'
    path.write_text(perf379.generate())
    def panel(folder):
        return perf372.panel(folder,'prefix387.c',',--export=sweep373,--export=resume387')
    return perf370.compile_cloth(room,panel,path)


def transform(source,binary,room=room):
    return add_prefix(perf380.transform(source,binary,room))


def add_prefix(src):
    src=perf373.add_sweeps(src)
    src=src.replace('window.ringStats356={proved:0','window.ringStats356={accepted387:0,resumed387:0,proved:0')
    start=src.index(' // If even one row might have stopped early,')
    end=src.index(' ringStats356.remote++;ringStats356.components',start)
    return src[:start]+""" // Only prior and current rows enter an ordered sweep. If a row could
 // have terminated early, restore that row and all its dependents.
 let first=1;
 if(height<=32)for(;first<height;first++){
  let bits=0;
  for(const job of jobs)bits|=job.proof[first];
  if((bits&127)!==127)break;
 }
 ringStats356.accepted387+=first-1;
 for(const {ids,trial,points} of jobs){
  let cursor=0;
  for(const k of ids){
   const len=11*layout[10*k+1],at=11*layout[10*k];
   const prefix=first===1?0:Math.min(len,first*11*layout[10*k+2]);
   if(prefix)v.set(trial.subarray(cursor,cursor+prefix),at);
   if(prefix<len)v.set(points.subarray(cursor+prefix,cursor+len),at+prefix);
   cursor+=len;
  }
 }
 ringStats356.copy+=performance.now()-copy;
 if(first===height)ringStats356.proved++;
 else{
  ringStats356.ordered++;
  if(first>1)ringStats356.resumed387++;
  api.resume387(count,n,first);
 }
"""+src[end:]


if __name__=='__main__':
    perf329.build(room,port,transform,compile_cloth)
