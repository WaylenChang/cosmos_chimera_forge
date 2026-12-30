"""Keep the 1230 harness ray solve, reducing candidate triangles for free Roen."""
from free_motion1229 import replace_once


def revise(source: str, *, include_yeh=False) -> str:
    def after(key, text):
        nonlocal source
        source = replace_once(source, key, key + text)

    # In the lower return the support rays are horizontal. A hit must lie
    # in the same height slice, even if the triangle crosses many slices.
    after("  const tris=[],bins=new Map();", """
  const slices1230=new Map();
  let fast1230=false;
  // Retain a conservative margin at slice and AABB boundaries. The exact
  // original triangle test still resolves all surviving candidates.
  const margin1230=1e-8,scale1230=250;
  function misses1230(f,ray,d){
   const o=ray.origin,u=ray.direction;
   const x=o.x+u.x*d,y=o.y+u.y*d,z=o.z+u.z*d;
   const trim=.046-margin1230;
   return Math.max(o.x,x)<f.x0+trim || Math.min(o.x,x)>f.x1-trim ||
          Math.max(o.y,y)<f.y0+trim || Math.min(o.y,y)>f.y1-trim ||
          Math.max(o.z,z)<f.z0+trim || Math.min(o.z,z)>f.z1-trim;
  }""")
    after("   const roenFree = role==='roen' && freeMotion1229(view);", """
   fast1230=roenFree;
   if(fast1230)for(const row of slices1230.values())row.length=0;""")
    after("     f.z0=Math.min(a.z,b.z,c.z)-.046;f.z1=Math.max(a.z,b.z,c.z)+.046;", """
     if(fast1230&&!f.sleeve){
      const lo=Math.floor((f.y0+.046-margin1230)*scale1230);
      const hi=Math.floor((f.y1-.046+margin1230)*scale1230);
      for(let i=lo;i<=hi;i++){
       let row=slices1230.get(i);
       if(!row)slices1230.set(i,row=[]);
       row.push(f);
      }
     }""")
    source = replace_once(source,
        "        for(const f of bins.get(Math.floor(q.x*20)+100*Math.floor(q.y*20))||[]){",
        """        const candidates=fast1230&&n.y===0
         ? slices1230.get(Math.floor(q.y*scale1230))
         : bins.get(Math.floor(q.x*20)+100*Math.floor(q.y*20));
        for(const f of candidates||[]){""")
    for distance in ('best', 'd'):
        marker = f'if(ray.intersectTriangle(f.a,f.b,f.c,false,hit)){distance}=Math.min({distance},ray.origin.distanceTo(hit));'
        source = replace_once(source, marker, f'if(fast1230&&misses1230(f,ray,{distance}))continue;'+chr(10)+('         ' if distance=='best' else '    ')+marker)
    if include_yeh:
        # Yeh uses the shared segment test, without the Roen underside rays.
        source = replace_once(source, "fast1230=roenFree;",
            "fast1230=roenFree || (role==='yeh_chengxi' && freeMotion1229(view));")
        source = replace_once(source, "if(fast1230&&!f.sleeve){",
            "if(roenFree&&!f.sleeve){")
    return source
