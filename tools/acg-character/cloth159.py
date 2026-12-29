"""Build the isolated warp and weft study."""

from pathlib import Path
import shutil
import subprocess
import sys
from cloth158 import room as base, digest, ROOT, wasm97
from poses157 import prepare

room = ROOT / "rain82cloth159"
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

    start = player.index(" function bridge(x,f,i){")
    end = player.index("  // Interpolate directions about", start)
    player = (
        player[:start]
        + (here / "bearing159.js").read_text(encoding="utf8")
        + player[end:]
    )
    replace(
        "const roll=Math.atan2(across.y,normal.y)*smooth26(.2,.8,Math.hypot(fore.x,fore.z))*smooth26(36,56,c);",
        "const roll=0;",
    )
    replace("const pin=!r||!c;", "const pin=!r||(!c&&r<=3);")
    replace(
        "for(let c=1;c<=C;c++){\n    const l=sheets",
        "for(let c=0;c<=C;c++){\n    const l=sheets",
    )
    replace("if(r<=startRow||!c)line154", "if(r<=startRow||(!c&&r<=16))line154")
    replace(
        "line154[r].lerp(base[i],1-smooth26(0,4,c));",
        "line154[r].lerp(base[i],(1-smooth26(0,4,c))*(1-smooth26(16,20,r)));",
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
        text = (base / f).read_text().replace("18959/", "18960/")
        (room / f).write_text(text)
    (room / "studio.js").write_bytes(player.encode())
    (room / "stage.json").write_text('{"port":18960}')
    prepare(room)
    print(room, digest(room / "studio.js"))


if __name__ == "__main__":
    if "--serve" in sys.argv:
        wasm97.DST = room
        wasm97.serve()
    else:
        build()
