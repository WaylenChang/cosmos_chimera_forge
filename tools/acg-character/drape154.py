"""Build a separate mining room from the verified 153 player."""

from pathlib import Path
import hashlib
import shutil
import sys
import subprocess
from resume_amemori import ROOT, GLB
import wasm97

src, dst = (ROOT / f"rain82drape{i}" for i in (153, 154))
dst.mkdir(exist_ok=True)
player = (src / "studio.js").read_bytes()
assert (
    hashlib.sha256(player).hexdigest()
    == "b04679d71d4d7ac2954ccfeeed2e42165f94a82b6175aefa4655fcd89161a52e"
)
for f in src.glob("*.glb"):
    if not (dst / f.name).exists():
        shutil.copyfile(f, dst / f.name)
    assert f.read_bytes() == (dst / f.name).read_bytes()
assert hashlib.sha256((dst / "amemori_sumiha.glb").read_bytes()).hexdigest() == GLB


def edit(a, b):
    global player
    assert player.count(a.encode()) == 1, a
    player = player.replace(a.encode(), b.encode())


code = Path(__file__).with_name("turn154.js").read_text()
edit(" const strips153=[];", code + "\n const strips153=[];")
start = player.index(b"function active142(")
a = player.index(b"  ready=true;", start)
b = player.index(b"    clear(d,f,i,.003);", a)
block = player[a:b].decode()
edit(
    block,
    block.replace(
        "  ready=true;",
        """  ready=true;
  if(mining)surface154();""",
    ).replace(
        "    if(r>startRow&&c){",
        """    if(mining)d.copy(draw154[f][i]);
    else if(r>startRow&&c){""",
    ),
)
(dst / "studio.js").write_bytes(player)
(dst / "stage.json").write_text('{"port":18955}')
for name in ("verify.cjs", "mineHold.js", "mineJoin.js", "sleeve.js"):
    s = (
        (src / name)
        .read_text()
        .replace("18954/", "18955/")
        .replace("18953/", "18954/")
        .replace("BASE152", "BASE153")
        .replace("rain82drape152", "rain82drape153")
    )
    if name == "verify.cjs":
        s = s.replace(":'mineHold.js'", ":process.env.FAST?'quick.js':'mineHold.js'")
    if name == "mineJoin.js":
        probe = (src / "mineHold.js").read_text()
        s = s.replace(
            " function probe(",
            probe[
                probe.index(" const g=body.geometry") : probe.index(" function probe(")
            ]
            + " function probe(",
        )
        s = s.replace(
            "results.push({j,points});",
            "const root=j<n?surface():null;results.push({j,points,hits:root?panels.map(q=>inspect(root,q)):[]});",
        )
    if name == "mineHold.js":
        s = s.replace(
            "  const root=surface();results.push({j,points,grid,",
            """  const gap=panels.map(q=>{
   const m=q.mesh,p=q.geo.attributes.position;
   const pt=i=>m.boneTransform(i,new V().fromBufferAttribute(p,i)).applyMatrix4(m.matrixWorld);
   return Array.from({length:7},(_,k)=>{const i=57*(k+1)*5+56;return pt(i).distanceTo(pt(i+2337));});
  });
  const root=surface();results.push({j,points,grid,gap,""",
        )
        s = s.replace(
            "  const old=renderer.getViewport",
            """  if(kind==='world'){
   const focus=new V(0,1.03,.1);
   cam.position.copy(focus).add(new V(Math.sin(turn)*2.05,.02,Math.cos(turn)*2.05));
   cam.up.set(0,1,0);cam.lookAt(focus);
  }
  const old=renderer.getViewport""",
        ).replace(
            "map(k=>shot(k)));",
            'map(k=>shot(k))).concat([0,1.57,-1.57,3.14].map(t=>shot("world",t)));',
        )

        (dst / "quick.js").write_text(
            s.replace("const root=surface();", "")
            .replace("hits:panels.map(q=>inspect(root,q)),", "")
            .replace("[0,8,15,18,20,24,28,34,45,60,80]", "[18,24,60]")
        )
    (dst / name).write_text(s)
subprocess.run(["node", "--check", dst / "studio.js"], check=True)
if "--serve" in sys.argv:
    wasm97.DST = dst
    wasm97.serve()
