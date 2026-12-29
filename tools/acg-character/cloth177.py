"""Project residual panel strain after elbow clearance."""

from cloth176 import ROOT, room as base, digest, wasm97
from pathlib import Path
import shutil
import subprocess
import sys

room = ROOT / "rain82cloth177"
here = Path(__file__).parent


def stage():
    if (
        digest(base / "studio.js")
        != "b1b1628767ed2aa08b68c3e1bf0bdacae3c1e2a8f57ed881f9335ca2368383a9"
    ):
        raise ValueError("176 drift")
    code = (base / "studio.js").read_text(encoding="utf8")

    def change(a, b):
        nonlocal code
        if code.count(a) != 1:
            raise ValueError(a)
        code = code.replace(a, b)

    import base64
    room.mkdir(exist_ok=True)
    binary = room / "weave.wasm"
    if digest(base/"weave.c") != "9bbebcffb76bdf0efb40d4aa7c63fd40807fe40d49adabb8a35e93725830a16c":
        raise ValueError("176 kernel drift")
    c=(base/"weave.c").read_text()+"\n"+(here/"spread177.c").read_text()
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
    change(" const solve169=faces.map", """ const modes177=new Float64Array(api.memory.buffer,api.modes177(),4*H);
 for(let m=0;m<4;m++)for(let r=0;r<H;r++)
  modes177[m*H+r]=Math.sin((m+1)*Math.PI*r/40)*smooth26(11,20,r);
 const solve169=faces.map""")
    change("buf[arm+14]=api.area176(f);","api.pattern177(f);")
    change("function balance169(){","function balance169(solve=api.balance){")
    change("  api.balance();","  solve();")
    change("  if(balance){balance169();return}", "  if(balance){balance169(balance==='area'?api.spread177:api.balance);return}")
    change("compression170();paths(true)","compression170();weave('area');paths(true)")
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
        (room / f).write_text((base / f).read_text().replace("18977/", "18978/"))
    (room / "stage.json").write_text('{"port":18978}')
    (room / "studio.js").write_bytes(code.encode())
    print(digest(room / "studio.js"))


if __name__ == "__main__":
    if "--serve" in sys.argv:
        wasm97.DST = room
        wasm97.serve()
    else:
        stage()
