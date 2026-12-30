"""Cache only conservative spatial candidates. Never reuse hits or poses."""
from free_motion1229 import replace_once


def revise(source):
    source = replace_once(source, '  let fast1230=false;', """  let fast1230=false;
  const railCells1230=new Map();
  function nearby1230(q){
   const y=Math.floor(q.y*scale1230),x=Math.floor(q.x*40),z=Math.floor(q.z*40);
   const key=(y*1024+x)*1024+z;
   let group=railCells1230.get(key);
   if(group)return group;
   group=[];
   // Include the entire query cell. Preserve face order and leave the
   // per-point bounds, ray tests and final garment constraints in place.
   const a=x/40,b=z/40;
   for(const f of slices1230.get(y)||[]){
    if(f.x1<a-margin1230||f.x0>a+.025+margin1230||
       f.z1<b-margin1230||f.z0>b+.025+margin1230)continue;
    group.push(f);
   }
   railCells1230.set(key,group);
   return group;
  }""")
    source = replace_once(source, '   fast1230=roenFree;',
                          '   fast1230=roenFree;railCells1230.clear();')
    return replace_once(source, """fast1230&&n.y===0
         ? slices1230.get(Math.floor(q.y*scale1230))""",
        """fast1230&&Math.abs(n.y)<1e-8&&Math.abs(q.x)<8&&Math.abs(q.z)<8
         ? nearby1230(q)""")
