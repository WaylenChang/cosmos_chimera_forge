"""Stage matched tests on the mounted 114 room and its separate successor."""

import hashlib
import json
import shutil
import sys
import subprocess
import wasm97
from fold118 import plans, solver
from resume_amemori import ROOT

src = ROOT / "rain82silk114"
version = (
    int(sys.argv[sys.argv.index("--version") + 1]) if "--version" in sys.argv else 115
)
if version not in (115, 116, 117, *plans):
    raise ValueError("Unknown sleeve trial")
dst = ROOT / f"rain82silk{version}"
clips = [
    "chr_run",
    "chr_mine_pick",
    "chr_revive_ally",
    "chr_idle",
    "chr_idle_long",
    "chr_walk",
    "chr_talk_idle",
    "chr_interact_pickup",
]


def prepare():
    dst.mkdir(exist_ok=True)
    runner = (
        (src / "verify.cjs")
        .read_text()
        .replace("18915/", f"{18801 + version}/")
        .replace("18906/", "18915/")
        .replace("BASE105", "BASE114")
        .replace("rain82perf105", "rain82silk114")
    )
    (dst / "verify.cjs").write_text(runner)
    (dst / "screen.cjs").write_text(runner.replace("'probe.js'", "'screen110.js'"))
    shutil.copyfile(src / "screen110.js", dst / "screen110.js")
    for file in ["probe.js", "contact.js"]:
        s = (
            (src / file)
            .read_text(encoding="utf8")
            .replace(
                "['chr_climb_idle','chr_climb_move','chr_craft_forge']",
                json.dumps(clips),
            )
        )
        s = s.replace(
            "if(['Draped silk','Knife pleat','Shoulder strap'].includes(a.key))",
            "if(a.key==='Draped silk')",
        ).replace(
            "['Draped silk','Knife pleat','Shoulder strap'].includes(q.key)",
            "q.key==='Draped silk'",
        )
        (dst / file).write_text(s, encoding="utf8")


if __name__ == "__main__":
    if "--serve" in sys.argv:
        wasm97.DST = dst
        wasm97.serve()
    elif "--prepare" in sys.argv:
        prepare()


def build():
    raw = (src / "studio.js").read_bytes()
    if (
        hashlib.sha256(raw).hexdigest()
        != "bff982fa4a573c01526fd885a8ef66bb55a7420e2dbe3a44d6efe05dd80e57cf"
    ):
        raise ValueError("Unexpected player")
    text = raw.decode()
    start = text.index("function freeHem113(")
    text = (
        text[:start]
        + (
            solver(version)
            if version in plans
            else (wasm97.HERE / f"finish{version}.js").read_text(encoding="utf8")
        )
        + "\n"
        + text[text.index("function sleeveBend89(", start) :]
    )
    for old, new in [
        (
            "if(free){const redistribute=freeHem113(silk,panels),swing=swing114(panels);return cloth=>{redistribute();swing(cloth)}}",
            """if(free){
  for(const panel of panels)panel.path=Array.from({length:W},()=>new V());
  const swing=swing114(panels),finish=finish115(silk,panels);
  return (cloth,skirt)=>{
   for(const panel of panels)panel.read();
   swing(cloth);
   finish(skirt,cloth);
  }
 }""",
        ),
        (
            " const sleeveFinishes=[];",
            " let support115=null,early115=false;\n const sleeveFinishes=[];",
        ),
        ("    hem113(cloth);", "    hem113(cloth,early115?support115:null);"),
        (
            "finish(dt){for(const f of sleeveFinishes)f();view.join103?.();if(finalBand86)finalBand86(dt,press56);else press56?.()",
            """finish(dt){
  early115=!!press56&&!!view.clip&&!sleeveCycle47.has(view)&&!['chr_climb_move','chr_climb_idle','chr_craft_forge'].includes(view.clip.name);
  if(early115){
   view.join103?.();
   press56();
   support115??=pleats115(view);
   support115.update();
  }
  for(const f of sleeveFinishes)f();
  view.join103?.();
  if(finalBand86)finalBand86(dt,early115?null:press56);else if(!early115)press56?.()""",
        ),
    ]:
        if text.count(old) != 1:
            raise ValueError(old)
        if version < 117:
            new = new.replace("finish(skirt,cloth);", "finish(skirt);")
        text = text.replace(old, new)
    for f in src.glob("*.glb"):
        if not (dst / f.name).exists():
            shutil.copyfile(f, dst / f.name)
        if f.read_bytes() != (dst / f.name).read_bytes():
            raise ValueError(f)
    output = text.replace(src.name, dst.name).encode()
    player = dst / "studio.js"
    if player.exists() and player.read_bytes() != output:
        raise ValueError("Output differs from archived player. Use a new study number.")
    if not player.exists():
        player.write_bytes(output)
    (dst / "stage.json").write_text(json.dumps({"port": 18801 + version}))
    subprocess.run(["node", "--check", dst / "studio.js"], check=True)


if __name__ == "__main__" and "--build" in sys.argv:
    build()
