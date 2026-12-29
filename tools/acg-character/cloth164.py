"""Solve the free corner mode inside the common fabric integration loop."""

from cloth163 import ROOT, room as base, digest, here, wasm97
import shutil
import subprocess
import sys

room = ROOT / "rain82cloth164"


def stage():
    if (
        digest(base / "studio.js")
        != "341ba3a087777cb4d51e7af80b8650afccbd064b7d079e5fdaabf955099383f7"
    ):
        raise ValueError("163 drift")
    code = (base / "studio.js").read_text(encoding="utf8")

    def change(a, b):
        nonlocal code
        if code.count(a) != 1:
            raise ValueError(a)
        code = code.replace(a, b)

    change(
        "out.copy(flow[q.c]).multiplyScalar(1-.52*q.r/R)",
        "out.copy(flow[q.c]).multiplyScalar((1-.52*q.r/R)*(q===bend164?1-carry164:1))",
    )
    change("face[N-1-W*10]", "face[N-1-W*13]")
    change(" const hinge163=", (here / "mode164.js").read_text() + " const hinge163=")
    change(
        "axis163.crossVectors(force163,gravity154)",
        "axis163.crossVectors(force163,axis164)",
    )
    change("Math.atan2(sine,-force163.y)", "Math.atan2(sine,force163.dot(axis164))")
    change(" function advance(dt){", " function advance(dt){\n  routed162=false;")
    change(
        "solveFabric({steps,h,reset,fixed,free,links,drag,",
        "solveFabric({steps,h,reset,fixed,free:particles164,links,drag,",
    )
    change(
        "for(const q of free)clear(q.x,q.f,q.i,.005);",
        "for(const q of free)clear(q.x,q.f,q.i,.005);\n    bendMode164(reset,pass,h);",
    )
    change(
        " const finishTrim=stitchTrim(surfaces,trim);",
        (here / "round164.js").read_text()
        + " const finishTrim=stitchTrim(surfaces,trim);",
    )
    change(
        "for(const {t,n,width,p,refs,world,move,length,gap,tube} of surfaces){",
        "for(const surface of surfaces){if(surface.tube){round164(surface);continue}const {t,n,width,p,refs,world,move,length,gap,tube}=surface;",
    )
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
            )
        ),
    ]:
        dest = room / f.name
        if not dest.exists():
            shutil.copyfile(f, dest)
        if digest(dest) != digest(f):
            raise ValueError(dest)
    for f in ("poses.js", "survey.js"):
        probe = (base / f).read_text()
        probe = probe.replace(
            "for(const col of [0,Math.floor((width-1)/2),width-1])",
            "for(let col=0;col<width;col++)",
        )
        probe = probe.replace(
            "if(tube){b.copy(a);continue}",
            """if(tube){
      if(col<7){
       const diameter=a.distanceTo(sample(i+7,inside));
       const cutDiameter=inside.fromBufferAttribute(cut,i).distanceTo(b.fromBufferAttribute(cut,i+7));
       values[1]=Math.max(values[1],Math.abs(diameter-cutDiameter)*1000);
      }
      b.copy(a);continue
     }""",
        )
        if "cutDiameter" not in probe or "width-1)/2" in probe:
            raise ValueError(f)
        (room / f).write_text(probe)
        subprocess.run(["node", "--check", room / f], check=True)
    for f in ("verify.cjs", "screen.cjs", "survey.cjs", "poses.cjs"):
        (room / f).write_text((base / f).read_text().replace("18964/", "18965/"))
    (room / "stage.json").write_text('{"port":18965}')
    (room / "studio.js").write_bytes(code.encode())
    print(digest(room / "studio.js"))


if __name__ == "__main__":
    if "--serve" in sys.argv:
        wasm97.DST = room
        wasm97.serve()
    else:
        stage()
