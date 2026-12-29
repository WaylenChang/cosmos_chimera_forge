"""Twin sidearms with independent aim, persistent off-hand grip and active muzzle."""

import sys
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
import motion609_stage as prev
import motion530_stage as shared
import motion466_stage as rig
import motion608_prop as tools
from motion430_stage import ENTRY as ENTRY, require

STAGE = prev.STAGE.with_name("motion612")
OUT = prev.OUT.with_name("motion612")
META = STAGE / "612.json"
PORT = 19424
URL = f"http://127.0.0.1:{PORT}"
SUBSTEPS = 4
COMPACT = True

LABELS = {
    f"chr_atk_ranged_{kind}_{side}": "雙持" + hand + zh
    for kind, zh in [("line", "直射"), ("cone", "散射"), ("arc", "曲射")]
    for side, hand in [("l", "左"), ("r", "右")]
}
LENGTHS = {k: {"line": 24, "cone": 26, "arc": 28}[k.split("_")[-2]] for k in LABELS}
SOURCE = OUT.parent / "motion608/body"


def config(k, x):
    return "right", {}


def camera(js):
    return (
        rig.detail(js, "612", "0,3,5,7,9,10,11,12,13,14,15,16,17,18,20,n-1")
        .replace(
            "[-1.65,.3,3],[-3,.6,0],[2,.55,2],[-2,1.4,1.5]",
            "[-.91,.47,3],[-3,.44,.21],[2,-.61,1.2],[-2.2,-.6,1.1]",
        )
        .replace("side?.175:1.31", "side?.166:1.48")
        .replace("[-3,.44,.21]", "[clip.endsWith('_l')?3:-3,.44,.21]")
    )


def bind(inject):
    return (
        shared.bind_pair(inject, "612", SOURCE, LENGTHS)
        .replace("kit.axe", "kit.right")
        .replace("kit.shield", "kit.left")
        .replace("[data.held,'shield',", "[data.held,'left',")
    )


def create(study):
    OUT.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=OUT) as folder:
        for k, n in LENGTHS.items():
            shared.checked(SOURCE, folder, k, n)
        g = tools.geometry()["wand"]
        rig.build(
            study,
            prev,
            "612",
            "609 · 重弩肩扛與射擊",
            "612 · 雙持左右射擊",
            dict(left=g, right=g),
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
            tip = m[:, :3, 3] + m[:, :3, :3] @ tools.MUZZLE
            require(
                np.allclose(tip, x["muzzle"][:-1:4], atol=1e-5)
                and np.allclose(m[:, :3, 2], x["aim"][:-1:4], atol=1e-5),
                "aim",
            )
            i = {24: 11, 26: 12, 28: 14}[LENGTHS[k]]
            t = float(x["flight_time"])
            hit = tip[i] + t * x["velocity"]
            if "_arc_" in k:
                hit[1] -= 4.905 * t * t
            require(
                np.allclose(hit, x["target"], atol=1e-4) and m[i, 2, 2] > 0.5, "impact"
            )
            rows[k] = dict(
                side=side,
                frame=i,
                tip=tip[i].tolist(),
                direction=m[i, :3, 2].tolist(),
                target=hit.tolist(),
            )
            print(k, tip[i], hit)
    (OUT / "aim.json").write_text(json.dumps(rows, indent=2))


if __name__ == "__main__":
    rig.run(sys.modules[__name__], config, camera, create)
    if "--preview" in sys.argv:
        report()
