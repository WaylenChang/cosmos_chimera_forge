"""Refit the unloaded Amemori pleats before the 148 fixed-step cloth solve."""

import argparse
import hashlib
from pathlib import Path
import shutil
import subprocess

from resume_amemori import ROOT, GLB
import wasm97

src = ROOT / "rain82hem148"
dst = ROOT / "rain82hem149"
here = Path(__file__).parent
parser = argparse.ArgumentParser()
parser.add_argument("--serve", action="store_true")
args = parser.parse_args()
for name, expected in {
    "studio.js": "ae5e0a74ffe854caf8cd117fbe92cd92b6598a14dea6d3915aea28eba8bb3530",
    "amemori_sumiha.glb": GLB,
}.items():
    if hashlib.sha256((src / name).read_bytes()).hexdigest() != expected:
        raise ValueError(name)
player = (src / "studio.js").read_bytes().decode()
old = """  const source=m.geometry,geo=source.clone();
  m.geometry=geo;
  cleanup.push(()=>{if(m.geometry===geo)m.geometry=source;geo.dispose()});
  return {m,source,geo,dirty:false};"""
new = """  const original=m.geometry;
  const source=fall149(m,original),geo=source.clone();
  m.geometry=geo;
  cleanup.push(()=>{
   if(m.geometry===geo)m.geometry=original;
   geo.dispose();
   if(source!==original)source.dispose();
  });
  return {m,source,geo,dirty:false};"""
if player.count(old) != 1:
    raise ValueError("Skirt mount drift")
player = player.replace(old, new).replace(
    "function skirt56(", (here / "fall149.js").read_text() + "\nfunction skirt56("
)
# The inner face follows the outer displacement. Reserve the folded return
# only where the leg actually supports a pleat, with a soft contact onset.
old_limit = "const push=Math.max(0,limit+.012-r)/r;"
if player.count(old_limit) != 1:
    raise ValueError("Leg support changed")
player = player.replace(
    old_limit,
    """const depth=limit+(pleat?.020:.012)-r;
     const push=(pleat&&Math.abs(depth)<.006?(depth+.006)**2/.024:Math.max(0,depth))/r;""",
)
# A folded thick panel compresses less than the loose sleeve.
if player.count("const compliance=panel?.024") != 1:
    raise ValueError("Side pressure changed")
player = player.replace("const compliance=panel?.024", "const compliance=panel?.004")
dst.mkdir(exist_ok=True)
for f in src.glob("*.glb"):
    target = dst / f.name
    if not target.exists():
        shutil.copyfile(f, target)
    if target.read_bytes() != f.read_bytes():
        raise ValueError(f.name)
(dst / "stage.json").write_text('{"port":18950}')
(dst / "studio.js").write_bytes(player.encode())
probe = (src / "motion.js").read_text()
probe = probe.replace(
    "hip:[", "frontHem:['Hips',[0,.94,0],[0,.01,1.08]],hip:["
).replace("['hip','sideHem','rearHem']", "['hip','sideHem','rearHem','frontHem']")
(dst / "motion.js").write_text(probe)
runner = (
    (src / "verify.cjs")
    .read_text()
    .replace("18949/", "18950/")
    .replace("18948/", "18949/")
    .replace("rain82silk147", "rain82hem148")
    .replace("BASE147", "BASE148")
)
(dst / "verify.cjs").write_text(runner)
subprocess.run(["node", "--check", dst / "studio.js"], check=True)
if args.serve:
    wasm97.DST = dst
    wasm97.serve()
