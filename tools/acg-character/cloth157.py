"""Build a material-space trim and sleeve trial in an isolated room."""

import shutil
import subprocess
import sys
from pathlib import Path
from cloth156 import dst as base, digest, ROOT, wasm97

room = ROOT / "rain82cloth157"
here = Path(__file__).parent


def build():
    if (
        digest(base / "studio.js")
        != "e9f2cb3a2f2da310b9cc87232f58846159c8570cee25e42d71d0b522e49a42db"
    ):
        raise ValueError("156 drift")
    player = (base / "studio.js").read_text(encoding="utf8")

    def splice(first, after, code):
        nonlocal player
        start = player.index(first)
        stop = player.index(after, start)
        player = player[:start] + code + "\n" + player[stop:]

    def replace(old, new):
        nonlocal player
        if player.count(old) != 1:
            raise ValueError(old)
        player = player.replace(old, new)

    splice(
        " // Search in the unloaded pattern",
        " function shift(p,i,ref,displacement)",
        " const finishTrim=stitchTrim(surfaces,trim);",
    )
    splice(
        "  for(const {t,p,refs,follow} of trim){",
        "function sleeveMaterial(",
        """  finishTrim();
 };
}
"""
        + (here / "stitch157.js").read_text(encoding="utf8"),
    )
    replace("const strength=.009*", "const strength=.0055*")
    replace("const drag=1.2*1.2/(2*.08);", "const drag=1.2*.96/(2*.10);")
    replace("1-.28*q.r/R", "1-.52*q.r/R")
    # All skinning coordinates come from the current skeleton and cut.
    for name in ("view.clip", "chr_", "fetch(", "sleeveCycle47"):
        if (
            name
            in player[
                player.index("function solveFabric(") : player.index(
                    "function motion88("
                )
            ]
        ):
            raise ValueError(name)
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
        text = (base / f).read_text().replace("18957/", "18958/")
        (room / f).write_text(text)
    (room / "studio.js").write_bytes(player.encode())
    (room / "stage.json").write_text('{"port":18958}')
    print(room, digest(room / "studio.js"))


if __name__ == "__main__":
    if "--serve" in sys.argv:
        wasm97.DST = room
        wasm97.serve()
    else:
        build()
