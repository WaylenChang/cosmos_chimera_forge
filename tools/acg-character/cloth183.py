"""Length-conserving local redistribution."""

from cloth181 import ROOT, room as base, digest, wasm97
from pathlib import Path
import shutil
import subprocess
import sys

room = ROOT / "rain82cloth183"
here = Path(__file__).parent


def stage():
    if (
        digest(base / "studio.js")
        != "0ccd0d7a87b01985a224f613dc2ec1f949e5aac4a79d868fce6a3cc50e33c31f"
    ):
        raise ValueError("181 drift")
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
        raise ValueError("181 kernel drift")
    c=(base/"weave.c").read_text()
    c += "\n" + (here/"coupled182.c").read_text()
    marker = "contact182[i]=normalized(sub(clear(p[i],i),p[i]));"
    assert c.count(marker)==1
    c = c.replace(marker, """// A near-zero correction has no reliable direction.
   V correction=sub(clear(p[i],i),p[i]);
   double distance=length(correction);
   contact182[i]=scale(correction,1/__builtin_sqrt(distance*distance+2.5e-7));""")
    change("balance==='area'?", "balance==='coupled'?api.coupled182:balance==='area'?")
    change("transport181();support172();", "transport181();weave('coupled');support172();")
    change("return (hinge=false)=>", "return (hinge=false,selection=null)=>")
    change("   const end=40*W+c;\n   for(const [f,face] of faces.entries())", "   if(selection&&!selection[c])continue;\n   const end=40*W+c;\n   for(const [f,face] of faces.entries())")
    change(" function slit166(){", (here/"strip183.js").read_text()+" function slit166(){")
    change("weave('transfer');", "strip183();weave('transfer');")
    source = room / "weave.c"
    source.write_text(c)
    subprocess.run([
        wasm97.BASE / "zig97/ziglang/zig.exe", "cc", "-target", "wasm32-freestanding",
        "-nostdlib", "-O3", "-ffp-contract=off", "-fno-builtin",
        "-Wl,--no-entry,--export=buffer,--export=balance,--export=area176,--export=pattern177,--export=modes177,--export=spread177,--export=redistribute179,--export=coupled182",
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
        (room / f).write_text((base / f).read_text().replace("18982/", "18984/"))
    (room / "stage.json").write_text('{"port":18984}')
    (room / "studio.js").write_bytes(code.encode())
    print(digest(room / "studio.js"))


if __name__ == "__main__":
    if "--serve" in sys.argv:
        wasm97.DST = room
        wasm97.serve()
    else:
        stage()
