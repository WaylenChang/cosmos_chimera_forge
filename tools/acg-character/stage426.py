"""Build an isolated 426 room from the exact 425 player and its live grid."""
from pathlib import Path
import base64
import json
import shutil
import subprocess
import sys

import stage425 as base
from stage425 import release, require, replace

HERE = Path(__file__).resolve().parent
ROOM = base.ROOM.with_name("cloth426")
PORT = 19238
URL = f"http://127.0.0.1:{PORT}"
PIN = "b2f868e15ba80a5ad341c9ab5b452e1e1229f71d3a7a2fee26ef71108ec97715"
GRID = release.BASE / "kernels426/grid426.wasm"
MANIFEST = ROOM / "426.json"


def rebuild():
    m = base.check()
    require(m["inputs"]["studio.js"] == PIN, "Unexpected 425")
    def build(d):
        for name in m["inputs"]:
            shutil.copyfile(base.ROOM / name, d / name)
        (d / "control.json").write_text(json.dumps(m, indent=2))
    release.amemori_room.stage(ROOM, build, lambda d=ROOM:
        release.amemori_room.verify(d, False, m, URL, release.ENTRY))


def compile_grid():
    GRID.parent.mkdir(exist_ok=True)
    archive = base.ROOM / "trials" / PIN
    for source in (base.GRID, base.GRID.with_suffix(".c"), HERE/"drape424.h", HERE/"soft423.h", HERE/"drape425.h"):
        require(source.read_bytes() == (archive/source.name).read_bytes(), source.name)
    src = replace(base.GRID.with_suffix(".c").read_text(), '"drape425.h"', '"drape426.h"')
    anchor = "resolve425();resolve425();attach424();contact419();}"
    src = replace(src, anchor, anchor + "\n finish426();contact419();")
    c = GRID.with_suffix(".c")
    c.write_text(src)
    subprocess.run([release.BASE / "zig97/ziglang/zig.exe", "cc", "-target",
        "wasm32-freestanding", "-nostdlib", "-O3", "-ffp-contract=off", "-fno-builtin",
        "-I", release.BASE / "kernels415", "-I", HERE,
        "-Wl,--no-entry,--export=silk419,--export=inward419,--export=waist419,--export=ptr415,--export=fit415,--export=normal415",
        "-o", GRID, c], check=True)


def generate():
    m, w = base.generate()
    require(m == json.loads((ROOM / "control.json").read_bytes())
            and m["inputs"]["studio.js"] == PIN, "425 changed")
    src = w["studio.js"]
    old = base64.b64encode(base.GRID.read_bytes())
    require(src.count(old) == 3, "Grid count")
    src = src.replace(old, base64.b64encode(GRID.read_bytes()))
    w["studio.js"] = release.replace_once(src, "425 · 垂袖與裙擺", "426 · 垂袖與裙擺")
    w["verify.cjs"] = release.replace_once(w["verify.cjs"], ":19237/", f":{PORT}/")
    for name, data in w.items():
        m["inputs"][name] = release.sha256(data).hexdigest()
    return m, w


def check(live=True):
    m, _ = generate()
    require(m == json.loads(MANIFEST.read_bytes()), "426 manifest")
    require(json.loads((ROOM / "stage.json").read_bytes()) == dict(port=PORT), "426 port")
    release.amemori_room.verify(ROOM, live, m, URL, release.ENTRY)
    print("Verified 426", URL, m["inputs"]["studio.js"], flush=True)
    return m


def stage():
    old = json.loads((MANIFEST if MANIFEST.exists() else ROOM / "control.json").read_bytes())
    release.amemori_room.verify(ROOM, False, old, URL, release.ENTRY)
    compile_grid()
    m, w = generate()
    dest = ROOM / "trials" / m["inputs"]["studio.js"]
    dest.mkdir(exist_ok=True, parents=True)
    for file in (Path(__file__), HERE/"drape426.h", HERE/"drape425.h", HERE/"drape424.h", HERE/"soft423.h", GRID, GRID.with_suffix(".c")):
        if not (dest / file.name).exists():
            shutil.copyfile(file, dest / file.name)
    for name, data in w.items():
        pending = ROOM / (name + ".pending")
        pending.write_bytes(data)
        pending.replace(ROOM / name)
    (ROOM/"stage.json").write_text(json.dumps(dict(port=PORT)))
    MANIFEST.write_text(json.dumps(m, indent=2))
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
