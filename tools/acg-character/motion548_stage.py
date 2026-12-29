"""Sword and shield including a single baked forward step."""

import sys
import json
import motion530_stage as axes
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
import motion547_stage as prev
import motion466_stage as rig
import motion543_prop as tools
from motion430_stage import ENTRY as ENTRY, require

STAGE = prev.STAGE.with_name("motion548")
OUT = prev.OUT.with_name("motion548")
META = STAGE / "548.json"
PORT = 19360
URL = f"http://127.0.0.1:{PORT}"
SUBSTEPS = 4
COMPACT = True
DASH = "chr_atk_sword_1h_dash"
BLOCK = "chr_wpn_sword_1h_block"
IDLE = "chr_wpn_sword_1h_idle"
LABELS = {DASH: "單手劍衝刺上挑", BLOCK: "劍盾架防", IDLE: "右劍左盾待機"}
LENGTHS = {DASH: 26, BLOCK: 28, IDLE: 60}
SOURCE = OUT.parent / "motion543/body"


def config(key, x):
    return "sword", {}


def camera(js):
    return (
        rig.detail(
            js,
            "548",
            "...(clip.endsWith('idle')?[0,7,14,21,28,35,42,49,n-1]:[0,4,7,9,10,11,12,13,14,16,19,22,n-1])",
        )
        .replace(
            "[-1.65,.3,3],[-3,.6,0],[2,.55,2],[-2,1.4,1.5]",
            "[-1.2,.7,3],[-3,.3,.46],[2.9,-.48,-.4],[-1,-.64,2.4]",
        )
        .replace("side?.175:1.31", "side?.155:1.52")
        .replace(
            "eye.lookAt(center);",
            "if(row===2){eye.near=eye.position.distanceTo(center)-.096;eye.updateProjectionMatrix()} eye.lookAt(center);",
        )
    )


def bind(inject):
    start = inject.index("const props548=") + len("const props548=")
    data, end = json.JSONDecoder().raw_decode(inject[start:])
    if all(
        np.array_equal(x, y)
        for x, y in zip(
            axes.tools.geometry()["shield"], tools.geometry()["shield"], strict=True
        )
    ):
        data["parts"].pop("shield")
        inject = (
            inject[:start]
            + json.dumps(data, allow_nan=False, separators=(",", ":"))
            + inject[start + end :]
        )
        inject = inject.replace(
            "props548.parts[k]",
            "(k==='shield'?props530.parts.shield:props548.parts[k])",
        )
    return axes.bind_pair(inject, "548", SOURCE, LENGTHS).replace(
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
            "548",
            "547 · 手冊翻閱",
            "548 · 劍盾突刺與架防",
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
            if key == DASH:
                sword = (
                    np.array([f["objects"]["sword"] for f in frames])
                    .reshape(-1, 4, 4)
                    .transpose(0, 2, 1)
                )
                hit = sword[11, :3, 3] + sword[11, :3, :3] @ tools.TIP
                require(np.linalg.norm(hit - pose["impact"]) < 1e-5, "sword tip")
                stats[key]["tip11"] = hit.tolist()
            print("Shield", error, rot)
            require(error < 1e-5 and rot < 1e-4, "left shield transform")
    (OUT / "shield.json").write_text(json.dumps(stats, indent=2))


if __name__ == "__main__":
    rig.run(sys.modules[__name__], config, camera, create)
    if "--preview" in sys.argv:
        check_left()
