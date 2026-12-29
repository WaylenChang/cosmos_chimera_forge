"""Stage a separate playback study from the verified Silk 92 player."""
from hashlib import sha256
from pathlib import Path
import shutil

from fit_release import BASE, ROLES
from resume_amemori import ROOMS


def build(source):
    def replace(start, end, code):
        nonlocal source
        assert source.count(start) == 1
        i = source.index(start)
        source = source[:i] + code + source[source.index(end, i):]

    replace("  const tris=[],bins=new Map();", "  function distance(v,n)", """
  const tris=[];
  // Keep triangle order for the seat map. Refit contiguous ranges of the
  // garment grid in chest space each frame, including after outfit changes.
  const nodes=[];
  function refit(i,l,r){
   const node=nodes[i]??={box:new T.Box3()};
   const box=node.box.makeEmpty();
   if(r-l>8){
    const mid=(l+r)>>1;
    node.left=refit(i*2,l,mid);
    node.right=refit(i*2+1,mid,r);
    box.union(node.left.box).union(node.right.box);
   }else{
    node.left=null;
    node.l=l;node.r=r;
    for(let j=l;j<r;j++){
     const f=tris[j];
     box.expandByPoint(f.a).expandByPoint(f.b).expandByPoint(f.c);
    }
    // Include grazing rays and triangles on a shared box boundary.
    box.expandByScalar(1e-9);
   }
   return node;
  }
  let ix,iy,iz;
  function query(v,skipSleeves,d){
   const n=ray.direction;
   ix=1/n.x;iy=1/n.y;iz=1/n.z;
   return nearest(nodes[1],v,skipSleeves,d);
  }
  function nearest(node,v,skipSleeves,d){
   // Clip the ray to the current closest hit. For a parallel axis on the
   // slab boundary, NaN keeps the node eligible for exact triangle tests.
   const {min:a,max:b}=node.box,o=ray.origin;
   const x0=(a.x-o.x)*ix,x1=(b.x-o.x)*ix;
   const y0=(a.y-o.y)*iy,y1=(b.y-o.y)*iy;
   const z0=(a.z-o.z)*iz,z1=(b.z-o.z)*iz;
   const near=Math.max(0,Math.min(x0,x1),Math.min(y0,y1),Math.min(z0,z1));
   const far=Math.min(d+1e-9,Math.max(x0,x1),Math.max(y0,y1),Math.max(z0,z1));
   if(near>far)return d;
   if(node.left){
    d=nearest(node.left,v,skipSleeves,d);
    return nearest(node.right,v,skipSleeves,d);
   }
   const {x,y,z}=v;
   for(let j=node.l;j<node.r;j++){
    const f=tris[j];
    if((skipSleeves&&f.sleeve)||x<f.x0||x>f.x1||y<f.y0||y>f.y1||z<f.z0||z>f.z1)continue;
    if(ray.intersectTriangle(f.a,f.b,f.c,false,hit))d=Math.min(d,ray.origin.distanceTo(hit));
   }
   return d;
  }
""")
    replace("   const {x,y,z}=v;\n   for(const f of bins.get", "   return d===.084",
            "   d=query(v,v.y<1.29-.31*reach,d);\n")
    replace("   let index=0;for(const bin of bins.values())", "   for(const {m,p,faces,used,pts}",
            "   let index=0;\n")
    replace("     for(let x=Math.floor(f.x0*20)", "   // Unwrap the chest",
            "    }\n   }\n   tris.length=index;\n   refit(1,0,index);\n")
    replace("        for(const f of bins.get(Math.floor(q.x", "        height=best",
            "        best=query(q,true,best);\n")
    return source


if __name__ == "__main__":
    name, digest = ROOMS[92]
    src = BASE / name
    dst = BASE / "rain82perf93"
    original = (src / "studio.js").read_bytes()
    if sha256(original).hexdigest() != digest:
        raise ValueError("Silk 92 player changed")
    player = build(original.decode())
    dst.mkdir(exist_ok=True)
    for role in ROLES:
        glb = src / (role + ".glb")
        if not (dst / glb.name).exists():
            shutil.copyfile(glb, dst / glb.name)
        if sha256(glb.read_bytes()).digest() != sha256((dst / glb.name).read_bytes()).digest():
            raise ValueError(role)
    (dst / "stage.json").write_text('{"port":18894}')
    (dst / "studio.js").write_bytes(player.encode())
    for file in ("probe.js", "contact.js", "verify.cjs"):
        data = (src / file).read_bytes().replace(b"18893/", b"18894/")
        (dst / file).write_bytes(data)
