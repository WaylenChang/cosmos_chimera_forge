"""Preview the cooking ingredient throw as a distinct camp mode."""

import sys
import json
import numpy as np
import shutil
import motion501_stage as prev
import motion466_stage as rig
import motion505_prop as camp
from motion430_stage import ENTRY as ENTRY, require

STAGE = prev.STAGE.with_name("motion508")
OUT = prev.OUT.with_name("motion508")
META = STAGE / "508.json"
PORT = 19320
URL = f"http://127.0.0.1:{PORT}"
SUBSTEPS = 4
KEY = "chr_cook_camp"
LABELS = {KEY: "營火料理 · 投料"}
SOURCE = OUT / "source"


def config(key, x):
    return "food", {"pot": x["pot_origin"].tolist()}


def camera(js):
    return (
        rig.detail(js, "508", "0,6,11,14,15,18,23,27,30,31,32,39,49,n-1")
        .replace(
            "[-1.65,.3,3],[-3,.6,0],[2,.55,2],[-2,1.4,1.5]",
            "[-1.5,1.37,3],[3,.45,.39],[2,1.3,1.2],[-1,.93,1.8]",
        )
        .replace("side?.175:1.31", "side?.18:1.34")
        .replace(
            "const center=side?at(side+'MiddleProximal'):focus;",
            "const center=side?at(side+'MiddleProximal'):focus.clone();if(!side)center.z+=.32;",
        )
        .replace(
            "visible:stream?.visible",
            "foodVisible:kit.food.visible,visible:stream?.visible",
        )
    )


def hide(inject):
    require(inject.count("m.updateWorldMatrix(true,false);") == 1, "visibility hook")
    return inject.replace(
        "m.updateWorldMatrix(true,false);",
        "m.visible=x<126;m.updateWorldMatrix(true,false);",
    )


def create(study):
    SOURCE.mkdir(parents=True, exist_ok=True)
    src = OUT.parent / "motion505/body"
    dst = SOURCE / (KEY + ".npz")
    high = src / (KEY + "_237.npz")
    with np.load(high) as x, np.load(src / (KEY + "_60.npz")) as y:
        require(
            abs(x["time"][120] - 1) < 1e-6
            and np.array_equal(x["visible"], np.arange(237) < 126),
            "splash",
        )
        require(
            np.max(abs(x["origin"][120] - x["impact"] - [0, camp.RADIUS, 0])) < 1e-5,
            "impact point",
        )
        for b in y.files:
            require(
                np.allclose(
                    x[b][::SUBSTEPS] if x[b].shape[:1] == (237,) else x[b],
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
        "508",
        "501 · 鐵砧鍛造",
        "508 · 營火料理",
        camp.geometry(),
        config,
        SOURCE,
        [],
        213,
        customize=hide,
        substeps=SUBSTEPS,
    )


if __name__ == "__main__":
    rig.run(sys.modules[__name__], config, camera, create)
    if "--preview" in sys.argv:
        frames = json.loads((OUT / "views" / (KEY + ".json")).read_bytes())["frames"]
        require(
            all(f["foodVisible"] == (i <= 31) for i, f in enumerate(frames)),
            "visibility",
        )
