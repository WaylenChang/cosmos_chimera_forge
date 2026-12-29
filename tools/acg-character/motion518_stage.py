"""Preview a right-handed low pluck with the same pose and berry clock."""

import sys
import numpy as np
import shutil
import motion516_stage as prev
import motion466_stage as rig
import motion511_prop as gather
from motion430_stage import ENTRY as ENTRY, require

STAGE = prev.STAGE.with_name("motion518")
OUT = prev.OUT.with_name("motion518")
META = STAGE / "518.json"
PORT = 19330
URL = f"http://127.0.0.1:{PORT}"
SUBSTEPS = 4
KEY = "chr_gather_forage"
LABELS = {KEY: "採集野果"}
SOURCE = OUT / "source"


def config(key, x):
    return "berry", {"plant": x["plant_origin"].tolist()}


def camera(js):
    return (
        rig.detail(js, "518", "0,5,10,15,18,20,21,22,23,24,27,33,38,n-1")
        .replace(
            "[-1.65,.3,3],[-3,.6,0],[2,.55,2],[-2,1.4,1.5]",
            "[-1.4,.56,3],[-3,.26,.43],[2,.38,1.76],[-1.45,.39,1.7]",
        )
        .replace("side?.175:1.31", "side?.18:1.34")
        .replace(
            "const center=side?at(side+'MiddleProximal'):focus;",
            "const center=side?at(side+'MiddleProximal'):focus.clone();if(!side)center.z+=.13;",
        )
    )


def create(study):
    SOURCE.mkdir(parents=True, exist_ok=True)
    src = OUT.parent / "motion511/body"
    dst = SOURCE / (KEY + ".npz")
    high = src / (KEY + "_165.npz")
    with np.load(high) as x, np.load(src / (KEY + "_42.npz")) as y:
        require(
            abs(x["time"][88] - 22 / 30) < 1e-6
            and np.max(abs(x["origin"][:89] - x["origin"][0])) < 1e-5,
            "release",
        )
        for b in y.files:
            require(
                np.allclose(
                    x[b][::SUBSTEPS] if x[b].shape[:1] == (165,) else x[b],
                    y[b],
                    atol=1e-6,
                ),
                b,
            )
    if dst.exists():
        require(dst.read_bytes() == high.read_bytes(), "changed")
    else:
        shutil.copyfile(high, dst)
    rig.build(
        study,
        prev,
        "518",
        "516 · 長槍",
        "518 · 採集野果",
        gather.geometry(),
        config,
        SOURCE,
        [],
        213,
        substeps=SUBSTEPS,
    )


if __name__ == "__main__":
    rig.run(sys.modules[__name__], config, camera, create)
