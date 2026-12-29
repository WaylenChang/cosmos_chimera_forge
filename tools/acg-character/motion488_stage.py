"""Trial a common floor support in the 428 sleeve grid without editing the clips."""

import json
import sys
import base64
import subprocess
from pathlib import Path
import motion484_stage as prev
from motion430_stage import release, require, room, ENTRY, MODEL
from motion457_stage import assemble
from stage428 import GRID as GRID428

HERE = Path(__file__).resolve().parent
STAGE = prev.STAGE.with_name("motion488")
META = STAGE / "488.json"
OUT = prev.OUT.with_name("motion488")
PORT = 19300
URL = f"http://127.0.0.1:{PORT}"
GRID = OUT / "grid488.wasm"


def build():
    OUT.mkdir(exist_ok=True)
    meta = json.loads(prev.META.read_bytes())
    room.verify(prev.STAGE, False, meta, prev.URL, ENTRY)
    src = GRID428.with_suffix(".c").read_text()
    require(src.count("shoulder428();") == 1, "control")
    path = GRID.with_suffix(".c")
    path.write_text(
        src.replace("void silk419(", '#include "ground488.h"\nvoid silk419(').replace(
            "shoulder428();", "shoulder428();ground488();"
        )
    )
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
            path,
        ],
        check=True,
    )
    js = (prev.STAGE / "studio.js").read_bytes()
    old = base64.b64encode(GRID428.read_bytes())
    require(js.count(old) == 3, "grid drift")
    js = js.replace(old, base64.b64encode(GRID.read_bytes())).replace(
        "484 · 擴充動作".encode(), "488 · 袖擺地面接觸".encode()
    )
    assemble(
        prev, STAGE, OUT, META, PORT, meta, (prev.STAGE / MODEL).read_bytes(), js, []
    )
    require(release.digest(STAGE / MODEL) == meta["inputs"][MODEL], "motion drift")


if __name__ == "__main__":
    if "--serve" in sys.argv or "--live" in sys.argv:
        m = json.loads(META.read_bytes())
        room.verify(STAGE, "--live" in sys.argv, m, URL, ENTRY)
        if "--serve" in sys.argv:
            room.serve(STAGE, m, ENTRY)
        print("Verified", URL + ENTRY)
    else:
        build()
