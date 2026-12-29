"""Build the live 423 study from the verified 420 room. Preserve each trial."""

import base64
import json
import shutil
import subprocess
import sys
from pathlib import Path

import stage420 as base
from stage420 import release, stage414 as stage414

HERE = Path(__file__).resolve().parent
VERSION = 423
ROOM = base.ROOM.with_name(f"cloth{VERSION}")
PORT = 19235
URL = f"http://127.0.0.1:{PORT}"
PIN = "819795d0af9522038fa1a58105bb5f3027beede65e66b45a3f0111830b790e66"
GRID = release.BASE / f"kernels{VERSION}/grid{VERSION}.wasm"
require = release.require


def replace(src, a, b):
    require(src.count(a) == 1, "Ambiguous 420 hook " + a[:90])
    return src.replace(a, b)


def rebuild():
    base.check()
    m, w = base.generate()
    require(m["inputs"]["studio.js"] == PIN, "420 player")

    def build(d):
        for k in m["inputs"]:
            if k in w:
                (d / k).write_bytes(w[k])
            else:
                shutil.copyfile(base.ROOM / k, d / k)
        (d / "control.json").write_text(json.dumps(m, indent=2))

    release.amemori_room.stage(
        ROOM,
        build,
        lambda d=ROOM: release.amemori_room.verify(
            d, False, m, base.URL, release.ENTRY
        ),
    )


def compile_grid():
    d = GRID.parent
    d.mkdir(exist_ok=True)
    source = base.GRID.with_suffix(".c").read_text()
    source = replace(source, '#include "soft420.h"', '#include "soft423.h"')
    source = replace(source, '#include "sweep419.h"', (HERE / "sweep423.h").read_text())
    source = replace(source, ' seam416();\n guide420', ' readPins423();\n seam416();\n guide420')
    source = replace(source, ' free420();', ' free420(); relaxPins423();')
    source = replace(source, '  arm(q+i,1,.013);\n }', '  arm(q+i,1,.013);\n } pin423();')
    (GRID.with_suffix(".c")).write_text(source)
    subprocess.run(
        [
            release.BASE / "zig97/ziglang/zig.exe",
            "cc",
            "-target",
            "wasm32-freestanding",
            "-nostdlib",
            "-O3",
            "-ffp-contract=off",
            "-fno-builtin",
            "-I",
            release.BASE / "kernels415",
            "-I",
            HERE,
            "-Wl,--no-entry,--export=silk419,--export=inward419,--export=waist419,--export=ptr415,--export=fit415,--export=normal415",
            "-o",
            GRID,
            GRID.with_suffix(".c"),
        ],
        check=True,
    )


