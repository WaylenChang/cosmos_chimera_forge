"""Build a local mining study from the pinned 152 room."""

from pathlib import Path
import hashlib
import shutil
import subprocess
import sys
from resume_amemori import ROOT, GLB
import wasm97

src, dst = (ROOT / f"rain82drape{i}" for i in (152, 153))
dst.mkdir(exist_ok=True)
player = (src / "studio.js").read_bytes()
assert (
    hashlib.sha256(player).hexdigest()
    == "e7994e1036be6b08176fd71e00c126a32c6218bc9f9ae9a89e88bf7dde072f36"
)
for f in src.glob("*.glb"):
    if not (dst / f.name).exists():
        shutil.copyfile(f, dst / f.name)
    assert (dst / f.name).read_bytes() == f.read_bytes()
assert hashlib.sha256((dst / "amemori_sumiha.glb").read_bytes()).hexdigest() == GLB
code = Path(__file__).with_name("arc153.js").read_bytes()
assert player.count(b" const strips152=[];") == 1 and player.count(b"hang152()}") == 1
player = (
    player.replace(b"gain=.15*smooth26(2,10,c)", b"gain=.24*smooth26(2,10,c)")
    .replace(
        b".004*smooth26(4,C,c)*(1-.5*smooth26(3,R,r))",
        b".004*smooth26(4,C,c)*(1-.20*smooth26(3,R,r))",
    )
    .replace(b" const strips152=[];", code + b"\n const strips152=[];")
    .replace(b"hang152()}", b"hang152();arc153(pass)}")
)
(dst / "studio.js").write_bytes(player)
(dst / "stage.json").write_text('{"port":18954}')
for name in ["mineHold.js", "mineJoin.js", "sleeve.js", "verify.cjs"]:
    text = (
        (src / name)
        .read_text()
        .replace("18953/", "18954/")
        .replace("18952/", "18953/")
        .replace("BASE151", "BASE152")
        .replace("rain82join151", "rain82drape152")
    )
    if name == "mineHold.js":
        text = text.replace(
            "results.push({j,points,grid});",
            "results.push({j,points,grid,bones:body.skeleton.bones.filter(b=>/Arm|Hand$/.test(b.name)).flatMap(b=>b.matrixWorld.toArray()),dt:c.duration/n});",
        )
        text = text.replace(
            "drape:['Chest',[.19,.98,0],[.83,.04,-.37]],",
            "drape:['Chest',[0,1.04,0],[1.42,.04,.88]],opposite:['Chest',[0,1.04,0],[-1.42,.04,.88]],",
        ).replace("[.08,.1,-1.45]", "[.08,.1,-2.2]")
        probe = (src / "sleeve.js").read_text()
        arm = probe[
            probe.index(" const g=body.geometry") : probe.index(" const clips=")
        ]
        text = text.replace(" function probe(", arm + " function probe(").replace(
            "results.push({j,points,grid,",
            "const root=surface();results.push({j,points,grid,hits:panels.map(q=>inspect(root,q)),",
        )
        text = text.replace(
            "shot(k,t))));",
            'shot(k,t)))).concat(["drape","low","lift","opposite"].map(k=>shot(k)));',
        )
    (dst / name).write_text(text)
subprocess.run(["node", "--check", dst / "studio.js"], check=True)
if "--serve" in sys.argv:
    wasm97.DST = dst
    wasm97.serve()
