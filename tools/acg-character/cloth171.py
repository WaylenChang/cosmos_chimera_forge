"""Transport lining normals on the pinned 170 room."""

from cloth170 import ROOT, room as base, digest, wasm97
from pathlib import Path
import shutil
import subprocess
import sys

room = ROOT / "rain82cloth171"
here = Path(__file__).parent


def stage():
    if (
        digest(base / "studio.js")
        != "40a25836ed5c56829d168616591b370a3637e68ef74444c0cecaf68672b8915d"
    ):
        raise ValueError("170 drift")
    code = (base / "studio.js").read_text(encoding="utf8")

    def change(a, b):
        nonlocal code
        if code.count(a) != 1:
            raise ValueError(a)
        code = code.replace(a, b)

    js = (here / "lining171.js").read_text()
    change(" const fixed=[],free=[],links=[];", js + "\n const fixed=[],free=[],links=[];")
    change("    u.setLength(gap+loft156(r,c)).add(d);", "    lining171(f,r,c,i);\n    u.setLength(gap+loft156(r,c)).add(d);")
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
        (room / f).write_text((base / f).read_text().replace("18971/", "18972/"))
    (room / "stage.json").write_text('{"port":18972}')
    (room / "studio.js").write_bytes(code.encode())
    print(digest(room / "studio.js"))


if __name__ == "__main__":
    if "--serve" in sys.argv:
        wasm97.DST = room
        wasm97.serve()
    else:
        stage()
