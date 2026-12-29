"""Two-handed melee actions with impact checks and a single hip travel track."""

import sys
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
import motion615_stage as prev
import motion530_stage as shared
import motion466_stage as rig
import motion610_prop as tools
from motion430_stage import ENTRY as ENTRY, require

STAGE = prev.STAGE.with_name("motion618")
OUT = prev.OUT.with_name("motion618")
META = STAGE / "618.json"
PORT = 19430
URL = f"http://127.0.0.1:{PORT}"
SUBSTEPS = 4
COMPACT = True

FRONT = "chr_atk_melee_front"
SWEEP = "chr_atk_melee_sweep"
BURST = "chr_atk_melee_burst"
DASH = "chr_atk_dash"
GROUND = "chr_atk_axe_hammer_2h_dash"
LABELS = {
    FRONT: "重錘正前",
    SWEEP: "重錘橫掃",
    BURST: "巨斧環掃",
    DASH: "重錘突進",
    GROUND: "巨斧突進砸地",
}
LENGTHS = {FRONT: 26, SWEEP: 30, BURST: 34, DASH: 28, GROUND: 32}
SOURCE = OUT.parent / "motion610/body"


def config(k, x):
    return ("axe" if k in {GROUND, BURST} else "hammer"), {}


def camera(js):
    return (
        rig.detail(js, "618", "0,4,6,8,10,11,12,13,14,15,16,17,18,19,20,22,n-1")
        .replace(
            "[-1.65,.3,3],[-3,.6,0],[2,.55,2],[-2,1.4,1.5]",
            "[-1.35,.5,3],[-3,.54,.21],[1.91,-.6,1.33],[-1.92,.65,1.35]",
        )
        .replace("side?.175:1.31", "side?.171:2.12")
        .replace(
            "eye.lookAt(center);",
            "if(!side){center.y+=.31;eye.position.y+=.31;}eye.lookAt(center);",
        )
    )


def create(study):
    OUT.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=OUT) as folder:
        parts = {}
        for k, n in LENGTHS.items():
            shared.checked(SOURCE, folder, k, n)
            name = config(k, None)[0]
            g = tools.geometry(k)
            if name in parts:
                require(
                    all(np.array_equal(a, b) for a, b in zip(parts[name], g)), "part"
                )
            parts[name] = g
        rig.build(
            study,
            prev,
            "618",
            "615 · 雙手滑翔",
            "618 · 重錘與巨斧進擊",
            parts,
            config,
            Path(folder),
            [],
            213,
            substeps=SUBSTEPS,
        )


def report():
    rows = {}
    info = json.loads((SOURCE / "events.json").read_bytes())
    for k in LABELS:
        name = config(k, None)[0]
        frames = json.loads((OUT / "views" / (k + ".json")).read_bytes())["frames"]
        require(all(list(f["objects"]) == [name] for f in frames), "one weapon")
        m = (
            np.array([f["objects"][name] for f in frames])
            .reshape(-1, 4, 4)
            .transpose(0, 2, 1)
        )
        p = tools.geometry(k)[0]
        hit = info[k]["contact"]
        i = hit["frame_30"]
        with np.load(OUT / (k + ".npz")) as x:
            loc = (
                tools.mark(k)
                if k != GROUND
                else p[(x["rotation"][i * 4, 1] @ p.T).argmin()]
            )
            tip = m[i, :3, 3] + m[i, :3, :3] @ loc
            height = float((m[:, 1, :3] @ p.T + m[:, 1, 3, None]).min())
            require(
                height > 0
                and np.allclose(
                    tip, hit["point_m"], atol=0.004 if k == GROUND else 1e-5
                ),
                "point",
            )
            rows[k] = dict(
                frame=i,
                contact=tip.tolist(),
                low_m=height,
                hip_m=(x["hip"][-1] - x["hip"][0]).tolist(),
            )
            print(k, rows[k])
    (OUT / "impact.json").write_text(json.dumps(rows, indent=2))


if __name__ == "__main__":
    rig.run(sys.modules[__name__], config, camera, create)
    if "--preview" in sys.argv:
        report()
