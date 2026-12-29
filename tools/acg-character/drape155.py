"""Build the isolated Amemori mining tip study from the pinned 154 player."""

from pathlib import Path
import hashlib
import shutil
import subprocess
import sys
from resume_amemori import ROOT, GLB
import wasm97

src, dst = (ROOT / f"rain82drape{i}" for i in (154, 155))
dst.mkdir(exist_ok=True)
player = (src / "studio.js").read_bytes()
assert (
    hashlib.sha256(player).hexdigest()
    == "f803d843755ec2097c2777a300c1f7c26190662f374031176ccefcb13a1c8420"
)
for f in src.glob("*.glb"):
    if not (dst / f.name).exists():
        shutil.copyfile(f, dst / f.name)
    assert f.read_bytes() == (dst / f.name).read_bytes()
assert hashlib.sha256((dst / "amemori_sumiha.glb").read_bytes()).hexdigest() == GLB
key = b"  if(mining)surface154();"
assert player.count(key) == 1
code = Path(__file__).with_name("tip155.js").read_bytes()
player = player.replace(key, b"  if(mining){surface154();tip155(dt,reset)}").replace(
    b" function surface154(){", code + b"\n function surface154(balanceTip=false){"
)
marker = b"    delta154.subVectors(draw154[1][end],draw154[0][end]).multiplyScalar(.5);"
assert player.count(marker) == 1
player = player.replace(marker, b"    if(balanceTip&&pass===4)roll155(c);\n" + marker)
player = player.replace(
    b"function surface154(balanceTip=false){\n  for(let c=0;",
    b"function surface154(balanceTip=false){\n  for(let c=balanceTip?31:0;",
)
(dst / "studio.js").write_bytes(player)
(dst / "stage.json").write_text('{"port":18956}')
for name in ("verify.cjs", "mineHold.js", "mineJoin.js", "sleeve.js", "quick.js"):
    s = (
        (src / name)
        .read_text()
        .replace("18955/", "18956/")
        .replace("18954/", "18955/")
        .replace("BASE153", "BASE154")
        .replace("rain82drape153", "rain82drape154")
    )
    (dst / name).write_text(s)
subprocess.run(["node", "--check", dst / "studio.js"], check=True)
if "--serve" in sys.argv:
    wasm97.DST = dst
    wasm97.serve()
