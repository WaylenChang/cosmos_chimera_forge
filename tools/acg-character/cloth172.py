"""Project lining contact on the pinned 171 room."""

from cloth171 import ROOT, room as base, digest, wasm97
from pathlib import Path
import shutil
import subprocess
import sys

room = ROOT / "rain82cloth172"
here = Path(__file__).parent


def stage():
    if (
        digest(base / "studio.js")
        != "0e4ff15fbbec92b0019889e344e50c6754ec09c5c70a4dc1fa9a9265388ec9aa"
    ):
        raise ValueError("171 drift")
    code = (base / "studio.js").read_text(encoding="utf8")

    def change(a, b):
        nonlocal code
        if code.count(a) != 1:
            raise ValueError(a)
        code = code.replace(a, b)

    js = (here / "support172.js").read_text()
    change(" const planes162=rest.map", js + "\n const planes162=rest.map")
    change('trace163("final");', 'support172();trace163("final");')
    change("    lining171(f,r,c,i);", "    u.copy(dirs172[f][i]);")
    change("if(offset171.lengthSq()>1e-20)u.copy", "if(offset171.lengthSq()<=1e-20)throw Error('Degenerate sleeve basis');u.copy")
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
        (room / f).write_text((base / f).read_text().replace("18972/", "18973/"))
    (room / "stage.json").write_text('{"port":18973}')
    (room / "studio.js").write_bytes(code.encode())
    print(digest(room / "studio.js"))


if __name__ == "__main__":
    if "--serve" in sys.argv:
        wasm97.DST = room
        wasm97.serve()
    else:
        stage()
