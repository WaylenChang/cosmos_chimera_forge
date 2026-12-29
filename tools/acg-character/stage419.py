"""Stage Amemori's 419 cloth study in an independent, verified 416 rebuild."""

import base64
import json
import shutil
import subprocess
import sys
from pathlib import Path

import stage416 as base
from stage416 import release, stage414 as stage414

HERE = Path(__file__).resolve().parent
ROOM = base.ROOM.with_name("cloth419")
PORT = 19231
URL = f"http://127.0.0.1:{PORT}"
PIN = "886a7b90aec707599fdd2b13977876f9a5ec607c70f950e61728f3c15f310563"
GRID = release.BASE / "kernels419/grid419.wasm"


def compile_grid():
    GRID.parent.mkdir(exist_ok=True)
    source = HERE / "grid416.c"
    release.require(
        release.digest(source)
        == "ef980428a21e88f7fef8c8d81418d249c6fd0a6bcb7b74ca0a3e9f453cfb95e5",
        "Grid drift",
    )
    # Keep the original waist skin, support, lining and contact passes.
    code = source.read_text(encoding="utf8").split("void waist416(", 1)[1]
    driver = "void waist419(" + code.replace(
        "int init){", "int init,double dt){"
    ).replace(
        "lift416(start,n,w,gap);",
        "if(w==15)lift419(start,n,w,gap,init,dt);else lift416(start,n,w,gap);",
    )
    (GRID.parent / "waist419.h").write_text(driver, encoding="utf8")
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
            GRID.parent,
            "-Wl,--no-entry,--export=silk419,--export=inward419,--export=waist419,--export=ptr415,--export=fit415,--export=normal415",
            "-o",
            GRID,
            HERE / "grid419.c",
        ],
        check=True,
    )


def generate():
    manifest = json.loads((ROOM / "control.json").read_bytes())
    require = release.require
    require(
        release.digest(base.ROOM / "studio.js")
        == manifest["inputs"]["studio.js"]
        == PIN,
        "416 player",
    )
    src = (base.ROOM / "studio.js").read_text(encoding="utf8")
    old = base64.b64encode(base.GRID.read_bytes()).decode()
    require(src.count(old) == 3, "416 grid count")
    src = src.replace(old, base64.b64encode(GRID.read_bytes()).decode())
    start = src.index("const workerSource415=") + len("const workerSource415=")
    workers, n = json.JSONDecoder().raw_decode(src[start:])
    waist = workers["waist"]
    for a, b in [
        (
            "  finish();\n  const c=performance.now();",
            "  finish(dt);\n  const c=performance.now();",
        ),
        (
            "return ()=>{\n  field.set(legs.field)",
            "return dt=>{\n  field.set(legs.field)",
        ),
        (
            "kernel.waist416(offset,p.count/2,w,gap,+init);",
            "kernel.waist419(offset,p.count/2,w,gap,+init,dt);",
        ),
    ]:
        require(waist.count(a) == 1, a)
        waist = waist.replace(a, b)
    workers["waist"] = waist
    workers["silk"] = workers["silk"].replace("kernel.silk416(", "kernel.silk419(")
    # Only the shared hem load and the two end supports enter the new
    # section construction. The C pass writes all 4,674 fine surface points.
    silk = workers["silk"]
    a = silk.index(
        "  const {paths}=constants392??=build392();",
        silk.index("const solved=performance.now();"),
    )
    b = silk.index("  turn163(draw154,.65);", a)
    silk = (
        silk[:a]
        + """
  const {paths}=constants392??=build392();
  for(let f=0;f<2;f++){
   const dst=draw154[f],i=N-1-W*13;
   sample(sheets[f],(27-startRow)/3,14,dst[i]);
   dst[i].addScaledVector(delta154.copy(detail[f][i]).transformDirection(panels[f].refs[i].m),paths[f].residual[i]);
   for(let c=0;c<W;c++)sample(sheets[f],R,c/4,dst[N-W+c]);
  }
"""
        + silk[b:]
    )
    for a, b in [
        (
            "for(let r=17;r<=40;r++)for(let c=25;c<W;c++)",
            "for(let r=40;r<=40;r++)for(let c=25;c<W;c++)",
        ),
        (
            "  store(grid,xyz);",
            "  for(let f=0;f<2;f++)for(let i=n-57;i<n;i++)grid[f][i].toArray(xyz,3*(f*n+i));",
        ),
        ("return (grid,across)=>{", "return (grid,across,dirs,signs)=>{"),
        (
            "  for(let f=0;f<2;f++)for(let i=0;i<n;i++)grid[f][i].fromArray(xyz,3*(f*n+i));",
            """  const field=new Float64Array(kernel.memory.buffer,kernel.inward419(signs[0],signs[1]),6*n);
  for(let f=0;f<2;f++)for(let i=0;i<n;i++){
   grid[f][i].fromArray(xyz,3*(f*n+i));dirs[f][i].fromArray(field,3*(f*n+i));
  }""",
        ),
        (
            "  finishGrid415(draw154,across);",
            "  finishGrid415(draw154,across,dirs172,inward171);",
        ),
        ("  normals172();", ""),
    ]:
        require(silk.count(a) == 1, a)
        silk = silk.replace(a, b)
    workers["silk"] = silk
    src = src[:start] + json.dumps(workers) + src[start + n :]
    bridge = (HERE / "pleats419.js").read_text(encoding="utf8")
    for a, b in [
        (" let lane,active=[];", bridge + "\n let lane,active=[];"),
        (
            "lane?.close();active=next;",
            "lane?.close();active=next;bindPleats419(active);",
        ),
        (
            "pressure337(null,true,null,null,()=>true);",
            "pressure337(null,true,null,null,()=>true);updatePleats419();",
        ),
        ("416 · 動態布料", "419 · 袖布與褶裙"),
        (
            "if(climbStart||['idle','walk','run'].includes(startup)){",
            "if(climbStart||['idle','walk','run','getup','atk_axe_1h_dash'].includes(startup)){",
        ),
        (
            "const initial=climbStart?",
            "const initial=(climbStart||['getup','atk_axe_1h_dash'].includes(startup))?",
        ),
    ]:
        require(src.count(a) == 1, a)
        src = src.replace(a, b)
    writes = {
        "studio.js": src.encode(),
        "verify.cjs": release.replace_once(
            (base.ROOM / "verify.cjs").read_bytes(), ":19226/", f":{PORT}/"
        ),
    }
    for k, data in writes.items():
        manifest["inputs"][k] = release.sha256(data).hexdigest()
    return manifest, writes


