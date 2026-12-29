"""Length-conserving local redistribution."""

from cloth179 import ROOT, room as base, digest, wasm97
from pathlib import Path
import shutil
import subprocess
import sys

room = ROOT / "rain82cloth180"
here = Path(__file__).parent


def stage():
    if (
        digest(base / "studio.js")
        != "44bee62eda05e6c0b168e0c9e5c3b933d874a3108d4aacee95d6dfd28a1a2dc1"
    ):
        raise ValueError("179 drift")
    code = (base / "studio.js").read_text(encoding="utf8")

    def change(a, b):
        nonlocal code
        if code.count(a) != 1:
            raise ValueError(a)
        code = code.replace(a, b)

    import base64
    room.mkdir(exist_ok=True)
    binary = room / "weave.wasm"
    if digest(base/"weave.c") != "6fb2dd7597a459b5b20f5975333deea11a32ce0cc5cb54d281949a4b85402435":
        raise ValueError("179 kernel drift")
    c=(base/"weave.c").read_text()
    start = c.index(" double c=clamp(old+")
    end = c.index("}\nvoid redistribute179", start)
    c = c[:start] + (here / "slide180.c").read_text() + c[end:]
    source = room / "weave.c"
    source.write_text(c)
    subprocess.run([
        wasm97.BASE / "zig97/ziglang/zig.exe", "cc", "-target", "wasm32-freestanding",
        "-nostdlib", "-O3", "-ffp-contract=off", "-fno-builtin",
        "-Wl,--no-entry,--export=buffer,--export=balance,--export=area176,--export=pattern177,--export=modes177,--export=spread177,--export=redistribute179",
        "-o", binary, source
    ], check=True)
    start = code.index(" const kernel=new WebAssembly.Module(Uint8Array.from(atob(")
    end = code.index(" const api=new WebAssembly.Instance(kernel)",start)
    change(code[start:end], ' const kernel=new WebAssembly.Module(Uint8Array.from(atob("' +
           base64.b64encode(binary.read_bytes()).decode() + '"),c=>c.charCodeAt(0)));\n')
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
        (room / f).write_text((base / f).read_text().replace("18980/", "18981/"))
    (room / "stage.json").write_text('{"port":18981}')
    (room / "studio.js").write_bytes(code.encode())
    print(digest(room / "studio.js"))


if __name__ == "__main__":
    if "--serve" in sys.argv:
        wasm97.DST = room
        wasm97.serve()
    else:
        stage()
