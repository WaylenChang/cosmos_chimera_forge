"""A dedicated serial WASM validation room for the pinned 167 material."""

from cloth167 import ROOT, room as base, digest, wasm97
import sys
import subprocess
import shutil

room = ROOT / "rain82cloth168"


def serial(code):
    def replace(start, end, new):
        nonlocal code
        if code.count(start) != 1:
            raise ValueError(start)
        i = code.index(start)
        j = code.index(end, i + len(start))
        code = code[:i] + new + code[j:]

    replace(
        " if(shared){\n  const url=URL.createObjectURL(new Blob(['('+workerMain",
        " return {stats,",
        "",
    )
    replace(
        " flag[0]=-1;\n let worker;\n try{\n  worker=new Worker(url);worker.postMessage({module,memory,flag,ptr});",
        " const stats={matrix:",
        " URL.revokeObjectURL(url);\n",
    )
    replace(
        " function run(mode,n){\n  if(mode===15",
        " // Reuse immutable edge",
        " function run(mode,n){k.dispatch(ptr,mode,0,n)}\n",
    )
    replace(
        " let worker,layout;\n try{\n  flag[0]=-1;worker=new Worker(url);",
        " const stats={body:",
        """ URL.revokeObjectURL(url);
 let layout;
 const serialBody=new WebAssembly.Instance(module,{env:{memory,atan98:Math.atan2,tanh98:Math.tanh,sin98:Math.sin}}).exports;
 serialBody.__stack_pointer.value=1<<20;
""",
    )
    replace(
        "  result.set(out.array);\n  Atomics.store(flag,0,1);",
        "  view.join103=",
        """  result.set(out.array);
  flag[1]=serialBody.body103(3<<20,(2<<20)+8);
""",
    )
    replace(
        " const workers=[];\n let active=false;",
        " const stats={fields:",
        " let active=false;\n",
    )
    replace(
        " function wait(job){\n  const t=performance.now();",
        " return {stats,",
        " function wait(job){if(flag[job]!==0)throw Error('Unexpected pending worker')}\n",
    )
    replace(
        "   flag[2]=entry/8;\n   active=true;",
        "   return true;",
        """   flag[2]=entry/8;
   active=true;
   flag[3]=k.project102(layout.table,flag[2],layout.faces,layout.uv);
   k.refit101(layout.faces,flag[3]);
   k.raster(layout.uv,flag[3],layout.seat,360,680);
""",
    )
    if "new Worker(" in code:
        raise ValueError("Unexpected worker")
    return code


def stage():
    if (
        digest(base / "studio.js")
        != "822c81ece434fe283ecf91c9876ec3f8f37d3de9b29817bd623a5b7b87781cc6"
    ):
        raise ValueError("167 drift")
    code = (base / "studio.js").read_text(encoding="utf8")

    code = serial(code)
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
    probe = (
        (base / "survey.js")
        .read_text()
        .replace(
            "rows.length%6===0||t===c.duration?contacts(panels):null",
            "contacts(panels)",
        )
    )
    if "const hits=contacts(panels);" not in probe:
        raise ValueError("Sparse contact check")
    (room / "survey.js").write_text(probe)
    for f in ("verify.cjs", "screen.cjs", "survey.cjs", "poses.cjs"):
        (room / f).write_text((base / f).read_text().replace("18968/", "18969/"))
    (room / "stage.json").write_text('{"port":18969}')
    (room / "studio.js").write_bytes(code.encode())
    print(digest(room / "studio.js"))


if __name__ == "__main__":
    if "--serve" in sys.argv:
        wasm97.DST = room
        wasm97.serve()
    else:
        stage()
