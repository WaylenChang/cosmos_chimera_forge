"""Build a local Amemori trial against the unchanged mounted 427 player."""

import base64
import json
import shutil
import subprocess
import sys
from pathlib import Path
import stage427 as base
from stage427 import release, require, replace

HERE = Path(__file__).resolve().parent
ROOM = base.ROOM.with_name("cloth428")
PORT = 19240
URL = f"http://127.0.0.1:{PORT}"
PIN = "d0eb367ab73455aae04f25a2bbe261b0819abcba4958e389e72a6c6b7f62cdd4"
GRID = release.BASE / "kernels428/grid428.wasm"
MANIFEST = ROOM / "428.json"


def rebuild():
    control = base.check()
    require(control["inputs"]["studio.js"] == PIN, "Unexpected 427")

    def build(d):
        for name in control["inputs"]:
            shutil.copyfile(base.ROOM / name, d / name)
        (d / "control.json").write_text(json.dumps(control, indent=2))

    release.amemori_room.stage(
        ROOM,
        build,
        lambda d=ROOM: release.amemori_room.verify(
            d, False, control, URL, release.ENTRY
        ),
    )


def compile_grid():
    GRID.parent.mkdir(exist_ok=True)
    src = replace(base.GRID.with_suffix(".c").read_text(),
        '#include "drape427.h"', '#include "drape427.h"\n#include "shoulder428.h"')
    src = replace(src, "opening427((V){ax,ay,az});contact419();",
                  "opening427((V){ax,ay,az});contact419();shoulder428();")
    c = GRID.with_suffix(".c")
    c.write_text(src)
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
            c,
        ],
        check=True,
    )


def generate():
    m, w = base.generate()
    require(
        m == json.loads((ROOM / "control.json").read_bytes())
        and m["inputs"]["studio.js"] == PIN,
        "427 changed",
    )
    src = w["studio.js"]
    old = base64.b64encode(base.GRID.read_bytes())
    require(src.count(old) == 3, "Grid count")
    src = src.replace(old, base64.b64encode(GRID.read_bytes()))
    src = src.decode()

    src = replace(src, "427 · 連續袖口與走跑銜接", "428 · 肩袖貼合")
    w["studio.js"] = replace(src, "試衣 427", "試衣 428").encode()
    w["verify.cjs"] = release.replace_once(w["verify.cjs"], ":19239/", f":{PORT}/")
    for name, data in w.items():
        m["inputs"][name] = release.sha256(data).hexdigest()
    return m, w


def check(live=True):
    m, _ = generate()
    require(m == json.loads(MANIFEST.read_bytes()), "428 manifest")
    require(
        json.loads((ROOM / "stage.json").read_bytes()) == dict(port=PORT), "428 port"
    )
    release.amemori_room.verify(ROOM, live, m, URL, release.ENTRY)
    print("Verified 428", URL, m["inputs"]["studio.js"], flush=True)
    return m


def stage():
    old = json.loads(
        (MANIFEST if MANIFEST.exists() else ROOM / "control.json").read_bytes()
    )
    release.amemori_room.verify(ROOM, False, old, URL, release.ENTRY)
    compile_grid()
    m, w = generate()
    dest = ROOM / "trials" / m["inputs"]["studio.js"]
    dest.mkdir(exist_ok=True, parents=True)
    for file in (
        Path(__file__),
        HERE / "shoulder428.h",
        GRID,
        GRID.with_suffix(".c"),
    ):
        if not (dest / file.name).exists():
            shutil.copyfile(file, dest / file.name)
    for name, data in w.items():
        pending = ROOM / (name + ".pending")
        pending.write_bytes(data)
        pending.replace(ROOM / name)
    (ROOM / "stage.json").write_text(json.dumps(dict(port=PORT)))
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
