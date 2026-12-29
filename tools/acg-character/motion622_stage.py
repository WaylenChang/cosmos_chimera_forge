"""Mounted loops on a common saddle frame, independent of world movement."""

import sys
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
import motion619_stage as prev
import motion530_stage as shared
import motion466_stage as rig
import motion617_body as tools
from motion430_stage import ENTRY as ENTRY, require

STAGE = prev.STAGE.with_name("motion622")
OUT = prev.OUT.with_name("motion622")
META = STAGE / "622.json"
PORT = 19434
URL = f"http://127.0.0.1:{PORT}"
SUBSTEPS = 4
COMPACT = True


IDLE = "chr_mount_idle"
RUN = "chr_mount_run"
LABELS = {IDLE: "握鞍待機", RUN: "騎乘奔跑"}
SOURCE = OUT.parent / "motion617/body"


def config(k, x):
    return "pommel", {}


def camera(js):
    return (
        rig.detail(
            js, "622", "...Array.from({length:12},(_,i)=>Math.round(i*(n-1)/11))"
        )
        .replace(
            "[-1.65,.3,3],[-3,.6,0],[2,.55,2],[-2,1.4,1.5]",
            "[-1.35,.2,3],[-3,.11,.07],[1.92,.55,1.29],[-1.99,.6,1.37]",
        )
        .replace("side?.175:1.31", "side?.143:1.06")
    )


def create(study):
    OUT.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=OUT) as folder:
        for k, n in [(IDLE, 60), (RUN, 24)]:
            shared.checked(SOURCE, folder, k, n)
        rig.build(
            study,
            prev,
            "622",
            "619 · 長杖與定點爆破",
            "622 · 握鞍騎乘",
            {"pommel": tools.geometry()},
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
        require(all(list(f["objects"]) == ["pommel"] for f in frames), "one support")
        m = (
            np.array([f["objects"]["pommel"] for f in frames])
            .reshape(-1, 4, 4)
            .transpose(0, 2, 1)
        )
        with np.load(OUT / (k + ".npz")) as x:
            require(
                all(
                    np.allclose(x[b][0], x[b][-1], atol=1e-5)
                    for b in x.files
                    if b != "time"
                ),
                "loop wrap",
            )
            rows[k] = dict(
                saddle_bob_m=float(np.ptp(m[:, 1, 3])),
                hip_bob_m=float(np.ptp(x["hip"][:, 1])),
            )
    print(rows)
    (OUT / "travel.json").write_text(json.dumps(rows, indent=2))


if __name__ == "__main__":
    rig.run(sys.modules[__name__], config, camera, create)
    if "--preview" in sys.argv:
        report()
