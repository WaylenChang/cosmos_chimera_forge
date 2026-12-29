from resume_silk114 import receipts
from pathlib import Path
from resume_amemori import ROOT
import sys
import json
import numpy as np
from scipy.spatial import cKDTree

room = ROOT / "rain82silk134"


def reference():
    receipts(room / "shoulder", ROOT / "rain82silk133")
    return json.loads((room / "shoulder/result.json").read_bytes())["results"]


def distances(ref, frames):
    pairs = list(zip(ref, (r for r in frames if not r["hold"]), strict=True))
    samples = {}
    for a, b in pairs:
        if any(a[k] != b[k] for k in ("name", "j", "bones", "t")):
            raise ValueError("Shoulder pose mismatch")
        caps = a["shoulder"]
        if [len(x) for x in caps] != [2137, 2140]:
            raise ValueError("Unexpected shoulder cover order")
        trees = dict(zip(("Right", "Left"), map(cKDTree, caps), strict=True))
        for panel in b["values"]:
            seam = np.array(panel["points"]).reshape(9, 15, 3)[:4, 0]
            samples.setdefault(a["name"], []).append(
                trees[panel["side"]].query(seam)[0] * 1000
            )
    return samples


def main():
    if "--prepare" in sys.argv:
        probe = Path(__file__).with_name("probe132.js").read_text()
        probe = probe.replace(
            "if(j%2===0&&j<n)pictures[name+j]=['lift','profile'].map(shot);",
            """if(j>=n)continue;
    const caps=v.meshes.map(e=>e.mesh).filter(m=>m.visible&&[2137,2140].includes(m.geometry.attributes.position.count)&&m.name.includes('Shoulder'));
    if(caps.length!==2)throw Error('Shoulder inventory '+caps.length);
    const shoulder=caps.map(m=>{
      const p=m.geometry.attributes.position;
      return Array.from({length:p.count},(_,i)=>m.boneTransform(i,new V().fromBufferAttribute(p,i)).applyMatrix4(m.matrixWorld).toArray());
    });""",
        ).replace("values,bones", "values,bones,shoulder")
        with (room / "contact.js").open("x") as out:
            out.write(probe)
        sys.exit()

    ref = reference()
    for version in sys.argv[1:]:
        folder = ROOT / f"rain82silk{version}"
        receipts(folder / "live", folder)
        frames = json.loads((folder / "live/result.json").read_bytes())["results"]
        for name, values in distances(ref, frames).items():
            print(
                version,
                name,
                "same-side shoulder mm median/p95/max",
                np.round(np.percentile(values, [50, 95, 100]), 1),
            )


if __name__ == "__main__":
    main()
