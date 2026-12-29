"""Project shared seam compression on the pinned 169 room."""

from cloth169 import ROOT, room as base, digest, wasm97
from pathlib import Path
import shutil
import subprocess
import sys

room = ROOT / "rain82cloth170"
here = Path(__file__).parent


def stage():
    if (
        digest(base / "studio.js")
        != "9ce987b6f48a251ee08a5163d030ac19024b4a618c7f73a62ff279cf14e350d3"
    ):
        raise ValueError("169 drift")
    code = (base / "studio.js").read_text(encoding="utf8")

    def change(a, b):
        nonlocal code
        if code.count(a) != 1:
            raise ValueError(a)
        code = code.replace(a, b)

    js = (here / "compression170.js").read_text()
    change(" function slit166(){", js + "\n function slit166(){")
    change("slit166();paths(true)", "slit166();compression170();paths(true)")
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
        (room / f).write_text((base / f).read_text().replace("18970/", "18971/"))
    (room / "stage.json").write_text('{"port":18971}')
    (room / "studio.js").write_bytes(code.encode())
    print(digest(room / "studio.js"))


if __name__ == "__main__":
    if "--serve" in sys.argv:
        wasm97.DST = room
        wasm97.serve()
    else:
        stage()
