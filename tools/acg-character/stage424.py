"""Build the live 424 study from the verified 423 room. Preserve each trial."""

import base64
import json
import shutil
import subprocess
import sys
from pathlib import Path

import stage423 as base
from stage423 import release, stage414 as stage414

HERE = Path(__file__).resolve().parent
VERSION = 424
ROOM = base.ROOM.with_name(f"cloth{VERSION}")
PORT = 19236
URL = f"http://127.0.0.1:{PORT}"
PIN = "c4bfafe9edb051dbd86dc345fff118e9d8fca20c7c35c38d3e50381b7106f590"
GRID = release.BASE / f"kernels{VERSION}/grid{VERSION}.wasm"
require = release.require


def replace(src, a, b):
    require(src.count(a) == 1, "Ambiguous 423 hook " + a[:90])
    return src.replace(a, b)


def rebuild():
    if (ROOM / f"{VERSION}.json").exists():
        return check(False)
    base.check()
    m, w = base.generate()
    require(m["inputs"]["studio.js"] == PIN, "423 player")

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
    # Keep the 423 shoulder samples and the full arm and lining passes.
    start = source.index("static void relaxPins423")
    end = source.index("static V filtered", start)
    source = source[:start] + '#include "drape424.h"\n' + source[end:]
    source = replace(source, "free420(); relaxPins423();", "free424(); attach424();")
    source = replace(source, "  contact419();", "  attach424();  contact419();")
    source = replace(
        source,
        "{balance419();contact419();}",
        "{balance419();attach424();contact419();}",
    )
    source = replace(
        source, "  arm(q+i,0,.013);", "  if(nearArm424(q[i],0))arm(q+i,0,.013);"
    )
    source = replace(
        source, "  arm(q+i,1,.013);", "  if(nearArm424(q[i],1))arm(q+i,1,.013);"
    )
    source = replace(source, " readPins423();", " readPins423(); bounds424();")
    source = replace(source, "pleat420(q[i]", "pleat424(q[i]")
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
    src = replace(src, "423 · 垂袖與裙擺", f"{VERSION} · 垂袖與裙擺")
    w["studio.js"] = src.encode()
    w["verify.cjs"] = release.replace_once(w["verify.cjs"], ":19235/", f":{PORT}/")
    for k, data in w.items():
        m["inputs"][k] = release.sha256(data).hexdigest()
    return m, w


def check(live=True):
    m, _ = generate()
    require(m == json.loads((ROOM / f"{VERSION}.json").read_bytes()), "424 manifest")
    require(
        json.loads((ROOM / "stage.json").read_bytes()) == dict(port=PORT), "424 port"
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
    for file in (
        Path(__file__),
        HERE / "drape424.h",
        HERE / "soft423.h",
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
