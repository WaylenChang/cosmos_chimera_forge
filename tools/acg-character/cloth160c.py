"""Build the isolated warp and weft study."""

from pathlib import Path
import shutil
import subprocess
import sys
from cloth158 import room as base, digest, ROOT, wasm97
from poses157 import prepare

room = ROOT / "rain82cloth160"
here = Path(__file__).parent


def build():
    if (
        digest(base / "studio.js")
        != "338959ef50af70c1092805ea08a6fd31e6a8b06e1209b1e776f7b1940213aa7b"
    ):
        raise ValueError("158 drift")
    player = (base / "studio.js").read_text(encoding="utf8")

    def replace(old, new):
        nonlocal player
        if player.count(old) != 1:
            raise ValueError(old)
        player = player.replace(old, new)

    replace(
        " function advance(dt){\n  for(const p of panels)p.read();",
        (here / "wrap160b.js").read_text(encoding="utf8")
        + "\n function advance(dt){\n  for(const p of panels)p.read();",
    )
    replace("surface154();weave();paths();", "surface154();wrap160();weave();paths();")
    replace(
        "pad-.009*(1-smooth26(0,6,i%W))",
        "pad+.002*(1-smooth26(0,6,i%W))+(seg.i?.004:.002)*t*t",
    )
    replace("e.x=(gain*(e.len-len)", "e.x=(gain*(len<e.len?.06:1)*(e.len-len)")
    replace(
        " function contact(){\n  for(const [f,face]",
        (here / "smooth160.js").read_text(encoding="utf8")
        + "\n function contact(){\n  for(const [f,face]",
    )
    replace("   project(weft,.62,.025);", "   soften160();project(weft,.52,.025);")
    replace("   project(warp,.75,.015);", "   project(warp,.52,.015);")
    replace(
        "   contact();\n  }\n };",
        "   contact();\n  }\n  for(let k=0;k<3;k++){soften160();contact()}\n };",
    )
    subprocess.run(["node", "--check"], input=player.encode(), check=True)
    room.mkdir(exist_ok=True)
    for f in base.glob("*.glb"):
        target = room / f.name
        if not target.exists():
            shutil.copyfile(f, target)
        if digest(target) != digest(f):
            raise ValueError(f)
    for f in ("mineHold.js", "mineJoin.js", "sleeve.js", "quick.js", "screen156.js"):
        shutil.copyfile(base / f, room / f)
    for f in ("verify.cjs", "screen.cjs"):
        text = (base / f).read_text().replace("18959/", "18961/")
        (room / f).write_text(text)
    (room / "studio.js").write_bytes(player.encode())
    (room / "stage.json").write_text('{"port":18961}')
    prepare(room)
    print(room, digest(room / "studio.js"))


if __name__ == "__main__":
    if "--serve" in sys.argv:
        wasm97.DST = room
        wasm97.serve()
    else:
        build()
