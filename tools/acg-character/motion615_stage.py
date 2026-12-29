"""Steady gliding loop with both hands registered to one bar."""

import sys
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
import motion613_stage as prev
import motion530_stage as shared
import motion466_stage as rig
import motion611_body as tools
from motion430_stage import ENTRY as ENTRY, require

STAGE = prev.STAGE.with_name("motion615")
OUT = prev.OUT.with_name("motion615")
META = STAGE / "615.json"
PORT = 19427
URL = f"http://127.0.0.1:{PORT}"
SUBSTEPS = 4
COMPACT = True

KEY = "chr_glide"
LABELS = {KEY: "雙手滑翔"}
SOURCE = OUT.parent / "motion611/body"


def config(k, x):
    return "bar", {}


def camera(js):
    return (
        rig.detail(js, "615", "0,4,8,11,16,19,22,26,30,33,37,41,n-1")
        .replace(
            "[-1.65,.3,3],[-3,.6,0],[2,.55,2],[-2,1.4,1.5]",
            "[-.65,.26,3],[-3,.16,.12],[1.9,1.1,1.3],[-2.1,1.2,1.35]",
        )
        .replace("side?.175:1.31", "side?.135:1.38")
    )


def create(study):
    OUT.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=OUT) as folder:
        shared.checked(SOURCE, folder, KEY, 45)
        rig.build(
            study,
            prev,
            "615",
            "613 · 雙短刃左右斬刺",
            "615 · 雙手滑翔",
            {"bar": tools.geometry()},
            config,
            Path(folder),
            [],
            213,
            substeps=SUBSTEPS,
        )


def report():
    frames = json.loads((OUT / "views" / (KEY + ".json")).read_bytes())["frames"]
    require(all(list(f["objects"]) == ["bar"] for f in frames), "one bar")
    m = (
        np.array([f["objects"]["bar"] for f in frames])
        .reshape(-1, 4, 4)
        .transpose(0, 2, 1)
    )
    with np.load(OUT / (KEY + ".npz")) as x:
        require(
            all(
                np.allclose(x[k][0], x[k][-1], atol=1e-5)
                for k in x.files
                if k != "time"
            ),
            "loop wrap",
        )
    print("bar", m[:, 1, 3].min(), m[:, 1, 3].max())


if __name__ == "__main__":
    rig.run(sys.modules[__name__], config, camera, create)
    if "--preview" in sys.argv:
        report()
