"""Build the isolated 151 mine sleeve study from the mounted 150 player."""

import argparse
import hashlib
import shutil
import subprocess
from pathlib import Path
from resume_amemori import ROOT, GLB
import wasm97

src = ROOT / "rain82fall150"
dst = ROOT / "rain82join151"
parser = argparse.ArgumentParser()
parser.add_argument("--serve", action="store_true")
args = parser.parse_args()
for file, h in {
    "studio.js": "8b791b442ed8a8ed022b1551b8eeb1fde70cec09a43dd5fa72d0e159c5331760",
    "amemori_sumiha.glb": GLB,
}.items():
    if hashlib.sha256((src / file).read_bytes()).hexdigest() != h:
        raise ValueError(file)
player = (src / "studio.js").read_bytes().decode()
i = player.index("function active142(")
j = player.index("function hanging132(", i)
solver = player[i:j]


def replace(a, b):
    global solver
    if solver.count(a) != 1:
        raise ValueError(a)
    solver = solver.replace(a, b)


# One additional dynamic band at the tangent of the arm. Keep original
# hem constraints at the same material rows and separate histories by clip.
replace(
    "C=14,R=10;",
    """C=14;
 const mining=view.clip.name==='chr_mine_pick';
 const startRow=mining?7:10,R=(40-startRow)/3;""",
)
# Leave the arm along a tangent instead of curving back underneath it.
replace(
    "Math.sin(angle)*radius);",
    """Math.sin(angle)*radius);
  if(mining&&i>=5*W){
   const release=smooth26(16,48,c)*smooth26(4,7,Math.floor(i/W));
   centre.addScaledVector(across,(z>0?1:-1)*release*(radius-Math.sin(angle)*radius));
  }""",
)
replace("(10+3*r)*W", "(startRow+3*r)*W")
replace("i<11*W?null", "i<(startRow+1)*W?null")
replace("(Math.floor(i/W)-10)/3", "(Math.floor(i/W)-startRow)/3")
replace("for(let r=6;r<R;r++)", "for(let r=R-4;r<R;r++)")
replace("if(r===7)folds", "if(r===R-3)folds")
replace("if(r===6&&c<=6)", "if(r===R-4&&c<=6)")
replace("if(r>10&&c)", "if(r>startRow&&c)")
replace("sample(sheet,(r-10)/3", "sample(sheet,(r-startRow)/3")
replace(
    " const seam=Array.from",
    Path(__file__).with_name("return151.js").read_text() + "\n const seam=Array.from",
)
replace(
    "    if(pass===3||pass===5)",
    "    if(mining)returnEdge();\n    if(pass===3||pass===5)",
)
player = player[:i] + solver + player[j:]
player = player.replace("let walk,active;", "let walk,active,mine;").replace(
    "   active??=active142(silk,panels,view);",
    """   if(view.clip.name==='chr_mine_pick'){
    mine??=active142(silk,panels,view);
    return mine(dt);
   }
   active??=active142(silk,panels,view);""",
)
dst.mkdir(exist_ok=True)
for f in src.glob("*.glb"):
    if not (dst / f.name).exists():
        shutil.copyfile(f, dst / f.name)
    if f.read_bytes() != (dst / f.name).read_bytes():
        raise ValueError(f.name)
(dst / "stage.json").write_text('{"port":18952}')
(dst / "studio.js").write_bytes(player.encode())
# The original 150 room had two hand-staged probes. Generate both from
# one source so recovery needs only the standard 150 outputs.
probe = Path(__file__).with_name("mine_join151.js").read_text()
hold = probe.replace("j<=n+45", "j<=60").replace("Math.min(j,n-1)", "Math.min(j,18)")
if "j<=60" not in hold or "Math.min(j,18)" not in hold:
    raise ValueError("Hold clock drift")
(dst / "mineJoin.js").write_text(probe)
(dst / "mineHold.js").write_text(hold + "\n")
shutil.copyfile(src / "sleeve.js", dst / "sleeve.js")
runner = (
    (src / "verify.cjs")
    .read_text()
    .replace("18951/", "18952/")
    .replace("18950/", "18951/")
    .replace("rain82hem149", "rain82fall150")
    .replace("BASE149", "BASE150")
    .replace(
        "process.env.CONTACT?process.env.SLEEVE?'sleeve.js':'look.js':'motion.js'",
        "process.env.SLEEVE?'sleeve.js':process.env.CYCLE?'mineJoin.js':'mineHold.js'",
    )
) + "\n"
if "process.env.CYCLE" not in runner:
    raise ValueError("Runner drift")
(dst / "verify.cjs").write_text(runner)
subprocess.run(["node", "--check", dst / "studio.js"], check=True)
if args.serve:
    wasm97.DST = dst
    wasm97.serve()
