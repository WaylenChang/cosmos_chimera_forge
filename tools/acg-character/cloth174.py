"""Stabilize the cloth clock and elbow contact on 173."""

from cloth173 import ROOT, room as base, digest, wasm97
from pathlib import Path
import shutil
import subprocess
import sys

room = ROOT / "rain82cloth174"
here = Path(__file__).parent


def stage():
    if (
        digest(base / "studio.js")
        != "835f5d8f5ecec894a7b048bbd248aa7df546204fd52ab8a4e4110b6174f41225"
    ):
        raise ValueError("173 drift")
    code = (base / "studio.js").read_text(encoding="utf8")

    def change(a, b):
        nonlocal code
        if code.count(a) != 1:
            raise ValueError(a)
        code = code.replace(a, b)

    clock = (here / "clock174.js").read_text()
    change("function solveFabric(", clock + "\nfunction solveFabric(")
    change("const steps=reset?36:Math.ceil(dt*120);\n  solveFabric({steps,h:reset?1/120:steps?dt/steps:0,",
           "const {steps,h}=clothStep174(dt,reset?36:0);\n  solveFabric({steps,h,")
    change("const steps=reset?84:Math.ceil(dt*120);\n  const h=reset?1/120:steps?dt/steps:0;",
           "const {steps,h}=clothStep174(dt,reset?84:0);")
    first = code.index("      const axis=sArm<0?along:fore;")
    end = code.index("      point161.lerp(root160,",first)
    change(code[first:end],(here/"bisector174.js").read_text()+"\n")
    change("Math.min(.75*L,distanceIn","Math.min(.70*L,distanceIn")
    change("pass<24&&lengthStep(c)", "pass<(hinge?64:24)&&lengthStep(c)")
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
        (room / f).write_text((base / f).read_text().replace("18974/", "18975/"))
    (room / "stage.json").write_text('{"port":18975}')
    (room / "studio.js").write_bytes(code.encode())
    print(digest(room / "studio.js"))


if __name__ == "__main__":
    if "--serve" in sys.argv:
        wasm97.DST = room
        wasm97.serve()
    else:
        stage()
