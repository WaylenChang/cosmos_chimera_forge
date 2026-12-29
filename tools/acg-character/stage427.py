"""Build a local Amemori trial against the unchanged mounted 426 player."""

import base64
import json
import shutil
import subprocess
import sys
from pathlib import Path
import stage426 as base
from stage426 import release, require, replace

HERE = Path(__file__).resolve().parent
ROOM = base.ROOM.with_name("cloth427")
PORT = 19239
URL = f"http://127.0.0.1:{PORT}"
PIN = "ad55fc888f63de438a1dc6df45911ef35f05773efba3d1af3af1b2a5e800bd8f"
GRID = release.BASE / "kernels427/grid427.wasm"
MANIFEST = ROOM / "427.json"


def rebuild():
    control = base.check()
    require(control["inputs"]["studio.js"] == PIN, "Unexpected 426")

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
    archive = base.ROOM / "trials" / PIN
    for source in (
        base.GRID,
        base.GRID.with_suffix(".c"),
        HERE / "drape424.h",
        HERE / "soft423.h",
        HERE / "drape425.h",
        HERE / "drape426.h",
    ):
        require(
            source.read_bytes() == (archive / source.name).read_bytes(), source.name
        )
    src = replace(
        base.GRID.with_suffix(".c").read_text(), '"drape426.h"', '"drape427.h"'
    )
    src = replace(
        src,
        "finish426();contact419();",
        "finish426();opening427((V){ax,ay,az});contact419();",
    )
    src = replace(
        src,
        "if(dot(d,d)<=1e-20)__builtin_trap();",
        "if(dot(d,d)<=1e-20)d=lining427(p,other,i);",
    )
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
        "426 changed",
    )
    src = w["studio.js"]
    old = base64.b64encode(base.GRID.read_bytes())
    require(src.count(old) == 3, "Grid count")
    src = src.replace(old, base64.b64encode(GRID.read_bytes()))
    src = src.decode()

    def script(name):
        return (HERE / name).read_text(encoding="utf8")

    a = src.index("  // The two original closed silk panels")
    b = src.index("  // Bind each printed motif", a)
    src = src[:a] + script("edge427.js") + src[b:]
    src = replace(src, "normals94(q.geo);q.idleLip(axis);", "normals94(q.geo);")
    a = src.index("  // Extrude the facing from the same edge")
    b = src.index("  // Meet at the crown", a)
    src = src[:a] + src[b:]
    src = replace(
        src, " function sample(v,t){", script("gait427.js") + "\n function sample(v,t){"
    )
    src = replace(
        src,
        "  v.mixer.setTime(clipTime(v,t));",
        "  if(!sampleStride427(v,t))v.mixer.setTime(clipTime(v,t));",
    )
    src = replace(
        src,
        "if(v.clip?.name==='chr_run'&&role!=='roen'&&!v.hold){",
        "const runWeight=v.gait427?.weight??+(v.clip?.name==='chr_run');\n  if(runWeight&&role!=='roen'&&!v.hold){",
    )
    src = replace(src, "const turn=-(excess-.40", "const turn=-runWeight*(excess-.40")
    src = replace(
        src,
        "if(!(dt>=0&&dt<=.16)||!s.point||state.clip!==view.clip){",
        "if(!(dt>=0&&dt<=.16)||!s.point||(!view.gait427&&state.clip!==view.clip)){",
    )
    src = replace(
        src,
        "state.clip===view.clip&&dt>=0&&dt<=.16?dt:-1;",
        "(view.gait427||state.clip===view.clip)&&dt>=0&&dt<=.16?dt:-1;",
    )
    src = replace(src, "426 · 垂袖與裙擺", "427 · 連續袖口與走跑銜接")
    w["studio.js"] = replace(
        src,
        "?'Release 326':'本機試衣 · rain82silk92'",
        "?'試衣 427':'本機試衣 · rain82silk92'",
    ).encode()
    w["verify.cjs"] = release.replace_once(w["verify.cjs"], ":19238/", f":{PORT}/")
    for name, data in w.items():
        m["inputs"][name] = release.sha256(data).hexdigest()
    return m, w


def check(live=True):
    m, _ = generate()
    require(m == json.loads(MANIFEST.read_bytes()), "427 manifest")
    require(
        json.loads((ROOM / "stage.json").read_bytes()) == dict(port=PORT), "427 port"
    )
    release.amemori_room.verify(ROOM, live, m, URL, release.ENTRY)
    print("Verified 427", URL, m["inputs"]["studio.js"], flush=True)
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
        HERE / "edge427.js",
        HERE / "gait427.js",
        HERE / "drape427.h",
        HERE / "drape426.h",
        HERE / "drape425.h",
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
