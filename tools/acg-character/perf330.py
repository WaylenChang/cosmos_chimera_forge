"""Add a binary64 sleeve fan solver to the 329 strip player."""
import perf329
from perf329 import release

room = release.BASE/'perf330'
port = 19140


def compile_cloth():
    return perf329.compile_strip(room,'fold330.c',',--export=layout,--export=foldCapacity,--export=fold')


def transform(source,binary):
    src=perf329.transform(source,binary)
    # Share the module across sleeves, with independent scratch buffers per instance.
    i=src.index(' const strip329=new WebAssembly.Instance(')
    j=src.index(' const row329=',i)
    module=src[i:j].split('new WebAssembly.Instance(')[1].split(').exports;')[0]
    src=src[:i]+' const strip329=new WebAssembly.Instance(module330).exports;\n'+src[j:]
    src=src.replace('function waistPanels(){','const module330='+module+';\nfunction waistPanels(){')
    marker=' function fold212('
    release.require(src.count(marker)==1,'fold entry')
    wrapper=""" const sleeve330=new WebAssembly.Instance(module330).exports;
 const capacity330=sleeve330.foldCapacity();
 const views330=[0,1,2,3,4].map(k=>new Float64Array(sleeve330.memory.buffer,
  sleeve330.layout(k),k===4?20:k===3?capacity330:3*capacity330));
 views330[4].set([-.24,.24,-.08,.08,-.025,.025,-.008,.008,-.48,.48].flatMap(a=>[Math.sin(a/2),Math.cos(a/2)]));
 const stats330=window.foldStats330??={jobs:0,fallback:0};
 function fold212(p,cut,u,g,sign,passes,paired=false,tension=false){
  const n=p.length;
  if(n>capacity330||n<57||n%57||g.length!==n||cut.length!==n||u.length!==n){
   stats330.fallback++;
   return originalFold330(p,cut,u,g,sign,passes,paired,tension);
  }
  const [pos,rest,guide,gap]=views330;
  for(let i=0;i<n;i++){
   p[i].toArray(pos,i*3);cut[i].toArray(rest,i*3);u[i].toArray(guide,i*3);
   gap[i]=g[i];
  }
  sleeve330.fold(n,sign,passes,+paired,+tension);
  for(let i=57;i<n-57;i++)p[i].fromArray(pos,3*i);
  stats330.jobs++;
 }
"""
    return src.replace(marker,wrapper+' function originalFold330(')


if __name__=='__main__':
    perf329.build(room,port,transform,compile_cloth)
