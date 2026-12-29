"""Reduce repeated sleeve math on 800 without modifying its integration or contact model."""

import base64
import json
import subprocess
from pathlib import Path
from motion801_base import HOME, CONTROL, OLD
from motion794_stage import once, dumps

HERE = Path(__file__).resolve().parent
FITTING = OLD.parent / "astraArt18/fitting"
WORK = HOME / "kernel"
BIN = WORK / "grid801.wasm"


def compile_grid():
    WORK.mkdir(exist_ok=True)
    # Copy only the modified sources. Compile all other headers from the same 428 input tree.
    src = (FITTING / "kernels428/grid428.c").read_text("utf8")
    src = once(src, '#include "grid416.c"', (HERE / "grid416.c").read_text("utf8"))
    grid = (HERE / "grid415.c").read_text("utf8")
    grid = once(
        grid,
        "static void arm(V *x,int k,double pad){",
        """static V shaft801[2];
static double lengthSq801[2];
static inline __attribute__((always_inline)) void arm(V *x,int k,double pad){""",
    )
    grid = once(
        grid,
        """ V d=sub(joints[k+1],joints[k]),p=sub(*x,joints[k]);
 double t=min(1,max(0,dot(p,d)/max(1e-9,dot(d,d))));""",
        """ V d=shaft801[k],p=sub(*x,joints[k]);
 double t=min(1,max(0,dot(p,d)/lengthSq801[k]));""",
    )
    src = once(src, '#include "grid415.c"', grid)
    src = once(
        src,
        "readPins423(); bounds424();",
        """readPins423(); bounds424();
 for(int k=0;k<2;k++){
  V d=sub(joints[k+1],joints[k]);
  shaft801[k]=d;lengthSq801[k]=max(1e-9,dot(d,d));
 }""",
    )
    src = once(
        src,
        "static void diffuse419(void){",
        """static double vertical801[2*L],station801[2*L];
static void dimensions801(void){
 for(int i=0;i<2*L;i++){
  int r=(i%L)/57;
  if(r&&r<40)vertical801[i]=height[i]/max(1e-8,height[i]+height[i+57]);
  station801[i]=span[i]/span[i+(40-r)*57];
 }
}
static void diffuse419(void){""",
    )
    src = once(
        src,
        "readPins423(); bounds424();",
        "if(init)dimensions801(); readPins423(); bounds424();",
    )
    src = once(
        src,
        "double t=height[i]/max(1e-8,height[i]+height[i+57]);",
        "double t=vertical801[i];",
    )
    src = once(src, "double t=span[i]/span[end+f*L];", "double t=station801[i];")
    path = WORK / "grid801.c"
    path.write_text(src, "utf8")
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
            BIN,
            path,
        ],
        check=True,
    )


def optimize(s, early=False):
    old, new = [
        base64.b64encode(f.read_bytes()).decode() for f in (OLD / "grid797.wasm", BIN)
    ]
    assert s.count(old) == 3
    s = s.replace(old, new)
    start = s.index("const workerSource415=") + len("const workerSource415=")
    workers, end = json.JSONDecoder().raw_decode(s, start)
    w = workers["silk"]
    w = once(
        w,
        " function advance(dt){",
        """ const flow801=sheets[0][0].map(()=>new V());
 function advance(dt){""",
    )
    w = once(
        w,
        "const flow=sheets[0][0].map((_,c)=>{\n   const v=new V();",
        """const flow=flow801;
  for(let c=0;c<flow.length;c++){
   const v=flow[c].setScalar(0);""",
    )
    w = once(
        w,
        "   return v;\n  });\n  if(steps)for(const q of fixed)",
        "  }\n  if(steps)for(const q of fixed)",
    )
    w = once(
        w, "const pose375=window.baseline329?null:new Map();", "const pose375=null;"
    )
    assert "function read(pose){\n   if(false)" in w
    w = once(
        w,
        "const field=new Float64Array(kernel.memory.buffer,kernel.inward419(signs[0],signs[1]),6*n);",
        """const ptr=kernel.inward419(signs[0],signs[1]);
  if(!field||field.buffer!==kernel.memory.buffer||field.byteOffset!==ptr)field=new Float64Array(kernel.memory.buffer,ptr,6*n);""",
    )
    w = once(w, "store(rest,pattern);", "store(rest,pattern);let field;")
    workers["silk"] = w
    s = s[:start] + dumps(workers) + s[end:]
    if not early:
        return s
    # Yield an early animation callback when all garment workers have just been dispatched.
    # Late callbacks, user input, manual replay and a debt backlog keep the synchronous path.
    s = once(
        s,
        "let scheduled799=false, pending799=null;",
        """let scheduled799=false, pending799=null,submitted801=0;
const garment801=new Map();
function early801(){
 if(!pending799||performance.now()-submitted801>=8)return false;
 for(const flag of garment801.values())if(Atomics.load(flag,0)>0)return true;
 return false;
}""",
    )
    s = once(
        s,
        "  Atomics.store(flag,0,id);\n  if(id===1)worker.postMessage({flag,input,config});",
        """  Atomics.store(flag,0,id);
  if(id===1)garment801.set(kind,flag);
  if(id===1)worker.postMessage({flag,input,config});""",
    )
    s = once(
        s,
        "   pending799=finish;",
        "   submitted801=performance.now();pending799=finish;",
    )
    s = once(
        s,
        "  if(changed||invalid)present(v);",
        "  if(changed&&!invalid&&sim.debt<1/30&&early801())return;\n  if(changed||invalid)present(v);",
    )
    return s


if __name__ == "__main__":
    compile_grid()
    print(len(optimize((CONTROL / "studio.js").read_text("utf8"))))
