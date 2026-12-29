"""Damp unresolved cloth projection on 174."""

from cloth174 import ROOT, room as base, digest, wasm97
from pathlib import Path
import shutil
import subprocess
import sys

room = ROOT / "rain82cloth175"
here = Path(__file__).parent


def stage():
    if (
        digest(base / "studio.js")
        != "ff48cdf7419d973e6bb39315aa77ef9c219b9bedfccee589d4b18ac2be2b8253"
    ):
        raise ValueError("174 drift")
    code = (base / "studio.js").read_text(encoding="utf8")

    def change(a, b):
        nonlocal code
        if code.count(a) != 1:
            raise ValueError(a)
        code = code.replace(a, b)

    finish=(here/"finish175.js").read_text()
    change(" function lengthStep(c){",finish+"\n function lengthStep(c,gain=1){")
    change("multipliers[f]=Math.max(-.12,", "multipliers[f]=gain*Math.max(-.12,")
    change("for(let pass=0;pass<(hinge?64:24)&&lengthStep(c);pass++){}",
           "let pass=0;while(pass<24&&lengthStep(c))pass++;\n   if(hinge&&pass===24){finish175(c);relax175(c,0);relax175(c,1)}")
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
        (room / f).write_text((base / f).read_text().replace("18975/", "18976/"))
    (room / "stage.json").write_text('{"port":18976}')
    (room / "studio.js").write_bytes(code.encode())
    print(digest(room / "studio.js"))


if __name__ == "__main__":
    if "--serve" in sys.argv:
        wasm97.DST = room
        wasm97.serve()
    else:
        stage()
