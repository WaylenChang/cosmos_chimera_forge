"""Hold a mounted strike after the first wrap. Check that the skeleton is fixed."""

import json
import time
import numpy as np
import check419
import stage420 as stage
from measure328 import run, read


def capture():
    def edit(code, probe, out):
        src = (
            probe[: probe.index(" const plan=")]
            + """ const plan=[['atk_axe_1h_dash',99]];
"""
            + probe[probe.index(" const snapshots=") :]
        )
        src = (
            src[: src.index("    if([0,3,n,")] + src[src.index("   }\n  }\n  now+=") :]
        )
        # Use the normal advancing tick clock. Freeze just the sampled actor
        # time at step 39, leaving both solver inputs and contact passes live.
        src = src.replace(
            "  const start=now;",
            """  const start=now;
  const sample=v.mixer.setTime.bind(v.mixer);
  let t;
  v.mixer.setTime=phase=>{
   if(clock<=39/30+1e-7)t=phase;
   return sample(t);
  };""",
        )
        marker = " }\n for(const [name,n] of plan)"
        assert src.count(marker) == 1
        src = src.replace(
            marker,
            check419.BRIDGES.replace("EXPECTED", "2")
            + """
   const panels=v.fabric26.parts.filter(({mesh:m})=>m.geometry.attributes.position.count===4674&&m.visible);
   const tips=panels.map(({mesh:m})=>point(m,2336).toArray());
   snapshots.at(-1).tips=tips;
"""
            + marker,
        )
        return code.replace(json.dumps(probe), json.dumps(src)).replace(
            "fs.writeFileSync(process.env.OUT+'/result.json'",
            "if(failure)throw failure;fs.writeFileSync(process.env.OUT+'/result.json'",
        )

    start = time.monotonic()
    out = run(True, True, stage.ROOM, False, edit)
    print(out, round(time.monotonic() - start, 2))
    assert read(out, "served")["studio.js"] == stage.release.digest(
        stage.ROOM / "studio.js"
    )
    data = read(out, "result")["snapshots"]
    assert [x["j"] for x in data] == list(range(100))
    hold = data[39:]
    assert len({x["bones"] for x in hold}) == len({x["phase"] for x in hold}) == 1
    pins = np.array([[a[1] for a in r["hem"]] for r in hold])
    assert np.max(np.abs(pins - pins[0])) < 1e-6
    tips = np.array([r["tips"] for r in hold])
    hem = np.array([[a[2] for a in r["hem"]] for r in hold])
    assert tips.shape == (61, 4, 3) and hem.shape == (61, 42, 3)
    for name, a in [("tips", tips), ("hems", hem)]:
        speed = np.linalg.norm(np.diff(a, axis=0), axis=-1) * 1000
        print(
            name,
            "mean mm/step first and last ten",
            speed[:10].mean(),
            speed[-10:].mean(),
            "peak",
            speed.max(),
        )


if __name__ == "__main__":
    stage.check()
    capture()