def generate():
    m, w = base.generate()
    require(
        m == json.loads((ROOM / "control.json").read_bytes())
        and m["inputs"]["studio.js"] == PIN,
        "Control changed",
    )
    src = w["studio.js"].decode()
    old = base64.b64encode(base.GRID.read_bytes()).decode()
    require(src.count(old) == 3, "Grid count")
    src = src.replace(old, base64.b64encode(GRID.read_bytes()).decode())
    start = src.index("const workerSource415=") + len("const workerSource415=")
    workers, n = json.JSONDecoder().raw_decode(src[start:])
    silk = replace(workers["silk"], "mode,upright)=>", "mode,upright,centres)=>")
    silk = replace(silk, "mode.toArray(xyz,0);", """for(let f=0;f<2;f++)for(let j=0;j<4;j++)centres[f][j].toArray(xyz,3*(57+4*f+j));
  mode.toArray(xyz,0);""")
    silk = replace(silk, "axis164,torso420.y);", "axis164,torso420.y,centres);")
    # Coulomb limit from the current normal correction. Relative motion
    # includes the displacement of the contact station during this substep.
    silk = replace(silk, "function clear(x,f,i,pad){", """const slip423=new V(),motion423=new V();
 function clear(x,f,i,pad,particle,rate){""")
    silk = replace(silk,"x.copy(origin).addScaledVector(axis,t).addScaledVector(normal.normalize(),radius);","""x.copy(origin).addScaledVector(axis,t).addScaledVector(normal.normalize(),radius);
   if(particle&&rate){
    const a=joints[seg.i],b=joints[seg.i+1];
    motion423.lerpVectors(a.to,b.to,t);
    slip423.lerpVectors(a.from,b.from,t).sub(motion423).multiplyScalar(rate).add(x).sub(particle.last);
    slip423.addScaledVector(normal,-normal.dot(slip423));
    x.addScaledVector(slip423,-Math.min(.24,.28*(radius-length)/Math.max(1e-8,slip423.length())));
   }""")
    silk = replace(silk,"clear(q.x,q.f,q.i,.005);","clear(q.x,q.f,q.i,.005,q,!reset&&pass===5?1/steps:0);")
    src = replace(src, "index:kind==='waist'&&i<items.length?", "index:m===anchor||kind==='waist'&&i<items.length?")
    start = src.index("const workerSource415=") + len("const workerSource415=")
    a=silk.index(" const stitch=rest.map")
    b=silk.index(" const patches=",a)
    silk=silk[:a]+""" const point=new V(),offset=new V();
"""+silk[b:]
    a=silk.index(" const centres=patches")
    b=silk.index(" let ready=false;const finishGrid",a)
    silk=silk[:a]+Path(__file__).with_name("stitch423.js").read_text()+silk[b:]
    silk=replace(silk,"j<4;j++)centres[f][j].toArray(xyz,3*(57+4*f+j))","j<16;j++)centres[f][j].toArray(xyz,3*(57+16*f+j))")
    workers["silk"] = silk
    src = src[:start] + json.dumps(workers) + src[start + n:]
    src = replace(src, "420 · 柔袖與裙擺", f"{VERSION} · 垂袖與裙擺")
    w["studio.js"] = src.encode()
    w["verify.cjs"] = release.replace_once(w["verify.cjs"], ":19232/", f":{PORT}/")
    for k, data in w.items():
        m["inputs"][k] = release.sha256(data).hexdigest()
    return m, w


def check(live=True):
    m, _ = generate()
    require(m == json.loads((ROOM / f"{VERSION}.json").read_bytes()), "423 manifest")
    require(
        json.loads((ROOM / "stage.json").read_bytes()) == dict(port=PORT), "423 port"
    )
    release.amemori_room.verify(ROOM, live, m, URL, release.ENTRY)
    print("Verified", VERSION, URL, m["inputs"]["studio.js"], flush=True)
    return m


def stage():
    pin = ROOM / f"{VERSION}.json"
    old = json.loads((pin if pin.exists() else ROOM / "control.json").read_bytes())
    release.amemori_room.verify(ROOM, False, old, URL, release.ENTRY)
    compile_grid()
    m, w = generate()
    dest = ROOM / "trials" / m["inputs"]["studio.js"]
    dest.mkdir(exist_ok=True, parents=True)
    for file in (Path(__file__), HERE / "soft423.h", HERE / "sweep423.h", HERE / "stitch423.js", GRID, GRID.with_suffix(".c")):
        if not (dest / file.name).exists():
            shutil.copyfile(file, dest / file.name)
    for name, data in w.items():
        pending = ROOM / (name + ".pending")
        pending.write_bytes(data)
        pending.replace(ROOM / name)
    (ROOM / "stage.json").write_text(json.dumps(dict(port=PORT)))
    pin.write_text(json.dumps(m, indent=2))
    check(False)


if __name__ == "__main__":
    if sys.argv[1:] == ["--rebuild"]:
        rebuild()
    elif sys.argv[1:] == ["--stage"]:
        stage()
    elif sys.argv[1:] == ["--serve"]:
        release.amemori_room.serve(ROOM, check(False), release.ENTRY)
    else:
        check()
