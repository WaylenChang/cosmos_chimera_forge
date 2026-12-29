"""Measure all material paths, including interior yarns, in the final skin."""

import json
from unittest.mock import patch
import numpy as np
import check419
import trace420
import stage426 as stage
from measure328 import read

SAMPLE = """
  const yarns=[];
  for(const {mesh:m,source} of v.fabric26.parts){
   if(!m.visible||m.geometry.attributes.position.count!==4674)continue;
   const yarn=[],cut=source.attributes.position;
   for(let c=0;c<57;c++){
    let a=point(m,c),b=new THREE.Vector3().fromBufferAttribute(cut,c),l=0,h=0;
    for(let r=1;r<=40;r++){
     const i=57*r+c,p=point(m,i),q=new THREE.Vector3().fromBufferAttribute(cut,i);
     l+=p.distanceTo(a);h+=q.distanceTo(b);
     a=p;b=q;
    }
    yarn.push(1000*(l-h));
   }
   yarns.push(yarn);
  }
  if(yarns.length!==4)throw Error('Incomplete path grid');
  snapshots.at(-1).yarns=yarns;
"""


def capture(room):
    with (
        patch.object(trace420, "SAMPLE", SAMPLE),
        patch.object(
            check419,
            "PLAN",
            [
                ("walk", 34),
                ("run", 34),
                ("getup", 33),
                ("atk_axe_1h_dash", 30),
                ("climb_move", 34),
            ],
        ),
    ):
        folder = trace420.capture(room)
    assert read(folder, "served")["studio.js"] == room.release.digest(
        room.ROOM / "studio.js"
    )
    return folder


if __name__ == "__main__":
    import sys

    base = stage.base.ROOM / sys.argv[1] if len(sys.argv) > 1 else capture(stage.base)
    trial = capture(stage)
    rows = [read(f, "result")["snapshots"] for f in (base, trial)]
    for a, b in zip(*rows, strict=True):
        assert all(
            a[k] == b[k] for k in ("clip", "j", "bones", "clock", "phase", "loads")
        )
    results = {}
    for name in dict.fromkeys(r["clip"] for r in rows[0]):
        value = np.array(
            [[r["yarns"] for r in group if r["clip"] == name] for group in rows]
        )
        assert value.shape[2:] == (4, 57) and np.isfinite(value).all()
        results[name] = {}
        for label, s in [
            ("all", slice(None)),
            ("root", slice(0, 17)),
            ("middle", slice(17, 40)),
            ("mouth", slice(40, 57)),
        ]:
            x = value[:, :, :, s]
            results[name][label] = dict(
                meanAbsoluteMm=np.mean(abs(x), (1, 2, 3)).tolist(),
                p95AbsoluteMm=np.percentile(abs(x), 95, (1, 2, 3)).tolist(),
                peakMm=np.max(abs(x), (1, 2, 3)).tolist(),
            )
            print(
                name,
                label,
                np.array(results[name][label]["meanAbsoluteMm"]).round(2),
                np.array(results[name][label]["p95AbsoluteMm"]).round(2),
                flush=True,
            )
    (trial / "yarns426.json").write_text(
        json.dumps(dict(control=base.name, results=results), indent=2)
    )
