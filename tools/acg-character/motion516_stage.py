"""Play the new two-hand studies with a separate high-rate prop clock."""

import sys
import json
import numpy as np
import shutil
import motion510_stage as prev

import motion466_stage as rig
import motion512_prop as spear

from functools import partial
from motion430_stage import ENTRY as ENTRY, require

STAGE = prev.STAGE.with_name("motion516")
OUT = prev.OUT.with_name("motion516")
META = STAGE / "516.json"
PORT = 19328
URL = f"http://127.0.0.1:{PORT}"
LABELS = {
    "chr_atk_spear_2h_front": "長槍直刺",
    "chr_atk_spear_2h_sweep": "長槍橫掃",
    "chr_atk_spear_2h_ranged": "長槍能量投射",
}
SOURCE = OUT / "source"


def config(k, x):
    return "spear", {}


def camera(js):
    return (
        rig.detail(js, "516", "0,4,6,9,11,12,13,14,15,16,19,22,n-1")
        .replace(
            "[-1.65,.3,3],[-3,.6,0],[2,.55,2],[-2,1.4,1.5]",
            "[-1.6,.65,3],[3,.5,.2],[1.3,1,2],[-2,.3,.4]",
        )
        .replace("side?.175:1.31", "side?.164:1.76")
        .replace(
            "const center=side?at(side+'MiddleProximal'):focus;",
            "const center=side?at(side+'MiddleProximal'):focus.clone();if(!side){center.z+=.35;center.y+=.05}",
        )
    )


def directions():
    targets = json.loads((SOURCE / "targets.json").read_bytes())
    report = {}
    for k in LABELS:
        frames = json.loads((OUT / "views" / (k + ".json")).read_bytes())["frames"]
        t = targets[k]
        i = t["frame"]
        require(i == (12 if k.endswith("front") else 14), "event")
        m = (
            np.array([f["objects"]["spear"] for f in frames])
            .reshape(-1, 4, 4)
            .transpose(0, 2, 1)
        )
        tip = m[:, :3, 3] + m[:, :3, 1] * t["blade_y_m"]
        axis = m[i, :3, 1]
        ray = np.array(t["aim_target_m"]) - tip[i]
        require(
            np.linalg.norm(tip[i] - t["actor_space_m"]) < 1e-5
            and np.linalg.norm(axis - t["direction"]) < 1e-4
            and axis[2] > 0.88,
            "tip or direction",
        )
        if k.endswith("ranged"):
            require(
                t["mark"] == "ev_spawn_fx" and np.linalg.norm(ray - 3 * axis) < 1e-4,
                "project",
            )
        else:
            require(t["mark"] == "ev_hit" and np.linalg.norm(ray) < 1e-5, "hit")
        report[k] = dict(
            event=t["mark"],
            frame=i,
            tip=tip[i].tolist(),
            speed_mps=((tip[i + 1] - tip[i - 1]) * 15).tolist(),
            axis=axis.tolist(),
            aim=t["aim_target_m"],
        )
    (OUT / "direction.json").write_text(json.dumps(report, indent=2))


def create(study):
    SOURCE.mkdir(parents=True, exist_ok=True)
    for k in LABELS:
        src = OUT.parent / "motion512/body"
        for suffix in (".npz", "_prop.npz"):
            f = src / (k + suffix)
            dst = SOURCE / (k + suffix)
            if dst.exists():
                require(dst.read_bytes() == f.read_bytes(), str(f))
            else:
                shutil.copyfile(f, dst)
    shutil.copyfile(src.parent / "targets.json", SOURCE / "targets.json")
    rig.build(
        study,
        prev,
        "516",
        "510 · 重錘",
        "516 · 長槍",
        {"spear": spear.geometry()},
        config,
        SOURCE,
        [],
        213,
        customize=partial(prev.resample, tag="516", source=SOURCE),
    )


if __name__ == "__main__":
    rig.run(sys.modules[__name__], config, camera, create)
    if "--preview" in sys.argv:
        directions()
