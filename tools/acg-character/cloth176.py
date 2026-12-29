"""Use the rendered triangle layout for cloth pressure."""

from cloth175 import ROOT, room as base, digest, wasm97
from pathlib import Path
import shutil
import subprocess
import sys

room = ROOT / "rain82cloth176"
here = Path(__file__).parent


def stage():
    if (
        digest(base / "studio.js")
        != "003ce2f9cc24ef26d776f2b4ff424a48a3f2e44a4ee32df8cb4e5838d1c71b52"
    ):
        raise ValueError("175 drift")
    code = (base / "studio.js").read_text(encoding="utf8")

    def change(a, b):
        nonlocal code
        if code.count(a) != 1:
            raise ValueError(a)
        code = code.replace(a, b)

    import base64
    room.mkdir(exist_ok=True)
    binary = room / "weave.wasm"
    c = (here / "weave169.c").read_text()
    start = c.index("void pressure(double rest)")
    end = c.index(" for(int i=0;i<N;i++)tmp[i]=filter",start)
    c = c[:start] + (here / "area176.c").read_text() + "\n" + c[end:]
    source = room / "weave.c"
    source.write_text(c)
    subprocess.run([
        wasm97.BASE / "zig97/ziglang/zig.exe", "cc", "-target", "wasm32-freestanding",
        "-nostdlib", "-O3", "-ffp-contract=off", "-fno-builtin",
        "-Wl,--no-entry,--export=buffer,--export=balance,--export=area176",
        "-o", binary, source
    ], check=True)
    start = code.index(" const u162=new V()")
    end = code.index(" const api=new WebAssembly.Instance(kernel)",start)
    change(code[start:end], ' const kernel=new WebAssembly.Module(Uint8Array.from(atob("' +
           base64.b64encode(binary.read_bytes()).decode() + '"),c=>c.charCodeAt(0)));\n')
    change("buf[arm+14]=areas162[f];",
           "for(let i=0;i<count;i++)rest[f][i].toArray(buf,i*3);\n  buf[arm+14]=api.area176(f);")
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
        (room / f).write_text((base / f).read_text().replace("18976/", "18977/"))
    (room / "stage.json").write_text('{"port":18977}')
    (room / "studio.js").write_bytes(code.encode())
    print(digest(room / "studio.js"))


if __name__ == "__main__":
    if "--serve" in sys.argv:
        wasm97.DST = room
        wasm97.serve()
    else:
        stage()
