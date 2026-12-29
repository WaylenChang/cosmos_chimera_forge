"""Branch directly from the restored 114 player."""

import json
import hashlib
import shutil
import sys
import subprocess
from pathlib import Path
import silk115 as probe
import wasm97

src = probe.src
version = 126 if "--limited" in sys.argv else 125
dst = src.with_name(f"rain82silk{version}")
if (
    set(sys.argv[1:]) - {"--serve", "--limited", "--verify", "--build"}
    or sum(flag in sys.argv for flag in ("--serve", "--verify", "--build")) != 1
):
    sys.exit("Select --build, --verify or --serve. Add --limited for 126.")
raw = (src / "studio.js").read_bytes()
assert (
    hashlib.sha256(raw).hexdigest()
    == "bff982fa4a573c01526fd885a8ef66bb55a7420e2dbe3a44d6efe05dd80e57cf"
)
text = raw.decode()
for before, after in [
    (
        "function swing114(",
        Path(__file__).with_name("contact125.js").read_text() + "\nfunction swing114(",
    ),
    (
        "return cloth=>{redistribute();swing(cloth)}",
        "const correct=contact125(silk,panels);return (cloth,skirt)=>{redistribute();swing(cloth);correct(skirt)}",
    ),
    (
        " const sleeveFinishes=[];",
        " let skirtSupport125,early125; const sleeveFinishes=[];",
    ),
    ("    hem113(cloth);", "    hem113(cloth,early125?skirtSupport125:null);"),
    (
        "finish(dt){for(const f of sleeveFinishes)f();view.join103?.();if(finalBand86)finalBand86(dt,press56);else press56?.()",
        """finish(dt){
  early125=press56&&view.clip&&!sleeveCycle47.has(view)&&!['chr_climb_move','chr_climb_idle','chr_craft_forge'].includes(view.clip.name);
  if(early125){
   view.join103?.();press56();
   skirtSupport125??=skirt125(view);
   skirtSupport125.update();
  }
  for(const f of sleeveFinishes)f();
  view.join103?.();
  if(finalBand86)finalBand86(dt,early125?null:press56);else if(!early125)press56?.()""",
    ),
]:
    assert text.count(before) == 1
    text = text.replace(before, after)
if version == 126:
    # Keep the selected player on unreviewed actions. The coupled gait
    # path only changes lining orientation, with no skirt displacement.
    for before, after in [
        (
            "!['chr_climb_move','chr_climb_idle','chr_craft_forge'].includes(view.clip.name)",
            "['chr_idle_long','chr_talk_idle'].includes(view.clip.name)",
        ),
        (
            "hem113(cloth,early125?skirtSupport125:null);",
            "hem113(cloth,early125?skirtSupport125:sleeveCycle47.has(view)&&['chr_run','chr_idle','chr_walk'].includes(view.clip.name)?null:undefined);",
        ),
        (
            "swing(cloth);correct(skirt)",
            "swing(cloth);if(skirt!==undefined)correct(skirt)",
        ),
    ]:
        assert text.count(before) == 1
        text = text.replace(before, after)
output = text.replace(src.name, dst.name).encode()
if "--build" not in sys.argv:
    if (dst / "studio.js").read_bytes() != output or json.loads(
        (dst / "stage.json").read_bytes()
    )["port"] != 18801 + version:
        raise ValueError("Unexpected player or stage")
    files = list(src.glob("*.glb"))
    if len(files) != 3 or any(
        f.read_bytes() != (dst / f.name).read_bytes() for f in files
    ):
        raise ValueError("Model drift")
    print("Verified player and models", version)
    if "--serve" in sys.argv:
        wasm97.DST = dst
        wasm97.serve()
    sys.exit()
dst.mkdir()
probe.dst, probe.version = dst, version
probe.prepare()
for file in src.glob("*.glb"):
    shutil.copyfile(file, dst / file.name)
    assert file.read_bytes() == (dst / file.name).read_bytes()
(dst / "studio.js").write_bytes(output)
(dst / "stage.json").write_text(json.dumps(dict(port=18801 + version)))
subprocess.run(["node", "--check", dst / "studio.js"], check=True)
