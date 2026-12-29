"""Install a shared live sleeve solver in a separate verified 131 room."""

import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path
import wasm97
from resume_amemori import ROOT

src = ROOT / "rain82silk131"
dst = ROOT / "rain82silk133"
raw = (src / "studio.js").read_bytes()
if (
    hashlib.sha256(raw).hexdigest()
    != "a476916d139c79f705305ee2c894e2ead2729bc5e5120578c4ab8a4535e39ed9"
):
    raise ValueError("Wrong player")
text = raw.decode()
for old, new in [
    (
        "function swing114(",
        Path(__file__).with_name("hanging133.js").read_text() + "\nfunction swing114(",
    ),
    (
        "function sleeveBend89(silk,forge,free=false)",
        "function sleeveBend89(silk,forge,free=false,live=false)",
    ),
    (
        " if(free){const redistribute=",
        " if(live)return hanging132(silk,panels);\n if(free){const redistribute=",
    ),
    ("  let bend89,forge91,hem113;", "  let bend89,forge91,hem113,live132,last132;"),
    (
        "  sleeveFinishes.push(()=>{",
        '  sleeveFinishes.push(dt=>{\n   const active132=["chr_mine_pick","chr_walk","chr_run"].includes(view.clip?.name);\n   if(!active132)last132=null;',
    ),
    (
        "    view.cloth86.sleeve(pair,side,upper());",
        "    if(!active132)view.cloth86.sleeve(pair,side,upper());",
    ),
    (
        "   }else if(view.clip){\n    hem113??=",
        """   }else if(active132){
    live132??=sleeveBend89(silk,false,true,true);
    live132(last132===view.clip?dt:-1);
    last132=view.clip;
   }else if(view.clip){
    hem113??=""",
    ),
    (
        "gesture127=['chr_mine_pick','chr_revive_ally','chr_interact_pickup']",
        "gesture127=['chr_revive_ally','chr_interact_pickup']",
    ),
    ("for(const f of sleeveFinishes)f();", "for(const f of sleeveFinishes)f(dt);"),
    (
        "['climb_idle','climb_move','craft_forge'].includes(startup)",
        "['climb_idle','climb_move','craft_forge','mine_pick'].includes(startup)",
    ),
]:
    if text.count(old) != 1:
        raise ValueError(old)
    text = text.replace(old, new)
output = text.replace(src.name, dst.name).encode()
if "--build" in sys.argv:
    dst.mkdir()
    runner = (
        (src / "verify.cjs")
        .read_text()
        .replace("18932/", "18934/")
        .replace("18915/", "18932/")
        .replace("BASE114", "BASE131")
        .replace("rain82silk114", "rain82silk131")
        .replace("'probe.js'", "'motion.js'")
    )
    (dst / "verify.cjs").write_text(runner)
    shutil.copyfile(Path(__file__).with_name("probe132.js"), dst / "motion.js")
    for f in src.glob("*.glb"):
        shutil.copyfile(f, dst / f.name)
    (dst / "studio.js").write_bytes(output)
    (dst / "stage.json").write_text(json.dumps(dict(port=18934)))
    subprocess.run(["node", "--check", dst / "studio.js"], check=True)
if (dst / "studio.js").read_bytes() != output:
    raise ValueError("Player drift")
for f in src.glob("*.glb"):
    if f.read_bytes() != (dst / f.name).read_bytes():
        raise ValueError("Model drift")
if "--serve" in sys.argv:
    wasm97.DST = dst
    wasm97.serve()
