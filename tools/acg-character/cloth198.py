"""A dedicated serial WASM validation room for the pinned 197 material."""

from cloth197 import ROOT, room as base, digest, wasm97
import sys
import subprocess
import shutil

room = ROOT / "rain82cloth198"


from cloth168 import serial
from pathlib import Path

def stage():
    if (
        digest(base / "studio.js")
        != "c690fdc04b47eb96c9280fef46f8fcceeb61d4cb0d226fc60dc12ff0d4985e71"
    ):
        raise ValueError("197 drift")
    code = (base / "studio.js").read_text(encoding="utf8")

    code = serial(code)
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
    shutil.copyfile(base/'survey.js',room/'survey.js')
    probe=(base/'travel185.js').read_text()
    if 'const hits=contacts(panels);' not in probe or 'travel,count' not in probe:
        raise ValueError('Incomplete survey')
    (room/'coverage.js').write_text(probe)
    for f in ("verify.cjs", "screen.cjs", "survey.cjs", "poses.cjs"):
        (room / f).write_text((base / f).read_text().replace("18998/", "18999/"))
    (room/"coverage.cjs").write_text((room/"survey.cjs").read_text().replace("'survey.js'","'coverage.js'"))
    (room / "stage.json").write_text('{"port":18999}')
    (room / "studio.js").write_bytes(code.encode())
    print(digest(room / "studio.js"))


if __name__ == "__main__":
    if "--serve" in sys.argv:
        wasm97.DST = room
        wasm97.serve()
    else:
        stage()
