"""Local corotated triangle constraints after contact."""

from cloth177 import ROOT, room as base, digest, wasm97
from pathlib import Path
import shutil
import subprocess
import sys

room = ROOT / "rain82cloth178"
here = Path(__file__).parent


def stage():
    if (
        digest(base / "studio.js")
        != "85978cc9fe12bc0a073e8bee5784fdee30c7542e3ce96e69a62bf2745d2ae83e"
    ):
        raise ValueError("177 drift")
    code = (base / "studio.js").read_text(encoding="utf8")

    def change(a, b):
        nonlocal code
        if code.count(a) != 1:
            raise ValueError(a)
        code = code.replace(a, b)

    import base64
    room.mkdir(exist_ok=True)
    binary = room / "weave.wasm"
    if digest(base/"weave.c") != "fbcc8af113707b45eaf7ef4f2b6c69648a35332687e818819a83ad7a3210b5f0":
        raise ValueError("177 kernel drift")
    c=(base/"weave.c").read_text()
    c=c.replace("void pattern177(int panel){",(here/"shape178.c").read_text()+"\nvoid pattern177(int panel){")
    c=c.replace("data.area=area176(panel);","data.area=area176(panel);relax178(1);")
    c=c.replace("project177(0);","project177(0);relax178(0);").replace("project177(1);","project177(1);relax178(0);")
    source = room / "weave.c"
    source.write_text(c)
    subprocess.run([
        wasm97.BASE / "zig97/ziglang/zig.exe", "cc", "-target", "wasm32-freestanding",
        "-nostdlib", "-O3", "-ffp-contract=off", "-fno-builtin",
        "-Wl,--no-entry,--export=buffer,--export=balance,--export=area176,--export=pattern177,--export=modes177,--export=spread177",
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
        (room / f).write_text((base / f).read_text().replace("18978/", "18979/"))
    (room / "stage.json").write_text('{"port":18979}')
    (room / "studio.js").write_bytes(code.encode())
    print(digest(room / "studio.js"))


if __name__ == "__main__":
    if "--serve" in sys.argv:
        wasm97.DST = room
        wasm97.serve()
    else:
        stage()
