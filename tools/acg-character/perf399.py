"""Reuse both current walls at the first contact check after a panel join."""
import perf329
import perf389
import perf392
from perf329 import release

room=release.BASE/'perf399'
port=19209


def transform(source,binary,room=room):
    src=perf392.transform(source,binary,room)
    def change(a,b):
        nonlocal src
        release.require(src.count(a)==1,a)
        src=src.replace(a,b)
    change('window.thighStats368??={','window.thighStats368??={direct399:0,built399:0,indices399:0,')
    change(' function collisions368(s){',' const topology399=new WeakMap();\n function collisions368(s,slot){')
    start=src.index('  for(let i=0;i<s.n;i++){',src.index(' function collisions368(s,slot)'))
    end=src.index('  stats368.checks++',start)
    src=src[:start]+"""  if(slot&&slot===s.slot339&&Atomics.load(slot.flag,0)===0){
   surface.set(slot.values.subarray(0,6*s.n));
   stats368.direct399++;
  }else for(let i=0;i<s.n;i++){
   s.world[i].toArray(surface,3*i);s.lining[i].toArray(surface,3*(s.n+i));
  }
  const index=s.t.geo.index,prev=topology399.get(s);
  if(!prev||prev.index!==index||prev.ix!==ix||prev.version!==index.version||prev.n!==s.n||prev.data.length!==faces.length){
   const data=new Int32Array(faces.length);
   for(let i=0,j=0;i<ix.length;i+=3,j+=4){
    if(ix[i]>=2*s.n||ix[i+1]>=2*s.n||ix[i+2]>=2*s.n)throw Error('Skirt index outside both walls');
    data[j]=ix[i];data[j+1]=ix[i+1];data[j+2]=ix[i+2];
   }
   topology399.set(s,{index,ix,version:index.version,n:s.n,data});
   stats368.built399++;
  }
  faces.set(topology399.get(s).data);
  stats368.indices399++;
"""+src[end:]
    change('  intersects(s){\n   const total368=collisions368(s);','  intersects(s,slot){\n   const total368=collisions368(s,slot);')
    change('if(strength&&thigh.intersects(surface))contacts.add(surface.part);','if(strength&&thigh.intersects(surface,fitted339&&!trace?surface.slot339:null))contacts.add(surface.part);')
    return src


if __name__=='__main__':
    perf329.build(room,port,transform,lambda:perf389.compile_cloth(room,perf392.panel))
