"""Test crease contact on the pinned 166 room."""

from cloth166 import ROOT, room as base, digest, wasm97
from pathlib import Path
import shutil
import subprocess
import sys

room = ROOT / "rain82cloth167"
here = Path(__file__).parent


def stage():
    if (
        digest(base / "studio.js")
        != "bb963caa6616f4f07741c47035ddd5b9db70dd026c3662ef53035fd750721806"
    ):
        raise ValueError("166 drift")
    code = (base / "studio.js").read_text(encoding="utf8")

    def change(a, b):
        nonlocal code
        if code.count(a) != 1:
            raise ValueError(a)
        code = code.replace(a, b)

    change(
        " function clear(x,f,i,pad){",
        """ function radius167(lower,t){
  return (lower?.004:.002)*t*t+(lower?.041-.012*t:.044+.016*(1-smooth26(0,.48,t))-.003*t);
 }
 function clear(x,f,i,pad){""",
    )
    change(
        "+(seg.i?.004:.002)*t*t+(seg.i?.041-.012*t:.044+.016*(1-smooth26(0,.48,t))-.003*t);",
        "+radius167(seg.i,t);",
    )
    change(
        "     push166.copy(axial166).multiplyScalar(reach-x).addScaledVector(up166,.003-y);",
        """     // The folded arm has unequal wall radii. Centre the chord between
     // the two surfaces at the projected station along the bisector.
     const cosHalf=Math.sqrt(.5*(1-fore.dot(along)));
     const upper=Math.max(0,1-x*cosHalf/segments[0].axis.length());
     const lower=Math.min(1,x*cosHalf/segments[1].axis.length());
     const offset=(radius167(false,upper)-radius167(true,lower))/(2*cosHalf);
     push166.copy(axial166).multiplyScalar(reach-x).addScaledVector(up166,offset-y);""",
    )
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
        (room / f).write_text((base / f).read_text().replace("18967/", "18968/"))
    (room / "stage.json").write_text('{"port":18968}')
    (room / "studio.js").write_bytes(code.encode())
    print(digest(room / "studio.js"))


if __name__ == "__main__":
    if "--serve" in sys.argv:
        wasm97.DST = room
        wasm97.serve()
    else:
        stage()
