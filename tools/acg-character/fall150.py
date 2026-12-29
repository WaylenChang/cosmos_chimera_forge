"""Build the isolated Amemori 150 player from verified study 149."""

import argparse
import hashlib
import shutil
import subprocess
from pathlib import Path
from resume_amemori import ROOT, GLB
import wasm97

src = ROOT / "rain82hem149"
dst = ROOT / "rain82fall150"
here = Path(__file__).parent
parser = argparse.ArgumentParser()
parser.add_argument("--serve", action="store_true")
args = parser.parse_args()
for name, h in {
    "studio.js": "ceaac691715f4e85e4bb01ec87d9775971a487ca32aed834fc6a4387b31ae955",
    "amemori_sumiha.glb": GLB,
}.items():
    if hashlib.sha256((src / name).read_bytes()).hexdigest() != h:
        raise ValueError(name)
player = (src / "studio.js").read_bytes().decode()


def patch(a, b, count=1):
    global player
    if player.count(a) != count:
        raise ValueError(a)
    player = player.replace(a, b)


helpers = (here / "fall150.js").read_text()
patch("function cloth86(view){", helpers + "\nfunction cloth86(view){")
patch(
    "const api={sides,enabled:true,",
    "const api={sides,enabled:true,follow:follow150(),elapsed:-1,",
)
patch(
    "const active=asset.outfit.get('pack')!=='off',cut=asset.outfit.get('middle');",
    """api.elapsed=dt;
   const active=asset.outfit.get('pack')!=='off',cut=asset.outfit.get('middle');""",
)
patch(
    "  if(window.chest102?.field(field,body",
    """  if(!arm)view.cloth86.follow.step(view,inv);
  if(window.chest102?.field(field,body""",
)
patch(
    "  const pleat=!arm&&p.count===570;",
    """  const pleat=!arm&&p.count===570;
  const follow=!arm&&gap<.03?view.cloth86.follow.begin(mesh,p.count):null;""",
)
patch(
    "    // Reapply the leg limit after hand pressure, including the rear wrap.",
    """    if(follow)view.cloth86.follow.solve(follow,i,q,y,Math.max(0,q.y-before.y));
    const v=(q.y-limit)*100;
    // Reapply the leg limit after inertia and hand pressure, including the rear wrap.""",
)
patch("link(r-2,c,r,c,.045);", "link(r-2,c,r,c,.058);", 2)
patch("link(r,c-2,r,c,.035);", "link(r,c-2,r,c,.045);", 2)
patch(
    "    normals94(q.geo);normals94(q.binding);q.idleLip(axis);",
    """    sleeveLoft150(q.geo.attributes.position);
    normals94(q.geo);normals94(q.binding);q.idleLip(axis);""",
)
dst.mkdir(exist_ok=True)
for f in src.glob("*.glb"):
    if not (dst / f.name).exists():
        shutil.copyfile(f, dst / f.name)
    if (dst / f.name).read_bytes() != f.read_bytes():
        raise ValueError(f.name)
(dst / "stage.json").write_text('{"port":18951}')
(dst / "studio.js").write_bytes(player.encode())
probe = (
    (src / "motion.js")
    .read_text()
    .replace(
        "results.push({name,j,hits,attachments,waist,pinned,panels});",
        """
   const sleeve=v.fabric26.parts.filter(q=>q.binding).map(q=>{
    const m=q.mesh,p=m.geometry.attributes.position;
    function point(i){return m.boneTransform(i,new V().fromBufferAttribute(p,i)).applyMatrix4(m.matrixWorld)}
    const samples=[];
    for(let r=0;r<=40;r+=5)for(const c of [0,16,32,48,52,56]){
     const i=r*57+c,a=point(i);
     samples.push([...a.toArray(),a.distanceTo(point(i+2337))]);
    }
    return samples;
   });
   results.push({name,j,hits,attachments,waist,pinned,panels,sleeve});""",
    )
)
(dst / "motion.js").write_text(probe)
runner = (
    (src / "verify.cjs")
    .read_text()
    .replace("18950/", "18951/")
    .replace("18949/", "18950/")
    .replace("rain82hem148", "rain82hem149")
    .replace("BASE148", "BASE149")
    .replace("'contact.js'", "process.env.SLEEVE?'sleeve.js':'look.js'")
)
arm = (ROOT / "rain82silk147/motion.js").read_text()
arm = arm.replace("j=-n;j<n+31", "j=0;j<n").replace(
    "if(j%2===0&&j<n)pictures[name+j]=['lift','profile'].map(shot);",
    "if(j===4)pictures[name+j]=['sleeves','drape','edge'].map(shot);",
)
arm = arm.replace(
    "return {n:m.name,side:q.key,points,hits:",
    """const lip=[];
    for(let r=5;r<40;r+=5){const i=57*r+56;lip.push(point(i).distanceTo(point(i+2337)))}
    return {n:m.name,side:q.key,points,lip,hits:""",
)
(dst / "sleeve.js").write_text(arm)
(dst / "verify.cjs").write_text(runner)
(dst / "look.js").write_text((here / "look150.js").read_text())
subprocess.run(["node", "--check", dst / "studio.js"], check=True)
if args.serve:
    wasm97.DST = dst
    wasm97.serve()
