"""Test crease contact on the pinned 165 room."""

from cloth165 import ROOT, room as base, digest, wasm97
from pathlib import Path
import shutil
import subprocess
import sys

room = ROOT / "rain82cloth166"
here = Path(__file__).parent


def stage():
    if (
        digest(base / "studio.js")
        != "53cd5279fbf750163876d5a06e65c592b62200ae41ffadd16022cab8c65eb924"
    ):
        raise ValueError("165 drift")
    code = (base / "studio.js").read_text(encoding="utf8")

    def change(a, b):
        nonlocal code
        if code.count(a) != 1:
            raise ValueError(a)
        code = code.replace(a, b)

    change(" const high160=", (here / "crease166.js").read_text() + " const high160=")
    for a, b in [
        [
            "weave(true);if(k%3===2)paths()",
            "weave(true);if(k%3===2)paths()}for(let it=0;it<4;it++){slit166();paths(true)",
        ],
        [
            "const error=[0,0],norm=[0,0],tip=new V();\n return ()=>{",
            "const error=[0,0],norm=[0,0],tip=new V();\n const original166=modes.map(m=>m.weight.slice());\n return (hinge=false)=>{for(let m=0;m<modes.length;m++)for(let r=0;r<=40;r++)modes[m].weight[r]=original166[m][r]*(hinge?smooth26(11,19,r):1);",
        ],
        [
            "for(let pass=0;pass<12;pass++){\n    let ratio=0;",
            "for(let pass=0;!hinge&&pass<12;pass++){\n    let ratio=0;",
        ],
        [
            "smooth26(.03,2*Math.PI*radius,s-circular)",
            "smooth26(.03,.185+(2*Math.PI*radius-.185)*(1-smooth26(.4,1,bend)+smooth26(1.75,2.14,bend)),s-circular)",
        ],
    ]:
        change(a, b)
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
        (room / f).write_text((base / f).read_text().replace("18966/", "18967/"))
    (room / "stage.json").write_text('{"port":18967}')
    (room / "studio.js").write_bytes(code.encode())
    print(digest(room / "studio.js"))


if __name__ == "__main__":
    if "--serve" in sys.argv:
        wasm97.DST = room
        wasm97.serve()
    else:
        stage()
