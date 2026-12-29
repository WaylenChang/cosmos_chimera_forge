"""Isolate fine sleeve contact reconstruction from fixed-step cloth integration."""

from cloth164 import ROOT, room as base, digest, wasm97
import shutil
import subprocess
import sys

room = ROOT / "rain82cloth165"


def stage():
    if (
        digest(base / "studio.js")
        != "a39bab33709ae46de6b5493de6727b1da457acacf10b92a12f3a4b88d436d76d"
    ):
        raise ValueError("164 drift")
    code = (base / "studio.js").read_text(encoding="utf8")

    def change(a, b):
        nonlocal code
        if code.count(a) != 1:
            raise ValueError(a)
        code = code.replace(a, b)

    change(
        "  routed162=false;surface154();",
        """  routed162=false;surface154();
  const capture=window.material165;
  const dump=()=>draw154.map(face=>face.flatMap(v=>v.toArray()));
  const pre=capture?dump():null;
  """,
    )
    change(
        'trace163("final");',
        """trace163("final");
  if(capture){
   capture.push({pre,post:dump(),side,axis:axis164.toArray(),rest:rest.map(face=>face.flatMap(v=>v.toArray())),
    joints:joints.map(j=>j.at.toArray()),along:along.toArray(),fore:fore.toArray(),across:across.toArray(),
    refs:panels.map(p=>p.refs.slice(0,N).flatMap(r=>r.m.elements.slice(0,12)))});
  }""",
    )
    # Bound the mitre by the finite support. Distribute release over one
    # local circumference so the free mesh cannot cut across the bend.
    change(
        "distanceIn*Math.tan(.5*Math.min(bend,2.42))",
        "Math.min(.75*L,distanceIn*Math.tan(.5*bend))",
    )
    change("smooth26(.03,.185,s-circular)", "smooth26(.03,2*Math.PI*radius,s-circular)")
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
        (room / f).write_text((base / f).read_text().replace("18965/", "18966/"))
    probe = (room / "survey.js").read_text()
    probe = (
        probe[: probe.index(" // Reuse the full")]
        + probe[probe.index(" for(const [id,c] of clips.slice") :]
    )
    probe = probe.replace(
        "clips.slice(first,last)",
        'clips.filter(([,c])=>["chr_run","chr_atk_sling_whirl","chr_interact_pickup"].includes(c.name))',
    )
    probe = (
        probe[: probe.index("   const panels=")]
        + """   if(window.material165)results.push({motion:c.name+'_'+rows.length,material:window.material165});
   rows.push(t);
  }
 }
 window.material165=null;
 return {summary:results.map(x=>x.motion),results};
}"""
    )
    probe = probe.replace(
        "   action.enabled=true;",
        """   window.material165=({chr_run:[0,1,2,5,21],chr_atk_sling_whirl:[2,18],chr_interact_pickup:[19]})[c.name].includes(rows.length)?[]:null;
   action.enabled=true;""",
    )
    (room / "quick.js").write_text("(" + probe + ")([0,0,true])")
    (room / "stage.json").write_text('{"port":18966}')
    (room / "studio.js").write_bytes(code.encode())
    print(digest(room / "studio.js"))


if __name__ == "__main__":
    if "--serve" in sys.argv:
        wasm97.DST = room
        wasm97.serve()
    else:
        stage()
