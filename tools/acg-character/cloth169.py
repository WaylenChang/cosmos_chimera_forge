"""Accelerate cloth tension and area on the pinned 167 room."""

from cloth167 import ROOT, room as base, digest, wasm97
from pathlib import Path
import shutil
import subprocess
import sys

room = ROOT / "rain82cloth169"
here = Path(__file__).parent


def stage():
    if (
        digest(base / "studio.js")
        != "822c81ece434fe283ecf91c9876ec3f8f37d3de9b29817bd623a5b7b87781cc6"
    ):
        raise ValueError("167 drift")
    code = (base / "studio.js").read_text(encoding="utf8")

    def change(a, b):
        nonlocal code
        if code.count(a) != 1:
            raise ValueError(a)
        code = code.replace(a, b)

    import base64
    room.mkdir(exist_ok=True)
    binary = room / "weave.wasm"
    subprocess.run([
        wasm97.BASE / "zig97/ziglang/zig.exe", "cc", "-target", "wasm32-freestanding",
        "-nostdlib", "-O3", "-ffp-contract=off", "-fno-builtin",
        "-Wl,--no-entry,--export=buffer,--export=balance",
        "-o", binary, here / "weave169.c"
    ], check=True)
    js = (here / "weave169.js").read_text().replace(
        "BINARY169", base64.b64encode(binary.read_bytes()).decode()
    )
    change("function weave158(rest,faces,clear)", "function weave158(rest,faces,clear,planes162,segments,panels)")
    change("weave158(rest,draw154,clear)", "weave158(rest,draw154,clear,planes162,segments,panels)")
    change("return (balance=false)=>{", "return (balance=false,refresh=false)=>{if(refresh)upload169();")
    change("weave(true);","weave(true,k===0);")
    change(" return (balance=false,refresh=false)=>{", js + "\n return (balance=false,refresh=false)=>{")
    change("tension161();pressureStep162();soften160();contact();return", "balance169();return")
    for first, last in [
        (" const delta161=faces.map", " const terms161="),
        (" function tension161(){", " const u162="),
        (" function pressureStep162(){", " const kernel=new WebAssembly.Module"),
    ]:
        a = code.index(first)
        code = code[:a] + code[code.index(last, a):]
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
                "survey.js",
                "quick.js",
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
        (room / f).write_text((base / f).read_text().replace("18968/", "18970/"))
    (room / "stage.json").write_text('{"port":18970}')
    (room / "studio.js").write_bytes(code.encode())
    print(digest(room / "studio.js"))


if __name__ == "__main__":
    if "--serve" in sys.argv:
        wasm97.DST = room
        wasm97.serve()
    else:
        stage()
