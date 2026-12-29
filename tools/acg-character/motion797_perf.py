"""Retain the 428 grid, double precision, contact order, cut and iteration counts."""

from pathlib import Path
import base64
import json
import subprocess
from motion794_stage import once, dumps
from motion797_travel import ROOT

FITTING = ROOT.parent / "astraArt18/fitting"
HERE = Path(__file__).parent
KERNEL = FITTING / "kernels428/grid428.wasm"
OUTPUT = ROOT / "grid797.wasm"


def compile_grid():
    # Vectorise only independent lanes. No reassociation, approximate division or contraction.
    subprocess.run(
        [
            FITTING / "zig97/ziglang/zig.exe",
            "cc",
            "-target",
            "wasm32-freestanding",
            "-nostdlib",
            "-O3",
            "-msimd128",
            "-ffp-contract=off",
            "-fno-builtin",
            "-I",
            FITTING / "kernels415",
            "-I",
            HERE,
            "-Wl,--no-entry,--export=silk419,--export=inward419,--export=waist419,--export=ptr415,--export=fit415,--export=normal415",
            "-o",
            OUTPUT,
            KERNEL.with_suffix(".c"),
        ],
        check=True,
    )


def optimize(js):
    old, new = [base64.b64encode(f.read_bytes()).decode() for f in (KERNEL, OUTPUT)]
    assert js.count(old) == 3
    js = js.replace(old, new)
    i = js.index("const workerSource415=") + len("const workerSource415=")
    workers, j = json.JSONDecoder().raw_decode(js, i)
    for k, w in workers.items():
        w = once(
            w,
            "const paths299=new WeakMap();",
            "const paths299=new WeakMap(),rest797=new WeakMap();",
        )
        w = once(
            w,
            "const rest=width?p.array.slice():null;",
            """let rest=null;
  if(width){
   rest=rest797.get(p);
   if(!rest||rest.length!==p.array.length){rest=new Float32Array(p.array.length);rest797.set(p,rest)}
   rest.set(p.array);
  }""",
        )
        workers[k] = w
    js = js[:i] + dumps(workers) + js[j:]
    js = once(
        js,
        "lower=press56.start415(dt);\n  sleeves=sleeveFinishes.map(start=>start(dt)).filter(Boolean);",
        "sleeves=sleeveFinishes.map(start=>start(dt)).filter(Boolean);\n  lower=press56.start415(dt);",
    )
    # Avoid repeated DOM invalidation for an unchanged action. Keep the original message at every switch.
    import re

    js = re.sub(
        r"if\(v===views\[0\]\)message.textContent=(props[0-9]+.labels\[key\]);",
        r"if(v===views[0]&&message.textContent!==\1)message.textContent=\1;",
        js,
    )
    return js


if __name__ == "__main__":
    compile_grid()
    print(len(optimize((ROOT / "baseline/studio.js").read_text("utf8"))))
