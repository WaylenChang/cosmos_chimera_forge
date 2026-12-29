"""Build an isolated 63c harness preview and matched playback probe."""

import json
import shutil
import sys
from pathlib import Path

from fit_release import BASE, DEST, SOURCE, room, verify

d = BASE / "strap74"
port = 18674
verify()
if "serve" in sys.argv:
    with room(d) as server:
        for f in SOURCE.glob("*.bin"):
            server.room_overrides["/" + f.name] = f
        server.room_overrides["/original.json"] = SOURCE / "original.json"
        server.serve_forever()
    sys.exit()
if not d.exists():
    shutil.copytree(DEST, d)
    (d / "stage.json").write_text(json.dumps(dict(port=port)))
s = (DEST / "studio.js").read_bytes().decode("utf8")
if "control" not in sys.argv:
    patch = Path(__file__).with_name("strap74.js").read_text(encoding="utf8")
    s = s.replace("  press();", "  result.press=press;").replace(
        "for(const {m,p,strap} of objects){",
        "for(const {m,strap} of objects){const p=m.geometry.attributes.position;",
    )
    s = s.replace(".017-(navy ? .012:.0135)*shoulder", ".017-.007*shoulder").replace(
        "navy ? .00125:.0011", "navy ? .0008:.0009"
    )
    if (
        s.count(" harness36(view,role,meshes,parts,cleanup,updates);") != 1
        or "result.press=press;" not in s
    ):
        raise ValueError("Harness integration changed")
    s = (
        s.replace(
            " harness36(view,role,meshes,parts,cleanup,updates);",
            " harness36(view,role,meshes,parts,cleanup,updates);\n" + patch,
        )
        .replace("Release 63c", "背帶試穿 74")
        .replace("本機 Release · 63c", "背帶試穿 74")
    )
(d / "studio.js").write_text(s, encoding="utf8", newline="")
runner = (
    (DEST / "verify.cjs")
    .read_text(encoding="utf8")
    .replace("18581", str(port))
    .replace("['chr_walk','chr_run']", "['chr_idle','chr_walk','chr_run']")
    .replace("order.length!==2", "order.length!==3")
    .replace(
        "['original','alternate']",
        "(process.env.QUICK?['original']:['original','alternate'])",
    )
)
(d / "verify.cjs").write_text(runner, encoding="utf8")
old = (BASE / "strap60d/audit.js").read_text(encoding="utf8")
scan = old[
    old.index("function scan35") : old.index("(()=>{", old.index("function scan35"))
]
scan = (
    scan.replace("if(role==='amemori_sumiha'){", "if(false){")
    .replace("!garments.length||", "")
    .replace("Windbreaker|", "Kosode|Lapel|Shoulder$|Shoulder facing|Windbreaker|")
    .replace("Shoulder pad|", "Strap pad|Shoulder pad|")
)
scan = (
    scan.replace("roen?12:20", "roen?12:role==='amemori_sumiha'?14:20")
    .replace(
        "(roen?[5,7,9,11,13]:[2,3,4,5,6])",
        "Array.from({length:s.ps.length/w},(_,i)=>i)",
    )
    .replace(
        "for(const a of s.ps.slice(j*w,(j+1)*w)){",
        "const edges=[];for(const a of s.ps.slice(j*w,(j+1)*w)){nearest=Infinity;",
    )
    .replace(
        "   }\n   fitted.push(Math.round(nearest*10000)/10);",
        "    edges.push(Math.round(nearest*10000)/10);\n   }\n   fitted.push(edges);",
    )
)
scan = scan.replace(
    " const surfaces=wear.concat(garments);",
    """
 function tree(faces){
  const box=new T.Box3();for(const f of faces)box.union(f.box);
  if(faces.length<=12)return {box,faces};
  const axis=box.getSize(new V()),k=axis.x>axis.y&&axis.x>axis.z?'x':axis.y>axis.z?'y':'z';
  faces.sort((a,b)=>a.box.min[k]-b.box.min[k]);const m=faces.length>>1;
  return {box,l:tree(faces.slice(0,m)),r:tree(faces.slice(m))};
 }
 function closest(node,a,d){
  if(!node||node.box.distanceToPoint(a)>=d)return d;
  if(node.faces){
   for(const f of node.faces){
    tr.set(...f.pts);tr.closestPointToPoint(a,hit);d=Math.min(d,hit.distanceTo(a));
   }
   return d;
  }
  const {l,r}=node;
  return l.box.distanceToPoint(a)<r.box.distanceToPoint(a)?closest(r,a,closest(l,a,d)):closest(l,a,closest(r,a,d));
 }
 const support=tree(wear.flatMap(g=>g.faces)),cover=garments.length?tree(garments.flatMap(g=>g.faces)):null;
""",
)
scan = (
    scan[: scan.index("    for(const g of surfaces)")]
    + "    nearest=closest(support,a,Infinity);near=closest(cover,a,near);\n"
    + scan[scan.index("    edges.push") :]
)
a = (SOURCE / "audit.js").read_text(encoding="utf8")
a = (
    a[: a.index("  const fit=[]")]
    + old[
        old.index("  const pack=[...asset") : old.index("  const checks=[],tex")
    ].replace("if(c.name==='chr_walk'&&shots.length<3)", "if(false)")
    + """
  const fit=[],tex=[];
  for(const time of [0,.25,.5,.75]){
    pose(time*D);fit.push(scan35());
    if(!time)for(const k of ['front','side','top','hip'])tex.push(shot(k));
  }
  return {fit,tex,role,style,index,clip:c.name};
 };
})();
"""
)
a = (
    a.replace("const shots=[];", "let previous,remount=0;")
    .replace(
        "if(false)shots.push(shot(role==='amemori_sumiha'?'wrist':'shoulder'));",
        """
   if(mode==='on'){
    const points=[];
    v.clone.traverseVisible(m=>{
     if(m.isSkinnedMesh&&/^(Shoulder harness|Shoulder strap)/.test(m.userData.name||m.name))
      points.push(...m.geometry.attributes.position.array);
    });
    if(previous)remount=Math.max(...points.map((x,i)=>Math.abs(x-previous[i])));
    previous=points;
   }""",
    )
    .replace("return {fit,tex,role", "return {remount,fit,tex,role")
)
(d / "audit.js").write_text(scan + a, encoding="utf8")
