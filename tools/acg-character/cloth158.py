"""Build the isolated warp and weft study."""

from pathlib import Path
import shutil
import subprocess
import sys
from cloth157 import room as base, digest, ROOT, wasm97
from poses157 import prepare

room = ROOT / "rain82cloth158"
here = Path(__file__).parent


def build():
    if (
        digest(base / "studio.js")
        != "f8496a3d466d99e5b1c1a4e2fd10fa9654b1830a3adb9b5c88a6f8aceaf57894"
    ):
        raise ValueError("157 drift")
    player = (base / "studio.js").read_text(encoding="utf8")

    def replace(old, new):
        nonlocal player
        if player.count(old) != 1:
            raise ValueError(old)
        player = player.replace(old, new)

    replace(
        "function sleeveMaterial(",
        (here / "weave158.js").read_text(encoding="utf8")
        + "\nfunction sleeveMaterial(",
    )
    replace(
        "const paths=sleevePaths(rest,draw154,clear);",
        "const paths=sleevePaths(rest,draw154,clear),weave=weave158(rest,draw154,clear);",
    )
    replace("surface154();paths();", "surface154();weave();paths();")
    replace("if(n==='Prayer slip')place61(m,v=>{v.z+=.018*(1-S(.925,1.074,v.y))});", "")
    replace(
        "const source=fall149(m,original),geo=source.clone();",
        """const source=/^Prayer_slip/.test(m.name)?original.clone():fall149(m,original);
  if(/^Prayer_slip/.test(m.name)){
   const p=source.attributes.position;
   for(let i=0;i<p.count;i++)p.setZ(i,p.getZ(i)+.018*(1-THREE.MathUtils.smoothstep(p.getY(i),.925,1.074)));
  }
  const geo=source.clone();""",
    )
    replace("const strength=.0055*", "const strength=.0068*")
    subprocess.run(["node", "--check"], input=player.encode(), check=True)
    room.mkdir(exist_ok=True)
    for f in base.glob("*.glb"):
        target = room / f.name
        if not target.exists():
            shutil.copyfile(f, target)
        if digest(target) != digest(f):
            raise ValueError(f)
    for f in ("mineHold.js", "mineJoin.js", "sleeve.js", "quick.js", "screen156.js"):
        shutil.copyfile(base / f, room / f)
    for f in ("verify.cjs", "screen.cjs"):
        text = (base / f).read_text().replace("18958/", "18959/")
        (room / f).write_text(text)
    (room / "studio.js").write_bytes(player.encode())
    (room / "stage.json").write_text('{"port":18959}')
    prepare(room)
    print(room, digest(room / "studio.js"))


if __name__ == "__main__":
    if "--serve" in sys.argv:
        wasm97.DST = room
        wasm97.serve()
    else:
        build()