def check(live=True):
    m, _ = generate()
    release.require(json.loads((ROOM / "419.json").read_bytes()) == m, "419 manifest")
    release.require(
        json.loads((ROOM / "stage.json").read_bytes()) == dict(port=PORT), "419 port"
    )
    release.amemori_room.verify(ROOM, live, m, URL, release.ENTRY)
    print("Verified 419", URL, m["inputs"]["studio.js"], flush=True)
    return m


def stage():
    compile_grid()
    manifest, writes = generate()
    pin = ROOM / "419.json"
    old = json.loads((pin if pin.exists() else ROOM / "control.json").read_bytes())
    release.amemori_room.verify(ROOM, False, old, URL, release.ENTRY)
    dest = ROOM / "trials" / manifest["inputs"]["studio.js"]
    dest.mkdir(exist_ok=True, parents=True)
    for file in (
        Path(__file__),
        HERE / "grid419.c",
        HERE / "sweep419.h",
        HERE / "pleats419.js",
        GRID,
    ):
        if not (dest / file.name).exists():
            shutil.copyfile(file, dest / file.name)
    for name, data in writes.items():
        temp = ROOM / (name + ".pending")
        temp.write_bytes(data)
        temp.replace(ROOM / name)
    (ROOM / "stage.json").write_text(json.dumps(dict(port=PORT)))
    pin.write_text(json.dumps(manifest, indent=2))
    check(False)


if __name__ == "__main__":
    if sys.argv[1:] == ["--rebuild"]:
        import stage417

        stage417.ROOM = ROOM
        stage417.rebuild()
    elif sys.argv[1:] == ["--stage"]:
        stage()
    elif sys.argv[1:] == ["--serve"]:
        release.amemori_room.serve(ROOM, check(False), release.ENTRY)
    else:
        check()
