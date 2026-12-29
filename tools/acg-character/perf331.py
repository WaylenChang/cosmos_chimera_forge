"""Run both current-frame lining passes in one synchronous binary64 call."""
import perf329
import perf330
from perf329 import release

room=release.BASE/'perf331'
port=19141


def compile_cloth():
    return perf329.compile_strip(room,'panel331.c',
        ',--export=layout,--export=foldCapacity,--export=fold'
        ',--export=panelLimit,--export=faceLimit,--export=panelBuffer,--export=panel')


def transform(source,binary):
    src=perf330.transform(source,binary)
    # All three calls are synchronous with disjoint arrays and no JS imports.
    src=src.replace('new WebAssembly.Instance(module330).exports','cloth331')
    src=src.replace('function waistPanels(){','const cloth331=new WebAssembly.Instance(module330).exports;\nfunction waistPanels(){')
    a=src.index('   lining289(world,lining,guide,innerCut,width,gap);')
    b=src.index('    face309(surface);',a)
    fallback=src[a:b]
    src=src[:a]+'   if(!solve331(surface)){\n'+fallback+'   }\n'+src[b:]
    a=src.index('  if(!s.fans){',src.index(' function orient291('))
    b=src.index('  const old=new V(),best=new V(),ray=new V();',a)
    topology=src[a:b].replace('s.fans=x.map','s.faces331=[];s.fans=x.map').replace('s.fans[i].push(f);','s.faces331.push(f);s.fans[i].push(f);')
    src=src[:a]+'  init331(s);\n'+src[b:]
    helper=""" function init331(s){
  if(s.fans)return;
  const {world:x,pattern:p,innerCut:q,gap}=s;
  const g=new V(),v=new V(),ab=new V(),ac=new V(),n=new V();
  function face(points,i,j,k){
   return n.crossVectors(ab.subVectors(points[j],points[i]),ac.subVectors(points[k],points[i])).normalize();
  }
"""+topology+""" }
 const stats331=window.panelStats331??={jobs:0,fallback:0};
 const panel331=cloth331.panelLimit(),faces331=cloth331.faceLimit();
 const buffers331=[0,1,2,3,4,5,6,7].map(k=>new (k===6?Int32Array:Float64Array)(
  cloth331.memory.buffer,cloth331.panelBuffer(k),k===6?faces331*4:k===7?faces331*3:k===5?panel331:panel331*3));
 function solve331(surface){
  init331(surface);
  const {world,lining,guide,innerCut,gap,n,width,faces331:faces}=surface;
  if(!faces||faces.length>faces331||n>panel331||n<1||width<1||n%width){
   stats331.fallback++;
   return false;
  }
  const [x,y,q,d,frame,g,tri,axis]=buffers331;
  for(let i=0;i<n;i++){
   const j=3*i;
   world[i].toArray(x,j);lining[i].toArray(y,j);
   innerCut[i].toArray(q,j);guide[i].toArray(d,j);g[i]=gap[i];
  }
  for(let r=0;r<faces.length;r++){
   const f=faces[r],j=r*4;
   tri[j]=f.i;tri[j+1]=f.j;tri[j+2]=f.k;tri[j+3]=f.sign;
  }
  cloth331.panel(n,width,faces.length);
  surface.frame305??=vectors(n);
  for(let i=0;i<n;i++){
   lining[i].fromArray(y,3*i);surface.frame305[i].fromArray(frame,3*i);
  }
  for(let r=0;r<faces.length;r++)faces[r].axis.fromArray(axis,r*3);
  stats331.jobs++;
  return true;
 }
"""
    return src.replace(' function inner292(s,passes){',helper+' function inner292(s,passes){')


if __name__=='__main__':
    perf329.build(room,port,transform,compile_cloth)
