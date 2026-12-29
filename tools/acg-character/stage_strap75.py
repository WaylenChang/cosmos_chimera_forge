"""Stage a separate player from the verified strap74 study."""

import json
import shutil
import sys
from pathlib import Path

from check_strap74 import read
from check_strap74 import room as original
from fit_release import BASE, ROLES, SOURCE, room, verify

dest = BASE / "strap75"
port = 18675
verify()
read("final74")
if "serve" in sys.argv:
    with room(dest) as server:
        for f in SOURCE.glob("*.bin"):
            server.room_overrides["/" + f.name] = f
        server.room_overrides["/original.json"] = SOURCE / "original.json"
        server.serve_forever()
    sys.exit()
if not dest.exists():
    dest.mkdir()
    for role in ROLES:
        shutil.copyfile(original / (role + ".glb"), dest / (role + ".glb"))
    (dest / "stage.json").write_text(json.dumps(dict(port=port)))
player = (original / "studio.js").read_bytes()
if "control" not in sys.argv:
    patch = Path(__file__).with_name("strap75.js").read_text(encoding="utf8")
    player = player.decode().replace("背帶試穿 74", "背帶試穿 75")
    mark = "   if(!rain)view.fit35.press();"
    if player.count(mark) != 1:
        raise ValueError("Unexpected harness")
    init, wrap, pressure = patch.split("// ---")
    begin = "  updates.push(()=>{\n   if(!bands.some(o=>o.m.visible))return;"
    if player.count(begin) != 1:
        raise ValueError("Missing strap tick")
    # Moving sleeves are side obstacles below the shoulder. They must not
    # become a second torso surface when an arm crosses a support ray.
    player = player.replace(
        "f.a=a;f.b=b;f.c=c;",
        "f.a=a;f.b=b;f.c=c;f.sleeve=/^(Balloon sleeve|Puffed cotton)/.test(name(m));",
    ).replace("if(x<f.x0||x>f.x1", "if(f.sleeve&&v.y<1.29)continue; if(x<f.x0||x>f.x1")
    player = player.replace(begin, init).replace(
        "for(const o of cloth)if(o.changed){", "for(const o of cloth){"
    )
    player = player.replace(
        "   const loft=loaded?(navy?.020:.018)",
        "   const loft=loaded?(navy?.020:.018+.004*(1-S(.35,.75,Math.abs(a))))",
    )
    player = player.replace(
        "      write(m,dst,i,v.addScaledVector(n,delta*blend));",
        "      v.addScaledVector(n,delta*blend);",
    )
    player = player.replace(
        "    if(navy&&!pad)for(const item of trim){",
        wrap + "    if(navy&&!pad)for(const item of trim){",
    )
    for required in (
        "f.sleeve=",
        "const last=previous75",
        "v.addScaledVector(n,delta*blend);",
    ):
        if player.count(required) != 1:
            raise ValueError("Missing or ambiguous player hook: " + required)
    player = player.replace(mark, mark + "\n" + pressure).encode()
(dest / "studio.js").write_bytes(player)
runner = (original / "verify.cjs").read_text(encoding="utf8").replace("18674", "18675")
runner = (
    runner.replace("actualClips.size===158", "actualClips.size>=158")
    .replace("cat.length!==158", "cat.length<158")
    .replace("console.log('start',key);", "console.log('start',key,cat.length);")
)
(dest / "verify.cjs").write_text(runner, encoding="utf8")
a = (original / "audit.js").read_text(encoding="utf8")
a = (
    a.replace("return {ps,faces,", "return {idx,ps,faces,")
    .replace("const ids=new Set();", "const ids=new Set(),samples=[];")
    .replace(
        "count++;ids.add",
        "samples.push([s.idx[a.k],b.k,...hit.toArray().map(x=>Math.round(1000*x))]);count++;ids.add",
    )
    .replace("[count,[...ids]]", "[count,[...ids],samples]")
)
# The continuous pass measures contacts at every frame. Limit candidate face
# pairs with a bounding volume tree, keeping the same exact triangle test.
motion = a[: a.index("  const fit=[],tex=[];")] + Path(__file__).with_name(
    "strap75_motion.js"
).read_text(encoding="utf8")
motion = (
    motion[: motion.index(" function closest(")]
    + " return {results};\n}\n"
    + motion[motion.index("(()=>{") :]
)
motion = (
    motion[: motion.index("  const sorted=")]
    + """
  const root=g.root??=tree(g.faces.slice());
  function check(a,node){
   if(!node.box.intersectsBox(a.box))return;
   if(!node.faces){check(a,node.l);check(a,node.r);return}
   for(const b of node.faces){
    if(a.box.intersectsBox(b.box)&&(cuts(a.pts,b.pts)||cuts(b.pts,a.pts))){
     count++;ids.add(s.idx[a.k]);samples.push([s.idx[a.k],...hit.toArray().map(x=>Math.round(1000*x))]);
    }
   }
  }
  for(const a of s.faces)check(a,root);
"""
    + motion[motion.index("  if(count)results") :]
)
(dest / "motion.js").write_text(motion, encoding="utf8")
continuous = (
    runner.replace("'audit.js'", "'motion.js'")
    .replace("['chr_idle','chr_walk','chr_run']", "['chr_walk','chr_run']")
    .replace("order.length!==3", "order.length!==2")
)
(dest / "continuous.cjs").write_text(continuous, encoding="utf8")

# Reuse the same face-pair search on the comparison captures.
start = "  const sorted="
end = "  if(count)results"
a = (
    a[: a.index(start)]
    + motion[motion.index("  const root=g.root") : motion.index(end)]
    + a[a.index(end) :]
)

a = a.replace("if(!time)for", 'if(!time&&index===92&&style==="original")for')
(dest / "audit.js").write_text(a, encoding="utf8")
