"""Overlap chest ray queries and current skirt skinning with the fine sleeve jobs."""
import perf329
import perf342
import perf347
from perf329 import release

room=release.BASE/'perf349'
port=19159


def transform(source,binary,room=room):
    src=perf347.transform(source,binary,room)
    def change(a,b):
        nonlocal src
        release.require(src.count(a)==1,a)
        src=src.replace(a,b)
    start=src.index('   if(join){join();window.phase105("sleeveJoin")}')
    end=src.index('   const packed99=',start)
    old=src[start:end]
    change(old,'''   // The ray queries read the completed chest snapshot and the original
   // band cuts. Leave all contact responses after the skirt and hardware.
   const overlap349=!!(join&&parallel102&&!window.baseline329);
   function finish349(){
'''+old+'''   }
   if(!overlap349)finish349();
''')
    change('   window.phase105("rays");','''   window.phase105("rays");
   if(overlap349)finish349();''')
    # The sleeves modify their own buffers on commit. Capture only disjoint
    # bottom garments, after waist integration has published the current pose.
    change(' function pressure337(finish,prepared=false){',''' function snapshot349(){
  const buffers=new Set(),matrices=new Map();
  for(const q of parts)if(q.binding){
   buffers.add(q.geo.attributes.position.array.buffer);
   buffers.add(q.binding.attributes.position.array.buffer);
  }
  for(const {m,geo} of targets)if(m.visible&&m.geometry===geo){
   const b=geo.attributes.position.array.buffer;
   if(buffers.has(b))return null;
   buffers.add(b);
  }
  for(const t of targets){
   const {m,geo}=t;
   if(!m.visible||m.geometry!==geo)continue;
   const p=geo.attributes.position,sk=m.skeleton;
   let bones=matrices.get(sk);
   if(!bones){
    bones=sk.bones.map((b,i)=>new M().multiplyMatrices(b.matrixWorld,sk.boneInverses[i]));
    matrices.set(sk,bones);
   }
   const read=skin341(m,bones);
   if(t.world349?.length!==p.count*3)t.world349=new Float64Array(p.count*3);
   for(let i=0;i<p.count;i++)read(i,v).applyMatrix4(m.matrixWorld).toArray(t.world349,3*i);
  }
  return matrices;
 }
 function pressure337(finish,prepared=false,snapshot=null){''')
    change('  const matrices=new Map();\n  for(const t of targets){','  const matrices=snapshot||new Map();\n  for(const t of targets){')
    change('   const read341=skin341(m,bones);','   const read341=snapshot?null:skin341(m,bones);')
    change('    read341(i,v).applyMatrix4(m.matrixWorld).sub(center);',
           '''    if(snapshot)v.fromArray(t.world349,3*i).sub(center);
    else read341(i,v).applyMatrix4(m.matrixWorld).sub(center);''')
    change('  return ()=>pressure337(finish,true);','''  const snapshot=snapshot349();
  window.phase105("earlySkin");
  return ()=>pressure337(finish,true,snapshot);''')
    return src


if __name__=='__main__':
    perf329.build(room,port,transform,lambda:perf342.compile_cloth(room,panel=perf347.panel))
