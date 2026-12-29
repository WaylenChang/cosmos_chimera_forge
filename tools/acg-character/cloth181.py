"""Length-conserving local redistribution."""

from cloth179 import ROOT, room as base, digest, wasm97
from pathlib import Path
import shutil
import subprocess
import sys

room = ROOT / "rain82cloth181"
here = Path(__file__).parent


def stage():
    if (
        digest(base / "studio.js")
        != "44bee62eda05e6c0b168e0c9e5c3b933d874a3108d4aacee95d6dfd28a1a2dc1"
    ):
        raise ValueError("179 drift")
    code = (base / "studio.js").read_text(encoding="utf8")

    def change(a, b):
        nonlocal code
        if code.count(a) != 1:
            raise ValueError(a)
        code = code.replace(a, b)

    room.mkdir(exist_ok=True)
    if digest(base/"weave.c") != "6fb2dd7597a459b5b20f5975333deea11a32ce0cc5cb54d281949a4b85402435":
        raise ValueError("179 kernel drift")
    for f in ("weave.c","weave.wasm"):
        shutil.copyfile(base/f,room/f)
    change(" function slit166(){", (here/"transport181.js").read_text()+" function slit166(){")
    change('support172();trace163("final");','transport181();support172();trace163("final");')
    subprocess.run(["node", "--check"], input=code.encode(), check=True)
    room.mkdir(exist_ok=True)
    for f in [
        *base.glob("*.glb"),
        *(
            base / f
            for f in (
                "mineHold.js",
                "mineJoin.js",
                "sleeve.js",
                "screen156.js",
                "survey.js",
                "quick.js",
                "poses.js",
            )
        ),
    ]:
        dest = room / f.name
        if not dest.exists():
            shutil.copyfile(f, dest)
        if digest(dest) != digest(f):
            raise ValueError(dest)
    for f in ("verify.cjs", "screen.cjs", "survey.cjs", "poses.cjs"):
        (room / f).write_text((base / f).read_text().replace("18980/", "18982/"))
    (room / "stage.json").write_text('{"port":18982}')
    (room / "studio.js").write_bytes(code.encode())
    print(digest(room / "studio.js"))


if __name__ == "__main__":
    if "--serve" in sys.argv:
        wasm97.DST = room
        wasm97.serve()
    else:
        stage()
