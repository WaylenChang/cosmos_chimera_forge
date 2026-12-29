"""Isolate a mining-only drape revision and compare the final sleeve surfaces."""

from pathlib import Path
import argparse
import hashlib
import shutil
import subprocess
from resume_amemori import ROOT, GLB
import wasm97

src = ROOT / "rain82join151"
dst = ROOT / "rain82drape152"
parser = argparse.ArgumentParser()
parser.add_argument("--serve", action="store_true")
args = parser.parse_args()
for name, h in {
    "studio.js": "5bc6ddd89f5d5f48cbb59c1271ff24f80adae5066b9ee1f3bce9b8700ca17992",
    "amemori_sumiha.glb": GLB,
}.items():
    if hashlib.sha256((src / name).read_bytes()).hexdigest() != h:
        raise ValueError(name)
player = (src / "studio.js").read_bytes().decode()
for old, new in [
    (
        " const returns=[];",
        Path(__file__).with_name("bend152.js").read_text() + "\n const returns=[];",
    ),
    (
        "    if(mining)returnEdge();",
        "    if(mining){returnEdge();bend152();release152();hang152()}",
    ),
]:
    if player.count(old) != 1:
        raise ValueError(old)
    player = player.replace(old, new)
dst.mkdir(exist_ok=True)
for f in src.glob("*.glb"):
    if not (dst / f.name).exists():
        shutil.copyfile(f, dst / f.name)
    if (dst / f.name).read_bytes() != f.read_bytes():
        raise ValueError(f.name)
(dst / "stage.json").write_text('{"port":18953}')
(dst / "studio.js").write_bytes(player.encode())
for name in ["mineJoin.js", "sleeve.js"]:
    shutil.copyfile(src / name, dst / name)
probe = (src / "mineHold.js").read_text()
probe = probe.replace("function shot(kind){", "function shot(kind,turn=0){").replace(
    "cam.position.copy(center).addScaledVector(axis,1.14)",
    "axis.applyAxisAngle(new V(0,1,0),turn);cam.position.copy(center).addScaledVector(axis,1.14)",
)
probe = probe.replace(
    "results.push({j,points});",
    """const grid=[0,15,18,20,24,34,45,60].includes(j)?panels.map(q=>{
   const m=q.mesh,p=q.geo.attributes.position;
   return Array.from({length:2337},(_,i)=>m.boneTransform(i,new V().fromBufferAttribute(p,i)).applyMatrix4(m.matrixWorld).toArray());
  }):null;
  results.push({j,points,grid});""",
).replace(
    "['sleeves','Right','Left'].map(shot)",
    "['sleeves','Right','Left'].map(k=>shot(k)).concat([1.4,-1.4].flatMap(t=>['Right','Left'].map(k=>shot(k,t))))",
)
(dst / "mineHold.js").write_text(probe)
runner = (
    (src / "verify.cjs")
    .read_text()
    .replace("18952/", "18953/")
    .replace("18951/", "18952/")
    .replace("BASE150", "BASE151")
    .replace("rain82fall150", "rain82join151")
)
(dst / "verify.cjs").write_text(runner)
subprocess.run(["node", "--check", dst / "studio.js"], check=True)
if args.serve:
    wasm97.DST = dst
    wasm97.serve()
