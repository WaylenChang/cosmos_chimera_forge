"""Matched release and catch with one 120 Hz actor-space flight path."""

import sys
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
import motion542_stage as prev
import motion530_stage as shared
import motion466_stage as rig
import motion540_prop as tools
from motion430_stage import ENTRY as ENTRY, require
from motion450_replace import NAMES

STAGE = prev.STAGE.with_name("motion546")
OUT = prev.OUT.with_name("motion546")
META = STAGE / "546.json"
PORT = 19358
URL = f"http://127.0.0.1:{PORT}"
SUBSTEPS = 4
COMPACT = True
CAST = "chr_atk_boomerang_throw"
CATCH = "chr_atk_boomerang_catch"
LABELS = {CAST: "回力鏢投擲", CATCH: "回力鏢接回"}
LENGTHS = {CAST: 24, CATCH: 18}
SOURCE = OUT.parent / "motion540/body"


def config(key, x):
    return "boomerang", {}


def camera(js):
    return (
        rig.detail(
            js,
            "546",
            "...(clip.endsWith('throw')?[0,3,5,7,8,9,10,11,12,14,16,19,n-1]:[0,1,2,3,4,5,6,7,8,9,10,12,14,n-1])",
        )
        .replace(
            "[-1.65,.3,3],[-3,.6,0],[2,.55,2],[-2,1.4,1.5]",
            "[-1.2,.7,3],[-3,.5,.16],[2.25,-.54,.83],[-1.6,-.75,2]",
        )
        .replace(
            "const center=side?at(side+'MiddleProximal'):focus;",
            "const center=side?at(side+'MiddleProximal'):focus.clone().set(0,1.02,row===1?.86:.36);",
        )
        .replace("side?.175:1.31", "side?.188:1.67")
    )


def create(study):
    OUT.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=OUT) as folder:
        for k, n in LENGTHS.items():
            shared.checked(SOURCE, folder, k, n)
        with (
            np.load(Path(folder) / (CAST + ".npz")) as a,
            np.load(Path(folder) / (CATCH + ".npz")) as b,
        ):
            require(
                a["held"][40]
                and not a["held"][41]
                and not b["held"][23]
                and b["held"][24]
                and np.all(a["visible"])
                and np.all(b["visible"]),
                "events",
            )
            for k in ["hip", "origin", "rotation", *NAMES]:
                for i, j in [(-1, 0), (0, -1)]:
                    x, y = a[k][i], b[k][j]
                    require(
                        np.allclose(x, y, atol=2e-6)
                        or (k in NAMES and np.allclose(x, -y, atol=2e-6)),
                        k,
                    )
        rig.build(
            study,
            prev,
            "546",
            "542 · 斧盾正劈與衝鋒",
            "546 · 回力鏢",
            tools.geometry(),
            config,
            Path(folder),
            [],
            213,
            substeps=SUBSTEPS,
        )


def report():
    rows = {}
    for key in LABELS:
        frames = json.loads((OUT / "views" / (key + ".json")).read_bytes())["frames"]
        m = (
            np.array([f["objects"]["boomerang"] for f in frames])
            .reshape(-1, 4, 4)
            .transpose(0, 2, 1)
        )
        with np.load(OUT / (key + ".npz")) as pose:
            rows[key] = dict(
                held=pose["held"][:-1:4].tolist(),
                position=m[:, :3, 3].tolist(),
                error_m=float(np.max(abs(m[:, :3, 3] - pose["origin"][:-1:4]))),
            )
            print(key, "peak error", rows[key]["error_m"])
    (OUT / "flight.json").write_text(json.dumps(rows, indent=2))


if __name__ == "__main__":
    rig.run(sys.modules[__name__], config, camera, create)
    if "--preview" in sys.argv:
        report()
