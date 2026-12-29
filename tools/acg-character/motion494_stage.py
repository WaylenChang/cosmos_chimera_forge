"""Fit a subdivided pick swing without moving the event on the 30 Hz clock."""

import sys
import numpy as np
import shutil
import motion484_stage as prev
import motion466_stage as rig
import motion487_prop as prop
from motion430_stage import ENTRY as ENTRY, require

STAGE = prev.STAGE.with_name("motion494")
OUT = prev.OUT.with_name("motion494")
META = STAGE / "494.json"
PORT = 19306
URL = f"http://127.0.0.1:{PORT}"
KEY = "chr_mine_pick"
LABELS = {KEY: "採礦"}
SOURCE = OUT / "source"
SUBSTEPS = 4


def config(key, x):
    return "pickaxe", {"ore": x["ore_origin"].tolist()}


def camera(js):
    return (
        rig.detail(js, "494", "0,6,9,12,15,16,17,21,27,n-1")
        .replace(
            "[-1.65,.3,3],[-3,.6,0],[2,.55,2],[-2,1.4,1.5]",
            "[-1.2,.45,3],[-3,.38,.17],[2,.8,1.2],[-2,.9,1.5]",
        )
        .replace("side?.175:1.31", "side?.17:1.49")
        .replace(
            "const center=side?at(side+'MiddleProximal'):focus;",
            "const center=side?at(side+'MiddleProximal'):focus.clone();if(!side)center.z+=.22;",
        )
    )


def create(study):
    SOURCE.mkdir(parents=True, exist_ok=True)
    src = OUT.parent / "motion487/body"
    dense = src / (KEY + "_141.npz")
    dst = SOURCE / (KEY + ".npz")
    with np.load(dense) as x, np.load(src / (KEY + "_36.npz")) as y:
        require(len(x["time"]) == 141 and abs(x["time"][64] - 16 / 30) < 1e-6, "time")
        for b in y.files:
            require(
                np.array_equal(x[b][::SUBSTEPS] if len(x[b]) == 141 else x[b], y[b]), b
            )
    if dst.exists():
        require(dst.read_bytes() == dense.read_bytes(), "source changed")
    else:
        shutil.copyfile(dense, dst)
    rig.build(
        study,
        prev,
        "494",
        "484 · 擴充動作",
        "494 · 採礦",
        prop.geometry(),
        config,
        SOURCE,
        [],
        213,
        substeps=SUBSTEPS,
    )


if __name__ == "__main__":
    rig.run(sys.modules[__name__], config, camera, create)
