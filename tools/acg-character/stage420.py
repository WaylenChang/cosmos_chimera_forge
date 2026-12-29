"""Build the live 420 study from the verified 419 room. Preserve each trial."""

import base64
import json
import shutil
import subprocess
import sys
from pathlib import Path

import stage419 as base
from stage419 import release, stage414 as stage414

HERE = Path(__file__).resolve().parent
ROOM = base.ROOM.with_name("cloth420")
PORT = 19232
URL = f"http://127.0.0.1:{PORT}"
PIN = "7ca53f380c773bb0f77da75f5defadaf00e2e4ef5001f5e540921692ad63436a"
GRID = release.BASE / "kernels420/grid420.wasm"
require = release.require


def replace(src, a, b):
    require(src.count(a) == 1, "Ambiguous 419 hook " + a[:90])
    return src.replace(a, b)


def rebuild():
    base.check()
    m, w = base.generate()
    require(m["inputs"]["studio.js"] == PIN, "419 player")

    def build(d):
        for k in m["inputs"]:
            if k in w:
                (d / k).write_bytes(w[k])
            else:
                shutil.copyfile(base.ROOM / k, d / k)
        (d / "control.json").write_text(json.dumps(m, indent=2))

    release.amemori_room.stage(
        ROOM,
        build,
        lambda d=ROOM: release.amemori_room.verify(
            d, False, m, base.URL, release.ENTRY
        ),
    )


def compile_grid():
    d = GRID.parent
    d.mkdir(exist_ok=True)
    source = (HERE / "grid419.c").read_text()
    source = replace(
        source,
        "void silk419(int init,double ax,double ay,double az){",
        "void silk419(int init,double ax,double ay,double az,double upright){",
    )
    source = replace(
        source, '#include "sweep419.h"', '#include "sweep419.h"\n#include "soft420.h"'
    )
    source = replace(
        source,
        " sweep419((V){ax,ay,az});",
        " guide420(upright);\n sweep419((V){ax,ay,az});\n free420();",
    )
    source = replace(
        source,
        "q[i]=lerp416(q[i],goal,strength);",
        # Establish the pressure fit before allowing sliding on a new mount.
        "q[i]=fitting?lerp416(q[i],goal,strength):pleat420(q[i],goal,normal[j],strength,span[start+i],load420,lift);",
    )
    source = replace(
        source,
        " double strength=ramp(load/.026);",
        " double strength=ramp(load/.026);double load420=loaded420(n,w,gap);",
    )
    source = replace(
        source,
        "  balance419();",
        "  if(pass<3){for(int row=0;row<2*L;row+=57)weave420(row,.235*loose420*smooth(2,20,(row%L)/57),init&&pass==0);smooth420();}\n  balance419();",
    )
    source = replace(
        source,
        "for(int pass=0;pass<3;pass++){balance419();contact419();}",
        "curl420();for(int pass=0;pass<3;pass++){balance419();contact419();}",
    )
    source = replace(source, "fill416(row,.56);", "fill416(row,.56+.1*loose420);")
    waist = (base.GRID.parent / "waist419.h").read_text()
    source = replace(source, '#include "waist419.h"', waist)
    for fn in ("waist419", "lift419"):
        source = replace(
            source,
            fn + "(int start,int n,int w,double gap,int init,double dt)",
            fn + "(int start,int n,int w,double gap,int init,double dt,int fitting)",
        )
    source = replace(
        source,
        "lift419(start,n,w,gap,init,dt);",
        "lift419(start,n,w,gap,init,dt,fitting);",
    )
    (d / "grid420.c").write_text(source)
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
            d / "grid420.c",
        ],
        check=True,
    )


