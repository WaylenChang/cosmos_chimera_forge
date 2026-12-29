"""Single staff with matched launch path and target markers."""

import sys
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
import motion618_stage as prev
import motion530_stage as shared
import motion466_stage as rig
import motion614_prop as tools
from motion430_stage import ENTRY as ENTRY, require

STAGE = prev.STAGE.with_name("motion619")
OUT = prev.OUT.with_name("motion619")
META = STAGE / "619.json"
PORT = 19431
URL = f"http://127.0.0.1:{PORT}"
SUBSTEPS = 4
COMPACT = True

LINE = "chr_atk_ranged_line"
CONE = "chr_atk_ranged_cone"
ARC = "chr_atk_ranged_arc"
BURST = "chr_atk_burst_target"
LABELS = {LINE: "長杖直射", CONE: "長杖散射", ARC: "長杖曲射", BURST: "長杖定點爆破"}
LENGTHS = {LINE: 30, CONE: 30, ARC: 34, BURST: 34}
SOURCE = OUT.parent / "motion614/body"


def config(k, x):
    return "staff", {}


def camera(js):
    return (
        rig.detail(js, "619", "0,4,7,9,11,13,14,15,16,17,18,19,20,21,22,25,n-1")
        .replace(
            "[-1.65,.3,3],[-3,.6,0],[2,.55,2],[-2,1.4,1.5]",
            "[-1.63,.57,3],[-3,.41,.23],[1.78,-.4,1.28],[-1.93,.57,1.33]",
        )
        .replace("side?.175:1.31", "side?.165:1.92")
        .replace(
            "eye.lookAt(center);",
            "if(!side){center.y+=.3;eye.position.y+=.3;}eye.lookAt(center);",
        )
    )


def create(study):
    OUT.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=OUT) as folder:
        for k, n in LENGTHS.items():
            shared.checked(SOURCE, folder, k, n)
        rig.build(
            study,
            prev,
            "619",
            "618 · 重錘與巨斧進擊",
            "619 · 長杖與定點爆破",
            tools.geometry(),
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
        require(all(list(f["objects"]) == ["staff"] for f in frames), "one staff")
        m = (
            np.array([f["objects"]["staff"] for f in frames])
            .reshape(-1, 4, 4)
            .transpose(0, 2, 1)
        )
        with np.load(OUT / (k + ".npz")) as x:
            tip = m[:, :3, 3] + m[:, :3, :3] @ tools.FOCUS
            require(
                np.allclose(tip, x["muzzle"][:-1:4], atol=1e-5)
                and np.allclose(m[:, :3, 2], x["aim"][:-1:4], atol=1e-5),
                "aim",
            )
            i = {LINE: 14, CONE: 14, ARC: 18, BURST: 16}[k]
            t = float(x["flight_time"])
            hit = tip[i] + t * x["velocity"]
            if k == ARC:
                hit[1] -= 4.905 * t * t
            require(
                np.allclose(hit, x["target"], atol=1e-4) and m[i, 2, 2] > 0.5, "impact"
            )
            if k == BURST:
                require(abs(30 * t + i - 18) < 1e-5, "burst")
            rows[k] = dict(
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
