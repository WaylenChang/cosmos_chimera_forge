"""Distribute excess longitudinal strain under arm contact."""

from cloth183 import ROOT, room as base, digest, wasm97
from pathlib import Path
import shutil
import subprocess
import sys

room = ROOT / "rain82cloth188"
here = Path(__file__).parent


def stage():
    if (
        digest(base / "studio.js")
        != "b11cd37c46c3e44f6ab30abb1e8edb7571a38d4a20b32663325363c74e5117a7"
    ):
        raise ValueError("183 drift")
    code = (base / "studio.js").read_text(encoding="utf8")

    def change(a, b):
        nonlocal code
        if code.count(a) != 1:
            raise ValueError(a)
        code = code.replace(a, b)

    room.mkdir(exist_ok=True)
    if digest(base/"weave.c") != "ac1cad9942a3b9b2f9181b5f88ea66bd08b307d9fa0d351ae6b6da711af82fe4":
        raise ValueError("183 kernel drift")
    for f in ("weave.c","weave.wasm"):
        shutil.copyfile(base/f,room/f)
    change('for(let j=b-1;j<=b+1;j++)for(const p of bins172[j])','for(let j=Math.max(0,b-1);j<=b+1;j++)for(const p of bins172[j])')
    change('if(t<=.09||t>=.86)','if(t<0||t>=.86)')
    change('radius>.065||radius<.001','radius>.077||radius<.001')
    change('Math.min(.004,(outer+.0008-radius)*smooth26(.09,.23,t)','Math.min(.008,(outer+.003-radius)*smooth26(-1,.23,t)')
    change('     face[i].lerp(point161,1-released);',(here/'plane185.js').read_text())
    # Force on the attached end determines the winding of a blocked strip.
    change('  for(let c=0;c<W;c++){\n   const end=N-W+c;\n   const station=', '  let last185=0;for(let c=0;c<W;c++){\n   const end=N-W+c;\n   const station=')
    change('const phi=Math.atan2(y+.24*common/Math.max(.01,span),x);','''let phi=Math.atan2(y+.24*common/Math.max(.01,span),x);
   if(c===0)last185=Math.atan2(y,x);
   if(barrier185)phi+=Math.PI*2*Math.round((last185-phi)/(2*Math.PI));
   last185=phi;''')
    # Do not carry cancellation error from the previous rig transform across a reset.
    change("for(const j of joints)j.at.lerpVectors(j.from,j.to,t);",
           "for(const j of joints)if(t===1)j.at.copy(j.to);else j.at.lerpVectors(j.from,j.to,t);")
    i=code.index('wrap161();trace163("wrapped")')
    j=code.index('trace163("final");',i)
    js=(here/'route185.js').read_text().replace('SOLVE',code[i:j])
    change(code[i:j],'route185();')
    change(' function trace163(',js+' function trace163(')
    change("transport181();weave('coupled');","transport181();slide188();weave('coupled');")
    change(' function route185(){',(here/'slide188.js').read_text()+' function route185(){')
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
        (room / f).write_text((base / f).read_text().replace("18984/", "18989/"))
    (room / "stage.json").write_text('{"port":18989}')
    (room / "studio.js").write_bytes(code.encode())
    print(digest(room / "studio.js"))


if __name__ == "__main__":
    if "--serve" in sys.argv:
        wasm97.DST = room
        wasm97.serve()
    else:
        stage()
