"""Restore the continuous elbow wrap in an isolated 415 room."""

import argparse
import base64
import json
import shutil
import subprocess
from pathlib import Path

import stage415 as source
from stage415 import release, stage414 as stage414

HERE = Path(__file__).resolve().parent
ROOM = release.BASE / "perf416"
PORT = 19226
URL = f"http://127.0.0.1:{PORT}"
PIN = "4ae4a3c688b623e8d73eb4c75b129b738e7267acbd8591d6775e887684274e29"
GRID = release.BASE / "kernels416/grid416.wasm"


def compile_grid():
    GRID.parent.mkdir(exist_ok=True)
    zig = release.BASE / "zig97/ziglang/zig.exe"
    subprocess.run(
        [
            zig,
            "cc",
            "-target",
            "wasm32-freestanding",
            "-nostdlib",
            "-O3",
            "-ffp-contract=off",
            "-fno-builtin",
            "-I",
            release.BASE / "kernels415",
            "-Wl,--no-entry,--export=silk416,--export=waist416,--export=ptr415,--export=fit415,--export=normal415",
            "-o",
            GRID,
            HERE / "grid416.c",
        ],
        check=True,
    )


def transform(data):
    release.require(release.sha256(data).hexdigest() == PIN, "Unexpected 415 player")
    src = data.decode()
    # Interpolate live drape and transfer the original fine detail once.
    style = (HERE / "style416.js").read_text(encoding="utf8")
    hook = "v.clone.traverseVisible(m=>CharacterStyle05.apply(m,selectedSubject));"
    release.require(src.count(hook) == 1, "Material installation hook")
    src = src.replace(hook, "v.clone.traverseVisible(style416);")
    src = src.replace("const pool415=new Map();", style + "\nconst pool415=new Map();")
    section = "const workerSource415="
    start = src.index(section) + len(section)
    workers, n = json.JSONDecoder().raw_decode(src[start:])
    silk = workers["silk"]
    begin = silk.index("  surface154();", silk.index("const solved=performance.now();"))
    end = silk.index("  const surface=performance.now();", begin)
    silk = (
        silk[:begin]
        + """
  const {paths}=constants392??=build392();
  for(let f=0;f<2;f++){
   const {base,refs}=panels[f],dst=draw154[f];
   for(let i=0;i<N;i++){
    const r=Math.floor(i/W),c=i%W;
    if(r<=startRow||(!c&&r<=rearRow))dst[i].copy(base[i]);
    else {
     sample(sheets[f],(r-startRow)/3,c/4,dst[i]);
     if(c<4&&r<rearRow+3)dst[i].lerp(base[i],(1-smooth26(0,4,c))*(1-smooth26(rearRow,rearRow+3,r)));
     if(r<40&&c)dst[i].addScaledVector(delta154.copy(detail[f][i]).transformDirection(refs[i].m),paths[f].residual[i]);
    }
   }
  }
  turn163(draw154,.65);
  finishGrid415(draw154,across);
"""
        + silk[end:]
    )
    workers["silk"] = silk.replace("return grid=>{", "return (grid,across)=>{").replace(
        "kernel.silk415(+init)", "kernel.silk416(+init,across.x,across.y,across.z)"
    )
    # Reuse current bone products inside the two sleeve skin tables.
    silk = workers["silk"]
    silk = silk.replace(
        "  const outer=new M(),bone=new M(),p=vectors()",
        """
  const products=mesh.skeleton.bones.map(()=>new M());
  const used=[...new Set(skinIndex.array)];
  const list=[...table.values()];
  for(const q of list)q.frames=q.ids.map(k=>products[k].elements);
  const outer=new M(),bone=new M(),p=vectors()""",
    )
    a = silk.index("   for(const {ids,weights,m,inv} of table.values())")
    b = silk.index("    m.premultiply(outer)", a)
    workers["silk"] = (
        silk[:a]
        + """
   const sk=mesh.skeleton;
   for(const k of used)products[k].multiplyMatrices(sk.bones[k].matrixWorld,sk.boneInverses[k]);
   for(let i=0;i<list.length;i++){
    const {frames,weights,m,inv}=list[i],a=m.elements;
    for(let k=0;k<16;k++)a[k]=weights[0]*frames[0][k];
    for(let j=1;j<frames.length;j++){
     const w=weights[j],src=frames[j];
     for(let k=0;k<16;k++)a[k]+=w*src[k];
    }
"""
        + silk[b:]
    )
    # Stage a single packed list per material owner. Each step reads every
    # current node shift, then scatters a bilinear residual to both faces.
    waist = workers["waist"]
    a = waist.index(" const skin415=frames415(nodes,pieces);")
    b = waist.index(" function solve413(", a)
    waist = (
        waist[:b]
        + """
 const residual=new Float64Array(3*nodes.length);
 for(const piece of pieces){
  const {map}=piece;
  piece.indices=Int32Array.from(map,x=>3*x.index);
  piece.next=Int32Array.from(map,x=>3*x.next);
  piece.u=Float64Array.from(map,x=>x.a);
  piece.v=Float64Array.from(map,x=>x.b);
 }
"""
        + waist[b:]
    )
    a = waist.index("  for(const q of nodes)q.shift.subVectors")
    b = waist.index(" return solve413;", a)
    workers["waist"] = (
        waist[:a]
        + """
  for(let i=0;i<nodes.length;i++){
   const q=nodes[i];
   q.shift.subVectors(q.x,q.end).applyMatrix3(q.frame.inv).toArray(residual,3*i);
  }
  const stride=3*columns;
  for(const {p,t,indices,next,u,v} of pieces){
   const dst=p.array;
   for(let i=0;i<indices.length;i++){
    const x=indices[i],y=next[i],a=u[i],b=v[i];
    for(let k=0;k<3;k++){
     const lo=residual[x+k]+(residual[y+k]-residual[x+k])*a;
     const hi=residual[x+k+stride]+(residual[y+k+stride]-residual[x+k+stride])*a;
     dst[3*i+k]+=lo+(hi-lo)*b;
    }
   }
   t.dirty=true;p.needsUpdate=true;
  }
 }
"""
        + waist[b:]
    )
    src = src[:start] + json.dumps(workers) + src[start + n :]
    binary = base64.b64encode(
        (release.BASE / "kernels415/grid415.wasm").read_bytes()
    ).decode()
    release.require(src.count(binary) == 3, "Grid instances")
    src = src.replace(binary, base64.b64encode(GRID.read_bytes()).decode())
    return (
        src.replace("kernel.silk415(", "kernel.silk416(")
        .replace("kernel.waist415(", "kernel.waist416(")
        .replace("415 · 即時試作", "416 · 動態布料")
    ).encode()


