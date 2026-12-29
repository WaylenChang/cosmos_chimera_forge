"""Stage the Amemori skirt study from the verified sleeve player."""

import argparse
import hashlib
import shutil
import subprocess
from pathlib import Path
from resume_amemori import ROOT, GLB
import wasm97

src = ROOT / "rain82silk147"
dst = ROOT / "rain82hem148"
here = Path(__file__).parent
raw = (src / "studio.js").read_bytes()
if (
    hashlib.sha256(raw).hexdigest()
    != "bb1402401633e78497c329be8054e0dfee3f796603c6e602bb5226bf3249e020"
):
    raise ValueError("147 player changed")
if hashlib.sha256((src / "amemori_sumiha.glb").read_bytes()).hexdigest() != GLB:
    raise ValueError("147 model changed")
player = raw.decode()


def patch(old, new):
    global player
    if player.count(old) != 1:
        raise ValueError(old)
    player = player.replace(old, new)


# Keep gravity and acceleration in the existing fixed-step integrator.
patch(
    "pleat:bob85(25,.029),outer:bob85(29,.021)",
    "pleat:bob85(28,.026),outer:bob85(31,.022),bend:bob85(39,.010)",
)
patch("[h.outer,.865]", "[h.outer,.865],[h.bend,.957]")
patch(
    "p.set(k*.123,height,.02).applyMatrix4(hips).lerp(b,.58)",
    "p.set(k*.123,height,.02).applyMatrix4(hips).lerp(b,mode===h.bend?.26:.58)",
)
patch(
    "function pleats95(t,bones,left,right,depth)",
    "function pleats95(t,bones,left,right,depth,midL,midR)",
)
patch(
    "mode==='pleat'?.271:.229);",
    "mode==='pleat'?.271:.229,sides[0].bend.x,sides[1].bend.x);",
)
patch(
    "const mix=smooth(rest[k],-.103,.103);",
    """const mix=smooth(rest[k],-.103,.103);
  // A broad bend between the pinned waistband and the swinging hem.
  const bend=4*drop*(1-drop);""",
)
for axis in "xyz":
    patch(
        f"((right.{axis}-left.{axis})*mix+left.{axis})*drop;",
        f"((right.{axis}-left.{axis})*mix+left.{axis})*drop+((midR.{axis}-midL.{axis})*mix+midL.{axis})*bend;",
    )
patch(
    "multiplyScalar(d);\n     const e=blend.elements;",
    """multiplyScalar(d);
     offset.addScaledVector(p.lerpVectors(sides[0].bend.x,sides[1].bend.x,S(-.103,.103,rest.getX(i))),4*d*(1-d));
     const e=blend.elements;""",
)
patch(
    "const push=Math.min(running?.028:pennant?.105:.087+ease",
    """// Thicker pleats yield less to side pressure and stay sewn at the waist.
    const panel=['Red skirt','Over skirt'].includes(m.userData.studyPart);
    const compliance=panel?.024*THREE.MathUtils.smoothstep(1.071-t.source.attributes.position.getY(i),0,.16):.087+ease;
    const push=Math.min(running?.028:pennant?.105:compliance""",
)
patch(
    "i+=8){\n  const x=p.getX(i),y=p.getY(i);",
    "i+=arm?8:1){\n  const x=p.getX(i),y=p.getY(i);",
)
patch(
    "const a=Math.floor(u),b=Math.floor(v);\n   if(b>=0&&b<H-1&&a>=0&&a<W-1)",
    "const a=Math.floor(u),b=Math.floor(v);\n   if(b>=0&&b<H-1&&a>=0&&(!arm||a<W-1))",
)
patch(
    "if(before.distanceToSquared(q)<1e-14)continue;",
    """if(!arm&&gap<.03){
    // Reapply the leg limit after hand pressure, including the rear wrap.
    const u=W*(.5+Math.atan2(q.x,q.z)/wrap),a=Math.floor(u);
    const b=Math.floor(v),s=u-a,t=v-b,r=Math.hypot(q.x,q.z);
    if(b>=0&&b<H-1&&r>.02){
     const limit=(1-t)*((1-s)*field[at(a,b)]+s*field[at(a+1,b)])+t*((1-s)*field[at(a,b+1)]+s*field[at(a+1,b+1)]);
     const push=Math.max(0,limit+.012-r)/r;
     q.x+=q.x*push;q.z+=q.z*push;
    }
    q.lerp(before,1-smooth26(0,.087,1.071-y));
   }
   if(before.distanceToSquared(q)<1e-14)continue;""",
)
patch("dx=silk?4:7,dy=2", "dx=silk?4:2,dy=silk?2:1")
patch("if(changed&&width&&window.batch98)", "if(changed&&silk&&window.batch98)")
# Reuse the verified room camera and full-skin triangle test.
probe = (src / "motion.js").read_text()
probe = (
    probe[: probe.index(" const clips=")]
    .replace("UpperArm|LowerArm|ForeArm", "UpperLeg|LowerLeg")
    .replace("[q.geo,q.binding]", "[q.geo]")
    .replace("Math.floor(k%2337/57),k%57,k>=2337?1:0", "k,+p.getY(k).toFixed(3)")
    .replace("No arm skin", "No leg skin")
)
probe = probe.replace(
    "hip:[",
    "sideHem:['Hips',[0,.925,0],[1.02,.025,.11]],rearHem:['Hips',[0,.925,0],[-.28,0,-1.02]],hip:[",
)
probe += (here / "hem148_probe.js").read_text()
runner = (
    (src / "verify.cjs")
    .read_text()
    .replace("18948/';", "18949/';")
    .replace("18934/", "18948/")
    .replace("../rain82silk133", "../rain82silk147")
    .replace("BASE133", "BASE147")
)
parser = argparse.ArgumentParser()
parser.add_argument("--serve", action="store_true")
args = parser.parse_args()
dst.mkdir(exist_ok=True)
for f in src.glob("*.glb"):
    if not (dst / f.name).exists():
        shutil.copyfile(f, dst / f.name)
    if (dst / f.name).read_bytes() != f.read_bytes():
        raise ValueError(f.name)
(dst / "motion.js").write_text(probe)
(dst / "verify.cjs").write_text(runner)
(dst / "stage.json").write_text('{"port":18949}')
(dst / "studio.js").write_bytes(player.encode())
subprocess.run(["node", "--check", dst / "studio.js"], check=True)
if args.serve:
    wasm97.DST = dst
    wasm97.serve()
