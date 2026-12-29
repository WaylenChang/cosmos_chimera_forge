from pathlib import Path
from resume_amemori import ROOT
import hashlib
import shutil
import json
import subprocess
import argparse
import wasm97

src = ROOT / "rain82silk133"
parser = argparse.ArgumentParser()
parser.add_argument("version", type=int, choices=[138, 140, 141, 146, 147])
parser.add_argument("--build", action="store_true")
parser.add_argument("--serve", action="store_true")
args = parser.parse_args()
version = args.version
port = 18801 + version
dst = ROOT / f"rain82silk{version}"
here = Path(__file__).parent
probe = (
    (here / "probe132.js")
    .read_text()
    .replace(" const clips=", (here / "arm134.js").read_text() + "\n const clips=")
    .replace("const values=", "const root=j<n?surface():null; const values=")
    .replace("side:q.key,points", "side:q.key,points,hits:root?inspect(root,q):[]")
)

runner = (
    (src / "verify.cjs")
    .read_text()
    .replace("18932/", "18934/")
    .replace(":'http://127.0.0.1:18934/", f" :'http://127.0.0.1:{port}/")
    .replace("rain82silk131", "rain82silk133")
    .replace("BASE131", "BASE133")
)


raw = (src / "studio.js").read_bytes()
if (
    hashlib.sha256(raw).hexdigest()
    != "d847b842d319a9a9ab37f02b8e48a1adb531055f5424f9976d9a253724507e65"
):
    raise ValueError("Wrong source")
if __name__ == "__main__":
    old = (here / "hanging133.js").read_text()
    new = (here / f"hanging{version}.js").read_text()
    if version >= 142:
        walk = (
            (here / "hanging141.js")
            .read_text()
            .replace("function hanging132(", "function walk141(")
        )
        new = (
            walk
            + "\n"
            + new.replace("function hanging132(", "function active142(")
            + """
function hanging132(silk,panels,view){
 let walk,active;
 return dt=>{
  if(view.clip.name==='chr_walk'){
   walk??=walk141(silk,panels,view);
   walk(dt);
  }else{
   active??=active142(silk,panels,view);
   active(dt);
  }
 };
}
"""
        )
    text = raw.decode()
    if text.count(old) != 1:
        raise ValueError("Solver drift")
    output = text.replace(old, new).replace(src.name, dst.name).encode()
    output = (
        output.replace(
            b"function sleeveBend89(silk,forge,free=false,live=false)",
            b"function sleeveBend89(silk,forge,free=false,live=false,view=null)",
        )
        .replace(
            b"return hanging132(silk,panels);", b"return hanging132(silk,panels,view);"
        )
        .replace(
            b"sleeveBend89(silk,false,true,true)",
            b"sleeveBend89(silk,false,true,true,view)",
        )
    )
    if args.build:
        dst.mkdir()
        (dst / "motion.js").write_text(probe)
        (dst / "verify.cjs").write_text(runner)
        with (dst / "studio.js").open("xb") as f:
            f.write(output)
        for f in src.glob("*.glb"):
            shutil.copyfile(f, dst / f.name)
        (dst / "stage.json").write_text(json.dumps(dict(port=port)))
        subprocess.run(["node", "--check", dst / "studio.js"], check=True)
    for name, expected in (("motion.js", probe), ("verify.cjs", runner)):
        if (dst / name).read_text() != expected:
            raise ValueError(f"Capture source drift in {dst.name}/{name}")
    if json.loads((dst / "stage.json").read_bytes())["port"] != port:
        raise ValueError(f"Port drift in {dst.name}")
    if (dst / "studio.js").read_bytes() != output:
        raise ValueError("Player drift")
    for f in src.glob("*.glb"):
        if f.read_bytes() != (dst / f.name).read_bytes():
            raise ValueError("Model drift")
    if args.serve:
        wasm97.DST = dst
        wasm97.serve()