def generate():
    m, w = base.generate()
    require(
        m == json.loads((ROOM / "control.json").read_bytes())
        and m["inputs"]["studio.js"] == PIN,
        "Control changed",
    )
    src = w["studio.js"].decode()
    old = base64.b64encode(base.GRID.read_bytes()).decode()
    require(src.count(old) == 3, "Grid count")
    src = src.replace(old, base64.b64encode(GRID.read_bytes()).decode())
    start = src.index("const workerSource415=") + len("const workerSource415=")
    workers, n = json.JSONDecoder().raw_decode(src[start:])
    s = workers["silk"]
    s = replace(
        s,
        "for(let r=40;r<=40;r++)for(let c=25;c<W;c++)",
        "for(let r=17;r<=40;r++)for(let c=25;c<W;c++)",
    )
    # The sweep overwrites the entire crown. Use its first station for
    # the live corner mode, matching both sides before seam averaging.
    s = replace(
        s,
        "  for(let f=0;f<2;f++)for(let i=n-57;i<n;i++)grid[f][i].toArray",
        "  mode.toArray(xyz,0);mode.toArray(xyz,3*n);\n  for(let f=0;f<2;f++)for(let i=7*57;i<n;i++)grid[f][i].toArray",
    )
    s = replace(
        s,
        "for(let c=0;c<W;c++)sample(sheets[f],R,c/4,dst[N-W+c]);",
        """for(let r=startRow;r<=40;r++)for(let c=0;c<W;c++){
    if(r===27&&c===56)continue;
    sample(sheets[f],(r-startRow)/3,c/4,dst[r*W+c]);
   }""",
    )
    s = replace(s, "turn163(draw154,.65);", "turn163(draw154,.92);")

    s = replace(
        s,
        "let ready=false;const finishGrid415=finishSilk415(rest,joints);",
        """let ready=false;const finishGrid415=finishSilk415(rest,joints);
 const pelvis420=skin.bones.find(b=>b.name==='Hips'),chest420=skin.bones.find(b=>b.name==='Chest');
 if(!pelvis420||!chest420)throw Error('Missing torso frame');
 const torso420=new V(),pivot420=new V();""",
    )
    s = replace(
        s,
        "  finishGrid415(draw154,across,dirs172,inward171);",
        """  torso420.setFromMatrixPosition(chest420.matrixWorld).sub(pivot420.setFromMatrixPosition(pelvis420.matrixWorld)).normalize();
  finishGrid415(draw154,across,dirs172,inward171,axis164,torso420.y);""",
    )
    s = replace(
        s,
        "return (grid,across,dirs,signs)=>{",
        "return (grid,across,dirs,signs,mode,upright)=>{",
    )
    s = replace(
        s,
        "kernel.silk419(+init,across.x,across.y,across.z);",
        "kernel.silk419(+init,across.x,across.y,across.z,upright);",
    )
    workers["silk"] = s
    # Carry free positions and velocities over a discontinuous loop instead of
    # treating the rewind as a remount. Leave non-wrap transitions to 419.
    src = replace(
        src,
        "const input=shared415(1);",
        "const input=shared415(2);let lastClock,lastPhase,lastClip;",
    )
    src = replace(
        src,
        "  input[0]=dt;",
        """  input[0]=dt;
  const phase=view.clip?view.mixer.existingAction(view.clip)?.time:undefined;
  input[1]=+(dt>0&&dt<=.16&&view.clip===lastClip&&phase<lastPhase&&
             clock>lastClock&&Math.abs(clock-lastClock-dt)<1e-6);
  lastPhase=phase;lastClip=view.clip;lastClock=clock;""",
    )
    for key in ("waist", "silk"):
        a = workers[key]
        a = replace(a, "let run415,measures;", "let run415,measures,wrap420;")
        a = replace(
            a,
            "const dt=input[0];",
            "const dt=input[0];wrap420=input[1]===1;measures[7]=0;",
        )
        if key == "silk":
            a = replace(
                a,
                "  if(reset){\n   for(const q of fixed)q.start.copy(q.end);",
                """  if(ready&&reset&&wrap420){
   const shift=new V().subVectors(joints[1].to,joints[1].from);
   for(const q of particles164)q.x.add(shift);
   pivot164.add(shift);
   for(const j of joints)j.from.add(shift);
   for(const q of fixed)q.start.add(shift);
   reset=false;measures[7]++;
  }
  if(reset){
   for(const q of fixed)q.start.copy(q.end);""",
            )
        else:
            # Only a fresh static fit lacks a sliding history. A zero-time
            # redraw keeps the last mode unless the moving support changed.
            a = replace(
                a,
                "let run415,measures,wrap420;",
                "let run415,measures,wrap420,fitting420=true;",
            )
            a = replace(
                a,
                "  for(const solve of cuts)solve(dt,legs,support,moving,new Map());",
                "  if(dt>0)fitting420=false;\n  for(const solve of cuts)solve(dt,legs,support,moving,new Map());",
            )
            a = replace(
                a,
                "kernel.waist419(offset,p.count/2,w,gap,+init,dt);",
                "kernel.waist419(offset,p.count/2,w,gap,+init,dt,+fitting420);",
            )
            a = replace(
                a,
                "  if(reset)for(const q of nodes){",
                """  if(ready&&reset&&wrap420){
   // Preserve the offset from each moving target in world axes.
   for(const q of nodes){
    q.x.add(delta.subVectors(q.end,q.start));
    q.start.copy(q.end);
   }
   reset=false;measures[7]++;
  }
  if(reset)fitting420=true;
  if(reset)for(const q of nodes){""",
            )
            a = replace(
                a,
                "if(!valid318){prior.set(field);oldHip.copy(inv);valid318=true}",
                """if(!valid318){prior.set(field);oldHip.copy(inv);valid318=true}
  else if(wrap420){
   const a=new V().setFromMatrixPosition(oldHip.clone().invert());
   const b=new V().setFromMatrixPosition(inv.clone().invert());
   if(a.distanceTo(b)>.35)oldHip.copy(inv);
  }""",
            )
        workers[key] = a
    start = src.index("const workerSource415=") + len("const workerSource415=")
    src = src[:start] + json.dumps(workers) + src[start + n :]
    src = replace(src, "419 · 袖布與褶裙", "420 · 柔袖與裙擺")
    w["studio.js"] = src.encode()
    w["verify.cjs"] = release.replace_once(w["verify.cjs"], ":19231/", f":{PORT}/")
    for k, data in w.items():
        m["inputs"][k] = release.sha256(data).hexdigest()
    return m, w


