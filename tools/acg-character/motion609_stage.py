"""Shared heavy crossbow shoulder stance and calibrated muzzle trajectories."""

import sys
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
import motion606_stage as prev
import motion530_stage as shared
import motion466_stage as rig
import motion603_prop as tools
from motion430_stage import ENTRY as ENTRY, require

STAGE = prev.STAGE.with_name("motion609")
OUT = prev.OUT.with_name("motion609")
META = STAGE / "609.json"
PORT = 19421
URL = f"http://127.0.0.1:{PORT}"
SUBSTEPS = 4
COMPACT = True
IDLE = "chr_wpn_cannon_2h_idle"
LINE = "chr_atk_cannon_2h_line"
CONE = "chr_atk_cannon_2h_cone"
ARC = "chr_atk_cannon_2h_arc"
LABELS = {IDLE: "重弩肩扛待機", LINE: "重弩直射", CONE: "重弩散射", ARC: "重弩曲射"}
LENGTHS = {IDLE: 60, LINE: 34, CONE: 34, ARC: 36}
SOURCE = OUT.parent / "motion603/body"


def config(k, x):
    return "heavy", {}


def camera(js):
    return (
        rig.detail(
            js,
            "609",
            "...(clip.endsWith('idle')?[0,8,16,24,32,40,48,54,n-1]:[0,4,8,12,14,15,16,17,18,19,20,21,22,24,26,29,n-1])",
        )
        .replace(
            "[-1.65,.3,3],[-3,.6,0],[2,.55,2],[-2,1.4,1.5]",
            "[-1.64,.46,3],[-3,.4,.16],[1.95,-1,1.21],[-2.41,-.62,.55]",
        )
        .replace("side?.175:1.31", "side?.171:1.38")
    )


def create(study):
    OUT.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=OUT) as folder:
        for k, n in LENGTHS.items():
            shared.checked(SOURCE, folder, k, n)
        rig.build(
            study,
            prev,
            "609",
            "606 · 飛牌、拋珠與投方塊",
            "609 · 重弩肩扛與射擊",
            {"heavy": tools.geometry()},
            config,
            Path(folder),
            [],
            213,
            substeps=SUBSTEPS,
        )


def report():
    rows = {}
    info = json.loads((SOURCE / "events.json").read_bytes())
    for k in LABELS:
        frames = json.loads((OUT / "views" / (k + ".json")).read_bytes())["frames"]
        require(all(list(f["objects"]) == ["heavy"] for f in frames), "one heavy")
        m = (
            np.array([f["objects"]["heavy"] for f in frames])
            .reshape(-1, 4, 4)
            .transpose(0, 2, 1)
        )
        tip = m[:, :3, 3] + m[:, :3, :3] @ info[k]["muzzle_local_m"]
        a = m[:, :3, 2]
        require(
            np.allclose(tip, np.array(info[k]["muzzle_world_m_30"])[:-1], atol=1e-5)
            and np.allclose(a, np.array(info[k]["unit_forward_30"])[:-1], atol=1e-5),
            "muzzle",
        )
        cue = info[k]["attack"]
        if cue is None:
            continue
        i = cue["frame_30"]
        require(
            i == (18 if k == ARC else 16)
            and np.allclose(tip[i], cue["muzzle_world_m"], atol=1e-5)
            and np.allclose(a[i], cue["direction"], atol=1e-5)
            and a[i, 2] > 0.85,
            "aim",
        )
        rows[k] = dict(
            frame=i,
            muzzle=tip[i].tolist(),
            direction=a[i].tolist(),
            pitch=float(np.degrees(np.arcsin(a[i, 1]))),
        )
        print(k, rows[k])
    (OUT / "aim.json").write_text(json.dumps(rows, indent=2))


if __name__ == "__main__":
    rig.run(sys.modules[__name__], config, camera, create)
    if "--preview" in sys.argv:
        report()