def inputs():
    manifest, writes = source.inputs()
    writes["studio.js"] = transform(writes["studio.js"])
    writes["verify.cjs"] = release.replace_once(
        writes["verify.cjs"], ":19225/", f":{PORT}/"
    )
    for name, data in writes.items():
        manifest["inputs"][name] = release.sha256(data).hexdigest()
    return manifest, writes


def check(folder=ROOM, live=False):
    manifest, _ = inputs()
    release.require(
        json.loads((folder / "stage.json").read_bytes()) == dict(port=PORT), "416 port"
    )
    release.amemori_room.verify(folder, live, manifest, URL, release.ENTRY)
    print("Verified 416", manifest["inputs"]["studio.js"], URL, flush=True)


def build(folder):
    source.build(folder)
    source.check(folder)
    (folder / "rebuild415.json").write_text(json.dumps(source.inputs()[0], indent=1))
    update(folder)


def update(folder):
    manifest, writes = inputs()
    release.require(
        json.loads((folder / "rebuild415.json").read_bytes()) == source.inputs()[0],
        "Rebuild receipt",
    )
    trials = folder / "trials"
    trials.mkdir(exist_ok=True)
    current = release.digest(folder / "studio.js")
    if current != PIN:
        release.require(
            (trials / (current + ".js")).read_bytes()
            == (folder / "studio.js").read_bytes(),
            "Unknown player",
        )
    for name, data in writes.items():
        pending = folder / (name + ".pending")
        pending.write_bytes(data)
        pending.replace(folder / name)
    (folder / "stage.json").write_text(json.dumps(dict(port=PORT)))
    stem = trials / manifest["inputs"]["studio.js"]
    for suffix, path in [
        (".js", folder / "studio.js"),
        (".c", HERE / "grid416.c"),
        (".py", Path(__file__)),
        (".style.js", HERE / "style416.js"),
    ]:
        if not stem.with_suffix(suffix).exists():
            shutil.copyfile(path, stem.with_suffix(suffix))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group()
    for flag in ["stage", "serve", "update"]:
        group.add_argument("--" + flag, action="store_true")
    options = parser.parse_args()
    if options.stage or options.update:
        compile_grid()
        if options.update:
            update(ROOM)
        else:
            release.amemori_room.stage(ROOM, build, check)
    check(live=not (options.stage or options.update or options.serve))
    if options.serve:
        release.amemori_room.serve(ROOM, inputs()[0], release.ENTRY)
