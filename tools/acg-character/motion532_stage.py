"""Drink with the right hand. Check contact against the independent lip path."""

import sys
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
import motion530_stage as prev
import motion466_stage as rig
import motion527_prop as tools
from motion430_stage import ENTRY as ENTRY, require

STAGE = prev.STAGE.with_name("motion532")
OUT = prev.OUT.with_name("motion532")
META = STAGE / "532.json"
PORT = 19344
URL = f"http://127.0.0.1:{PORT}"
SUBSTEPS = 4
COMPACT = True
KEY = "chr_item_use_self"
LABELS = {KEY: "右手持瓶飲用"}
LENGTHS = {KEY: 41}
SOURCE = OUT.parent / "motion527/body"


def config(key, x):
    return "bottle", {}


def camera(js):
    return (
        rig.detail(js, "532", "0,5,10,14,17,18,21,24,28,31,32,35,n-1")
        .replace(
            "[-1.65,.3,3],[-3,.6,0],[2,.55,2],[-2,1.4,1.5]",
            "[-1.2,.7,3],[-3,.3,.22],[1.4,-.56,2],[-1,.35,2.4]",
        )
        .replace("side?.175:1.31", "side?.185:1.22")
    )


def bind(inject):
    inject = prev.rigid(inject, "532", SOURCE, LENGTHS)
    a = inject.index("const x=Math.min")
    b = inject.index("if(v===views[0])message.textContent=props532", a)
    return inject[:a] + "v.kit532.bottle.updateWorldMatrix(true,false);" + inject[b:]


def create(study):
    OUT.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=OUT) as folder:
        prev.checked(SOURCE, folder, KEY, 41)
        rig.build(
            study,
            prev,
            "532",
            "530 · 單手斧盾",
            "532 · 持瓶飲用",
            tools.geometry(),
            config,
            Path(folder),
            [],
            213,
            customize=bind,
            substeps=SUBSTEPS,
        )


def check():
    frames = json.loads((OUT / "views" / (KEY + ".json")).read_bytes())["frames"]
    m = (
        np.array([f["objects"]["bottle"] for f in frames])
        .reshape(-1, 4, 4)
        .transpose(0, 2, 1)
    )
    with np.load(OUT / (KEY + ".npz")) as pose:
        p = pose["contact"][:-1:4]
        offset = np.array([0.0, 0.122, 0.0])
        spout = m[:, :3, 3] + m[:, :3, :3] @ offset
        d = np.linalg.norm(spout - p, axis=1)
        print("lip distance mm", d[18:32] * 1000, "impact", spout[24])
        (OUT / "drink.json").write_text(
            json.dumps(
                dict(impact=spout[24].tolist(), contact_error_m=d[18:32].tolist()),
                indent=2,
            )
        )
        require(
            np.linalg.norm(spout[24] - pose["impact"]) < 1e-5 and max(d[18:32]) < 0.002,
            "contact",
        )


if __name__ == "__main__":
    rig.run(sys.modules[__name__], config, camera, create)
    if "--preview" in sys.argv:
        check()
