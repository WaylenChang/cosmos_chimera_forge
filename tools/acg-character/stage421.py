"""Build the live 421 study from the verified 420 room. Preserve each trial."""

import base64
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import stage420 as base
from stage420 import release, stage414 as stage414

HERE = Path(__file__).resolve().parent
VERSION = int(os.environ.get("AMEMORI_STUDY", "421"))
if VERSION not in (421, 422):
    raise ValueError("Expected 421 or 422")
ROOM = base.ROOM.with_name(f"cloth{VERSION}")
PORT = {421: 19233, 422: 19234}[VERSION]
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
    source = replace(source, '#include "soft420.h"', '#include "soft421.h"')
    source = replace(source, ".235*loose420", ".235*(.65+.35*loose420)")
    # Let the integrated hanging load slide along the arm before bending
    # the free end. The arc and its tangent still share the cut length.
    sweep = (HERE / "sweep419.h").read_text()
    sweep = replace(sweep, "min(.25,max(-.25,.45*dot(unit(load),axis)))",
                    "min(.78,max(-.52,.94*dot(unit(load),axis)))")
    source = replace(source, '#include "sweep419.h"', sweep)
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
    # 421 changed the tether on pendants too. Keep the original integrator
    # in 422 and release only the 15-column pleats in the cloth kernel.
    if VERSION == 421:
        # Relax the return to the moving support toward the loose hem.
        start = src.index("const workerSource415=") + len("const workerSource415=")
        workers, n = json.JSONDecoder().raw_decode(src[start:])
        waist = workers["waist"]
        waist = replace(waist, ".003+.042*q.r/rows", ".003+(.042+.027*q.r/rows)*q.r/rows")
        waist = replace(waist, "q.x.addScaledVector(delta,-.012)", "q.x.addScaledVector(delta,-.007)")
        workers["waist"] = waist
        src = src[:start] + json.dumps(workers) + src[start + n:]
    src = replace(src, "420 · 柔袖與裙擺", f"{VERSION} · 垂袖與裙擺")
    w["studio.js"] = src.encode()
    w["verify.cjs"] = release.replace_once(w["verify.cjs"], ":19232/", f":{PORT}/")
    for k, data in w.items():
        m["inputs"][k] = release.sha256(data).hexdigest()
    return m, w


def check(live=True):
    m, _ = generate()
    require(m == json.loads((ROOM / f"{VERSION}.json").read_bytes()), "421 manifest")
    require(
        json.loads((ROOM / "stage.json").read_bytes()) == dict(port=PORT), "421 port"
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
    for file in (Path(__file__), HERE / "soft421.h", GRID, GRID.with_suffix(".c")):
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
