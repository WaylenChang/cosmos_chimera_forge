"""Left and right main-hand dagger actions with the companion blade retained."""

import sys
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
import motion612_stage as prev
import motion530_stage as shared
import motion466_stage as rig
import motion607_prop as tools
from motion430_stage import ENTRY as ENTRY, require

STAGE = prev.STAGE.with_name("motion613")
OUT = prev.OUT.with_name("motion613")
META = STAGE / "613.json"
PORT = 19425
URL = f"http://127.0.0.1:{PORT}"
SUBSTEPS = 4
COMPACT = True

LABELS = {
    f"chr_atk_{kind}_{side}": "雙持" + hand + zh
    for kind, zh in [("melee_front", "快斬"), ("melee_sweep", "橫切"), ("dash", "突刺")]
    for side, hand in [("l", "左"), ("r", "右")]
}
LENGTHS = {k: {"front": 22, "sweep": 25, "dash": 24}[k.split("_")[-2]] for k in LABELS}
SOURCE = OUT.parent / "motion607/body"


def config(k, x):
    return "right", {}


def camera(js):
    return (
        rig.detail(js, "613", "0,3,5,7,8,9,10,11,12,13,14,15,16,18,n-1")
        .replace(
            "[-1.65,.3,3],[-3,.6,0],[2,.55,2],[-2,1.4,1.5]",
            "[-.91,.47,3],[-3,.44,.21],[2,-.61,1.2],[-2.2,-.6,1.1]",
        )
        .replace("side?.175:1.31", "side?.166:1.48")
        .replace("[-3,.44,.21]", "[clip.endsWith('_l')?3:-3,.44,.21]")
    )


def bind(inject):
    return (
        shared.bind_pair(inject, "613", SOURCE, LENGTHS)
        .replace("kit.axe", "kit.right")
        .replace("kit.shield", "kit.left")
        .replace("[data.held,'shield',", "[data.held,'left',")
    )


def create(study):
    OUT.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=OUT) as folder:
        for k, n in LENGTHS.items():
            shared.checked(SOURCE, folder, k, n)
        g = tools.geometry()
        rig.build(
            study,
            prev,
            "613",
            "612 · 雙持左右射擊",
            "613 · 雙短刃左右斬刺",
            g,
            config,
            Path(folder),
            [],
            213,
            substeps=SUBSTEPS,
            customize=bind,
        )


def report():
    rows = {}
    for k in LABELS:
        frames = json.loads((OUT / "views" / (k + ".json")).read_bytes())["frames"]
        require(all(set(f["objects"]) == {"right", "left"} for f in frames), "pair")
        mat = {
            side: np.array([f["objects"][side] for f in frames])
            .reshape(-1, 4, 4)
            .transpose(0, 2, 1)
            for side in ["left", "right"]
        }
        with np.load(OUT / (k + ".npz")) as x:
            left = mat["left"]
            require(
                np.allclose(left[:, :3, 3], x["left_origin"][:-1:4], atol=1e-5)
                and np.allclose(left[:, :3, :3], x["left_rotation"][:-1:4], atol=1e-5),
                "left",
            )
            side = "left" if k.endswith("_l") else "right"
            m = mat[side]
            tip = m[:, :3, 3] + m[:, :3, 1] * tools.geometry()[side][0][:, 1].max()
            i = {22: 9, 25: 11, 24: 10}[LENGTHS[k]]
            require(
                np.allclose(tip[i], x["impact"], atol=1e-5) and tip[i, 2] > 0.45,
                "impact",
            )
            rows[k] = dict(
                side=side,
                frame=i,
                tip=tip[i].tolist(),
                direction=m[i, :3, 1].tolist(),
                velocity=((tip[i + 1] - tip[i - 1]) * 15).tolist(),
                hip_m=(x["hip"][-1] - x["hip"][0]).tolist(),
            )
            print(k, tip[i])
    (OUT / "aim.json").write_text(json.dumps(rows, indent=2))


if __name__ == "__main__":
    rig.run(sys.modules[__name__], config, camera, create)
    if "--preview" in sys.argv:
        report()