def check(live=True):
    m, _ = generate()
    require(m == json.loads((ROOM / "420.json").read_bytes()), "420 manifest")
    require(
        json.loads((ROOM / "stage.json").read_bytes()) == dict(port=PORT), "420 port"
    )
    release.amemori_room.verify(ROOM, live, m, URL, release.ENTRY)
    print("Verified 420", URL, m["inputs"]["studio.js"], flush=True)
    return m


def stage():
    pin = ROOM / "420.json"
    old = json.loads((pin if pin.exists() else ROOM / "control.json").read_bytes())
    release.amemori_room.verify(ROOM, False, old, URL, release.ENTRY)
    compile_grid()
    m, w = generate()
    dest = ROOM / "trials" / m["inputs"]["studio.js"]
    dest.mkdir(exist_ok=True, parents=True)
    for file in (Path(__file__), HERE / "soft420.h", GRID, GRID.with_suffix(".c")):
        if not (dest / file.name).exists():
            shutil.copyfile(file, dest / file.name)
    for name, data in w.items():
        pending = ROOM / (name + ".pending")
        pending.write_bytes(data)
        pending.replace(ROOM / name)
    (ROOM / "stage.json").write_text(json.dumps(dict(port=PORT)))
    pin.write_text(json.dumps(m, indent=2))
    check(False)


if __name__ == "__main__":
    if sys.argv[1:] == ["--rebuild"]:
        rebuild()
    elif sys.argv[1:] == ["--stage"]:
        stage()
    elif sys.argv[1:] == ["--serve"]:
        release.amemori_room.serve(ROOM, check(False), release.ENTRY)
    else:
        check()
