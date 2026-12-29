"""Trace the same sleeve material from the coarse solve through contact."""

import sys
import subprocess
import shutil
from cloth162 import room as base, here, ROOT, digest, wasm97

room = ROOT / "rain82cloth163"


def stage():
    if (
        digest(base / "studio.js")
        != "da7f95c164fef196b47a759804eb8a5fffb859987e3219999b651decf13ca815"
    ):
        raise ValueError("162 drift")
    code = (base / "studio.js").read_text(encoding="utf8")

    def change(a, b):
        nonlocal code
        if code.count(a) != 1:
            raise ValueError(a)
        code = code.replace(a, b)

    change(
        " function advance(dt){",
        """ function trace163(stage,grid=draw154){
  if(!window.trace163)return;
  const group=window.trace163[side]??={};
  group[stage]=grid.map(face=>[Array.from({length:41},(_,r)=>face[r*57+56].toArray()),face.slice(-57).map(p=>p.toArray())]);
 }
 function advance(dt){""",
    )
    change(
        "surface154();wrap161();routed162=true;weave();paths();",
        'surface154();trace163("particles",raw154);trace163("surface");wrap161();trace163("wrapped");routed162=true;weave();paths();trace163("woven");',
    )
    change("if(k%3===2)paths()}", 'if(k%3===2)paths()}trace163("final");')
    change(
        " function trace163(",
        (here / "hinge163.js").read_text() + " function trace163(",
    )
    change(
        "weave(true);if(k%3===2)paths()",
        "turn163(draw154,.20);weave(true);if(k%3===2)paths()",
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
        (room / f).write_text((base / f).read_text().replace("18963/", "18964/"))
    survey = (base / "survey.js").read_text()
    survey = survey.replace(
        "window.fitFrame(v,t);",
        "const started=performance.now();window.fitFrame(v,t);const fitMs=performance.now()-started;",
    ).replace("rows.push({t,hits,", "rows.push({t,fitMs,hits,")
    if survey.count("fitMs") != 2:
        raise ValueError("Timing probe drift")
    (room / "survey.js").write_text(survey)
    subprocess.run(["node", "--check", room / "survey.js"], check=True)
    probe = (base / "mineHold.js").read_text()
    probe = (
        probe[: probe.index("  const points=panels.map")]
        + """  results.push(window.trace163);
 }
 return {summary:n,results};
})()"""
    )
    (room / "quick.js").write_text(
        probe.replace("  window.freeze=j>0;", "  window.trace163={};window.freeze=j>0;")
    )
    (room / "stage.json").write_text('{"port":18964}')
    (room / "studio.js").write_bytes(code.encode())
    print(digest(room / "studio.js"))


if __name__ == "__main__":
    if "--serve" in sys.argv:
        wasm97.DST = room
        wasm97.serve()
    else:
        stage()
