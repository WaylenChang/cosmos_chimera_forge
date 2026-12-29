"""Isolated gesture study from the pinned 126 room."""

import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path
import wasm97
from resume_amemori import ROOT

version = int(sys.argv[1])
src = ROOT / "rain82silk126"
dst = ROOT / f"rain82silk{version}"
port = 18801 + version
raw = (src / "studio.js").read_bytes()
if (
    hashlib.sha256(raw).hexdigest()
    != "9f811ef9c604fa2599c3d71adc449ecf928e5444e9ff026bfe4748122ea9209e"
):
    raise ValueError("126 changed")
text = raw.decode()
source = Path(__file__).with_name(f"action{version}.js")
if not source.exists():
    source = dst / source.name
code = source.read_text()
for old, new in [
    ("function swing114(", code + "\nfunction swing114("),
    (
        " return {update,contact};",
        """ function depth(p){
  const y=p.y*50-10,k=Math.floor(y);
  if(k<0||k>=H-1)return 0;
  let min=Infinity;
  for(const {x,z,h} of planes){
   min=Math.min(min,h[k]+(h[k+1]-h[k])*(y-k)+.018-x*p.x-z*p.z);
   if(min<=0)return 0;
  }
  return .075*Math.tanh(min/.043);
 }
 return {update,contact,depth};""",
    ),
    (
        "const correct=contact125(silk,panels);return (cloth,skirt)=>",
        "const correct=contact125(silk,panels);let act;return (cloth,skirt,gesture)=>",
    ),
    (
        "if(skirt!==undefined)correct(skirt)",
        "if(gesture){act??=action127(silk,panels);act(skirt)}else if(skirt!==undefined)correct(skirt)",
    ),
    (" let skirtSupport125,early125;", " let skirtSupport125,early125,gesture127;"),
    (
        "  early125=press56",
        "  gesture127=['chr_mine_pick','chr_revive_ally','chr_interact_pickup'].includes(view.clip?.name);\n  early125=press56",
    ),
    (
        "&&['chr_idle_long','chr_talk_idle'].includes(view.clip.name);",
        "&&(gesture127||['chr_idle_long','chr_talk_idle'].includes(view.clip.name));",
    ),
    (
        "includes(view.clip.name)?null:undefined);",
        "includes(view.clip.name)?null:undefined,gesture127&&early125);",
    ),
]:
    if text.count(old) != 1:
        raise ValueError(old)
    text = text.replace(old, new)
if version >= 129:
    text = text.replace("act(skirt)", "act(skirt,gesture)").replace(
        "gesture127&&early125);", "gesture127&&early125&&view.clip.name);"
    )
if version == 128:
    text = text.replace("+.018-x*p.x-z*p.z", "+.044-x*p.x-z*p.z")
output = text.replace(src.name, dst.name).encode()
if "--serve" in sys.argv or "--verify" in sys.argv:
    files = list(src.glob("*.glb"))
    if len(files) != 3 or any(
        f.read_bytes() != (dst / f.name).read_bytes() for f in files
    ):
        raise ValueError("Model drift")
    if json.loads((dst / "stage.json").read_bytes())["port"] != port:
        raise ValueError("Stage drift")
    if (dst / "studio.js").read_bytes() != output:
        raise ValueError("Player drift")
    if "--verify" in sys.argv:
        print("Verified", version, hashlib.sha256(output).hexdigest())
        sys.exit()
    wasm97.DST = dst
    wasm97.serve()
    sys.exit()
dst.mkdir()
for f in src.glob("*.glb"):
    shutil.copyfile(f, dst / f.name)
    assert f.read_bytes() == (dst / f.name).read_bytes()
(dst / "studio.js").write_bytes(output)
(dst / "stage.json").write_text(json.dumps(dict(port=port)))
for name in ["probe.js", "contact.js", "review_test.cjs"]:
    shutil.copyfile(src / name, dst / name)
runner = (src / "verify.cjs").read_text().replace("18927/", f"{port}/")
(dst / "verify.cjs").write_text(runner)
(dst / "quick.cjs").write_text(runner.replace("'contact.js'", "'quick.js'"))
(dst / "quick.js").write_text(
    (src / "contact.js")
    .read_text()
    .replace(
        "if(j%4===0)",
        "if(j%4===0&&['chr_mine_pick','chr_revive_ally','chr_interact_pickup'].includes(name))",
    )
)
(dst / "between.js").write_text(
    (dst / "quick.js")
    .read_text()
    .replace("j<=12", "j<=14")
    .replace("j%4===0", "j%4===2")
)
(dst / "between.cjs").write_text(
    (dst / "quick.cjs")
    .read_text()
    .replace("quick.js", "between.js")
    .replace("18915/", "18927/")
    .replace("../rain82silk114", "../rain82silk126")
    .replace("BASE114", "BASE126")
)
subprocess.run(["node", "--check", dst / "studio.js"], check=True)
