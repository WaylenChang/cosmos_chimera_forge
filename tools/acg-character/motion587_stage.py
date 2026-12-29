"""Shielded sweep with an authored target. Share the existing sword and shield geometry."""

import sys
import json
import motion530_stage as axes
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
import motion586_stage as prev
import motion466_stage as rig
import motion543_prop as tools
from motion430_stage import ENTRY as ENTRY, require

STAGE = prev.STAGE.with_name("motion587")
OUT = prev.OUT.with_name("motion587")
META = STAGE / "587.json"
PORT = 19399
URL = f"http://127.0.0.1:{PORT}"
SUBSTEPS = 4
COMPACT = True
KEY = "chr_atk_sword_shield_guard_sweep"
LABELS = {KEY: "持盾橫掃"}
LENGTHS = {KEY: 26}
SOURCE = OUT.parent / "motion578/body"


def config(key, x):
    return "sword", {}


def camera(js):
    return (
        rig.detail(js, "587", "0,4,6,8,9,10,11,12,13,14,15,16,18,20,22,n-1")
        .replace(
            "[-1.65,.3,3],[-3,.6,0],[2,.55,2],[-2,1.4,1.5]",
            "[-1.2,.7,3],[-3,.3,.46],[-2.5,-.5,-.5],[-1.7,-.64,-1]",
        )
        .replace("side?.175:1.31", "side?.155:1.52")
        .replace(
            "eye.lookAt(center);",
            "if(row===2){eye.near=eye.position.distanceTo(center)-.096;eye.updateProjectionMatrix()} eye.lookAt(center);",
        )
    )


def bind(inject):
    start = inject.index("const props587=") + len("const props587=")
    data, end = json.JSONDecoder().raw_decode(inject[start:])
    require(set(data.pop("parts")) == {"sword", "shield"}, "parts")
    inject = (
        inject[:start]
        + json.dumps(data, allow_nan=False, separators=(",", ":"))
        + inject[start + end :]
    )
    inject = inject.replace(
        "props587.parts[k]", "(props548.parts[k]||props530.parts[k])"
    )
    return axes.bind_pair(inject, "587", SOURCE, LENGTHS).replace(
        "const obj=kit.axe;", "const obj=kit.sword;"
    )


def create(study):
    OUT.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=OUT) as folder:
        for key, n in LENGTHS.items():
            axes.checked(SOURCE, folder, key, n)
        rig.build(
            study,
            prev,
            "587",
            "586 · 軍旗展開",
            "587 · 持盾橫掃",
            tools.geometry(),
            config,
            Path(folder),
            [],
            213,
            customize=bind,
            substeps=SUBSTEPS,
        )


def check_left():
    stats = {}
    for key in LABELS:
        frames = json.loads((OUT / "views" / (key + ".json")).read_bytes())["frames"]
        m = (
            np.array([f["objects"]["shield"] for f in frames])
            .reshape(-1, 4, 4)
            .transpose(0, 2, 1)
        )
        with np.load(OUT / (key + ".npz")) as pose:
            error = np.max(abs(m[:, :3, 3] - pose["left_origin"][:-1:SUBSTEPS]))
            rot = np.max(abs(m[:, :3, :3] - pose["left_rotation"][:-1:SUBSTEPS]))
            hip = np.array([f["joints"]["Hips"][:3] for f in frames])
            z = hip[:, 2] - hip[0, 2]
            expected = pose["hip"][:-1:4, 2] - pose["hip"][0, 2]
            require(np.max(abs(expected - z)) < 0.0001, "hip travel")
            stats[key] = dict(
                left_error_m=float(error),
                rotation_max=float(rot),
                travel_error_m=float(np.max(abs(expected - z))),
            )
            if "impact" in pose:
                sword = (
                    np.array([f["objects"]["sword"] for f in frames])
                    .reshape(-1, 4, 4)
                    .transpose(0, 2, 1)
                )
                event = 12
                hit = sword[event, :3, 3] + sword[event, :3, :3] @ tools.TIP
                require(np.linalg.norm(hit - pose["impact"]) < 1e-5, "sword tip")
                tip = sword[:, :3, 3] + sword[:, :3, :3] @ tools.TIP
                velocity = (tip[13] - tip[11]) * 15
                require(velocity[0] > 5 and hit[2] > 1, "sweep direction")
                stats[key].update(tip12=hit.tolist(), velocity=velocity.tolist())
            print("Shield", error, rot)
            require(error < 1e-5 and rot < 1e-4, "left shield transform")
    (OUT / "shield.json").write_text(json.dumps(stats, indent=2))


if __name__ == "__main__":
    rig.run(sys.modules[__name__], config, camera, create)
    if "--preview" in sys.argv:
        check_left()
