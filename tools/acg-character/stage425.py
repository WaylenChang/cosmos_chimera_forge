"""Build an isolated 425 room from the exact 424 player and its live grid."""
from pathlib import Path
import base64
import json
import shutil
import subprocess
import sys

import stage424 as base
from stage424 import release, require, replace

HERE = Path(__file__).resolve().parent
ROOM = base.ROOM.with_name("cloth425")
PORT = 19237
URL = f"http://127.0.0.1:{PORT}"
PIN = "d303a1a4e9cac7dfa39680c2f8caa333bf4f533213fec725c191b8873654a129"
GRID = release.BASE / "kernels425/grid425.wasm"
MANIFEST = ROOM / "425.json"


def rebuild():
    m = base.check()
    require(m["inputs"]["studio.js"] == PIN, "Unexpected 424")
    def build(d):
        for name in m["inputs"]:
            shutil.copyfile(base.ROOM / name, d / name)
        (d / "control.json").write_text(json.dumps(m, indent=2))
    release.amemori_room.stage(ROOM, build, lambda d=ROOM:
        release.amemori_room.verify(d, False, m, URL, release.ENTRY))


def compile_grid():
    GRID.parent.mkdir(exist_ok=True)
    archive = base.ROOM / "trials" / PIN
    for source in (base.GRID, base.GRID.with_suffix(".c"), HERE/"soft423.h", HERE/"drape424.h"):
        require(source.read_bytes() == (archive/source.name).read_bytes(), source.name)
    src = replace(base.GRID.with_suffix(".c").read_text(), '"drape424.h"', '"drape425.h"')
    src = replace(src, "free424();", "free425();")
    src = replace(src, "{balance419();attach424();", "{balance419();resolve425();resolve425();attach424();")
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
            and m["inputs"]["studio.js"] == PIN, "424 changed")
    src = w["studio.js"]
    old = base64.b64encode(base.GRID.read_bytes())
    require(src.count(old) == 3, "Grid count")
    src = src.replace(old, base64.b64encode(GRID.read_bytes()))
    w["studio.js"] = release.replace_once(src, "424 · 垂袖與裙擺", "425 · 垂袖與裙擺")
    w["verify.cjs"] = release.replace_once(w["verify.cjs"], ":19236/", f":{PORT}/")
    for name, data in w.items():
        m["inputs"][name] = release.sha256(data).hexdigest()
    return m, w


def check(live=True):
    m, _ = generate()
    require(m == json.loads(MANIFEST.read_bytes()), "425 manifest")
    require(json.loads((ROOM / "stage.json").read_bytes()) == dict(port=PORT), "425 port")
    release.amemori_room.verify(ROOM, live, m, URL, release.ENTRY)
    print("Verified 425", URL, m["inputs"]["studio.js"], flush=True)
    return m


def stage():
    old = json.loads((MANIFEST if MANIFEST.exists() else ROOM / "control.json").read_bytes())
    release.amemori_room.verify(ROOM, False, old, URL, release.ENTRY)
    compile_grid()
    m, w = generate()
    dest = ROOM / "trials" / m["inputs"]["studio.js"]
    dest.mkdir(exist_ok=True, parents=True)
    for file in (Path(__file__), HERE/"drape425.h", HERE/"drape424.h", HERE/"soft423.h", GRID, GRID.with_suffix(".c")):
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
