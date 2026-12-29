"""Transfer complete ordered sets of active panels into the synchronous solver."""
import perf329
import perf331
from perf329 import release

room=release.BASE/'perf332'
port=19142


def compile_cloth():
    return perf329.compile_strip(room,'rings332.c',
        ',--export=layout,--export=foldCapacity,--export=fold'
        ',--export=panelLimit,--export=faceLimit,--export=panelBuffer,--export=panel'
        ',--export=pointLimit,--export=pieceLimit,--export=vertexBuffer,--export=pieceBuffer,--export=rings')


def transform(source,binary):
    src=perf331.transform(source,binary)
    marker='  relax305(panels,12);'
    release.require(src.count(marker)==1,'Unexpected ring entry')
    src=src.replace(marker,'  if(rings332(panels))return;\n'+marker)
    wrapper=""" const stats332=window.ringStats332??={jobs:0,fallback:0};
 const pieceLimit332=cloth331.pieceLimit(),pointLimit332=cloth331.pointLimit();
 const layout332=new Int32Array(cloth331.memory.buffer,cloth331.pieceBuffer(),pieceLimit332*10);
 const fabric332=new Float64Array(cloth331.memory.buffer,cloth331.pieceBuffer(),pieceLimit332*5);
 const points332=new Float64Array(cloth331.memory.buffer,cloth331.vertexBuffer(),pointLimit332*11);
 function rings332(panels){
  const count=panels.length;
  let start=0;
  if(!count||count>pieceLimit332){stats332.fallback++;return false}
  for(let k=0;k<count;k++){
   const s=panels[k],w=s.width;
   const prev=s.prev?panels.indexOf(s.prev):-1,next=s.next?panels.indexOf(s.next):-1;
   if(!s.n||!w||s.n%w||start+s.n>pointLimit332||(s.prev&&prev<0)||(s.next&&next<0)||
      (prev<0)!==(next<0)){stats332.fallback++;return false}
   const b=k*10;
   layout332[b]=start;layout332[b+1]=s.n;layout332[b+2]=w;
   layout332[b+3]=prev;layout332[b+4]=next;
   fabric332[k*5+3]=s.fabric.give;fabric332[k*5+4]=s.fabric.fold;
   for(let i=0;i<s.n;i++){
    const j=(start+i)*11;
    s.world[i].toArray(points332,j);s.pattern[i].toArray(points332,j+3);
    s.offset[i].toArray(points332,j+6);
    points332[j+9]=s.length[i];points332[j+10]=s.restWidth[i];
   }
   start+=s.n;
  }
  cloth331.rings(count,start);
  let j=0;
  for(const s of panels)for(let i=0;i<s.n;i++,j+=11)s.world[i].fromArray(points332,j);
  stats332.jobs++;
  return true;
 }
"""
    return src.replace(' function cloth290(pieces,passes){',wrapper+' function cloth290(pieces,passes){')


if __name__=='__main__':
    perf329.build(room,port,transform,compile_cloth)
