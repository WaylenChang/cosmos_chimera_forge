"""Project independent upper-body collision meshes while the sleeves finish."""
import perf329
import perf339
from perf329 import release

room=release.BASE/'perf340'
port=19150


def transform(source,binary):
    src=perf339.transform(source,binary)
    def change(a,b):
        nonlocal src
        release.require(src.count(a)==1,a)
        src=src.replace(a,b)
    change('  const fitBand86=(dt,skirt)=>{','''  const fitBand86=(dt,skirt,join=null)=>{
   // A remount can change the underlying buffers. Check the actual arrays
   // before taking a chest snapshot while the sleeve jobs are in flight.
   if(join){
    const moving=new Set();
    for(const q of parts)if(q.binding){
     moving.add(q.geo.attributes.position.array.buffer);
     moving.add(q.binding.attributes.position.array.buffer);
    }
    if(cloth.some(({m})=>moving.has(m.geometry.attributes.position.array.buffer))){
     join();join=null;
    }
   }''')
    change('if(!bands.some(o=>o.m.visible)){if(rain)skirt?.();',
           'if(!bands.some(o=>o.m.visible)){if(join)join();if(rain)skirt?.();')
    change('   window.phase105("upload");\n   if(rain)skirt?.();',
           '''   window.phase105("upload");
   if(join){join();window.phase105("sleeveJoin")}
   if(rain)skirt?.();''')
    change('''  // Both current sleeves are needed for the field and the chest snapshot.
  for(const commit of pending)commit();
  if(finalBand86)finalBand86(dt,pressure);else pressure?.()''',
           '''  // The pressure field is the first consumer of both sleeve positions.
  const join=pending.length?()=>{for(const commit of pending)commit()}:null;
  if(finalBand86)finalBand86(dt,pressure,join);else{if(join)join();pressure?.()}''')
    return src


if __name__=='__main__':
    perf329.build(room,port,transform,lambda:perf339.compile_cloth(room))
