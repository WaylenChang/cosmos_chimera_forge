"""Length-conserving local redistribution."""

from cloth178 import ROOT, room as base, digest, wasm97
from pathlib import Path
import shutil
import subprocess
import sys

room = ROOT / "rain82cloth179"
here = Path(__file__).parent


def stage():
    if (
        digest(base / "studio.js")
        != "f2b0c65d2dfc61ba749148097a2aa48828dd3eb8fd2a789759a2ca8d2e4f10ab"
    ):
        raise ValueError("178 drift")
    code = (base / "studio.js").read_text(encoding="utf8")

    def change(a, b):
        nonlocal code
        if code.count(a) != 1:
            raise ValueError(a)
        code = code.replace(a, b)

    import base64
    room.mkdir(exist_ok=True)
    binary = room / "weave.wasm"
    if digest(base/"weave.c") != "7699d5e6d7c690f82eb42efd5d96fa3e71d395db6784a7f860fc86459ee5b775":
        raise ValueError("178 kernel drift")
    c=(base/"weave.c").read_text()
    c=c.replace("void pattern177(int panel){",(here/"transfer179.c").read_text()+"\nvoid pattern177(int panel){")
    c=c.replace("data.area=area176(panel);","data.area=area176(panel);init179(panel);")
    change("balance==='area'?api.spread177:api.balance","balance==='area'?api.spread177:balance==='transfer'?api.redistribute179:api.balance")
    change('support172();trace163("final");', """weave('transfer');support172();trace163("final");""")
    last = code.index(" function normals172()")
    end = code.rindex("\n }",code.index(" function wall173("),last)
    code = code[:end] + "\n" + (here/"angle179.js").read_text() + code[end:]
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
        (room / f).write_text((base / f).read_text().replace("18979/", "18980/"))
    (room / "stage.json").write_text('{"port":18980}')
    (room / "studio.js").write_bytes(code.encode())
    print(digest(room / "studio.js"))


if __name__ == "__main__":
    if "--serve" in sys.argv:
        wasm97.DST = room
        wasm97.serve()
    else:
        stage()
