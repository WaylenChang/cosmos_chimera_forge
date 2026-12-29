"""Two-hand greatsword stance and advancing cut with one hip travel channel."""

import sys
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
import motion594_stage as prev
import motion530_stage as shared
import motion466_stage as rig
import motion588_prop as tools
from motion430_stage import ENTRY as ENTRY, require

STAGE = prev.STAGE.with_name("motion601")
OUT = prev.OUT.with_name("motion601")
META = STAGE / "601.json"
PORT = 19413
URL = f"http://127.0.0.1:{PORT}"
SUBSTEPS = 4
COMPACT = True
IDLE = "chr_wpn_sword_2h_idle"
DASH = "chr_atk_sword_2h_dash"
LABELS = {IDLE: "雙手大劍待機", DASH: "大劍踏步重劈"}
LENGTHS = {IDLE: 60, DASH: 30}
SOURCE = OUT.parent / "motion588/body"


def config(k, x):
    return "blade", {}


def camera(js):
    return (
        rig.detail(
            js,
            "601",
            "...(clip.endsWith('idle')?[0,8,16,24,32,40,48,54,n-1]:[0,4,7,10,12,13,14,15,16,18,20,23,26,n-1])",
        )
        .replace(
            "[-1.65,.3,3],[-3,.6,0],[2,.55,2],[-2,1.4,1.5]",
            "[-.67,.46,3],[3,.5,.33],[1.25,-1.05,2],[-1.34,-.9,2]",
        )
        .replace("side?.175:1.31", "side?.19:2.16")
        .replace(
            "eye.lookAt(center);",
            "if(!side){center.y+=.29;eye.position.y+=.29;center.z+=.22;eye.position.z+=.22;}eye.lookAt(center);",
        )
    )


def create(study):
    require(
        sha256((SOURCE / (DASH + "_117.npz")).read_bytes()).hexdigest()
        == "874cde2bb852d86590ff0d02ac735e7bf99e16ffe75324618109788020f87999",
        "revised guard clearance",
    )
    OUT.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=OUT) as folder:
        for k, n in LENGTHS.items():
            shared.checked(SOURCE, folder, k, n)
            with np.load(Path(folder) / (k + ".npz")) as x:
                require(bool(x["held"].all() and x["visible"].all()), k)
        rig.build(
            study,
            prev,
            "601",
            "594 · 軍旗側向落點",
            "601 · 雙手大劍突進",
            {"blade": tools.geometry()},
            config,
            Path(folder),
            [],
            213,
            substeps=SUBSTEPS,
        )


def report():
    rows = {}
    for k in LABELS:
        frames = json.loads((OUT / "views" / (k + ".json")).read_bytes())["frames"]
        m = (
            np.array([f["objects"]["blade"] for f in frames])
            .reshape(-1, 4, 4)
            .transpose(0, 2, 1)
        )
        with np.load(OUT / (k + ".npz")) as x:
            q = np.array([f["joints"]["Hips"][:3] for f in frames])
            expected = x["hip"][:-1:4] - x["hip"][0]
            require(np.allclose(q - q[0], expected, atol=1e-5), "root travel")
            local = tools.edge()
            p = m[:, :3, 3] + m[:, :3, :3] @ local
            rows[k] = dict(edge_m=p.tolist(), hip_travel=expected[-1].tolist())
            if k == DASH:
                control = x["origin"] + x["rotation"] @ local
                v = (control[57] - control[55]) * 60
                closing = float(m[14, :3, 2] @ v)
                require(
                    closing > 5
                    and p[14, 2] > 1.13
                    and v[1] < -5
                    and np.allclose(p[14], control[56], atol=1e-5),
                    "event",
                )
                rows[k].update(impact=p[14].tolist(), frame=14, speed=closing)
                print("event", p[14], closing)
    (OUT / "edge.json").write_text(json.dumps(rows, indent=2))


if __name__ == "__main__":
    rig.run(sys.modules[__name__], config, camera, create)
    if "--preview" in sys.argv:
        report()
