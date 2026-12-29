"""Single axe and shield. Only mount the tools used by the current clip."""

import sys
import json
import motion530_stage as axes
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
import motion541_stage as prev
import motion466_stage as rig
import motion525_prop as tools
from motion430_stage import ENTRY as ENTRY, require

STAGE = prev.STAGE.with_name("motion542")
OUT = prev.OUT.with_name("motion542")
META = STAGE / "542.json"
PORT = 19354
URL = f"http://127.0.0.1:{PORT}"
SUBSTEPS = 4
COMPACT = True
FRONT = "chr_atk_axe_1h_front"
DASH = "chr_atk_axe_1h_dash"
LABELS = {FRONT: "右斧左盾正劈", DASH: "右斧左盾衝鋒"}
LENGTHS = {FRONT: 26, DASH: 28}
SOURCE = OUT.parent / "motion535/body"
config = axes.config


def camera(js):
    return (
        rig.detail(js, "542", "0,4,7,9,10,11,12,13,14,16,19,22,n-1")
        .replace(
            "[-1.65,.3,3],[-3,.6,0],[2,.55,2],[-2,1.4,1.5]",
            "[-1.2,.7,3],[-3,.3,.46],[2.9,-.48,-.4],[-1,-.64,2.4]",
        )
        .replace("side?.175:1.31", "side?.155:1.42")
        .replace(
            "eye.lookAt(center);",
            "if(row===2){eye.near=eye.position.distanceTo(center)-.096;eye.updateProjectionMatrix()} eye.lookAt(center);",
        )
    )


def bind(inject):
    # The same project meshes already live in the combined parent. Store only the new clip bindings.
    marker = "const props542="
    start = inject.index(marker) + len(marker)
    data, end = json.JSONDecoder().raw_decode(inject[start:])
    require(set(data.pop("parts")) == {"axe", "shield"}, "parts")
    result = (
        inject[:start]
        + json.dumps(data, allow_nan=False, separators=(",", ":"))
        + inject[start + end :]
    )
    result = result.replace("props542.parts[k]", "props530.parts[k]")
    return axes.bind_pair(result, "542", SOURCE, LENGTHS)


def create(study):
    OUT.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=OUT) as folder:
        for key, n in LENGTHS.items():
            axes.checked(SOURCE, folder, key, n)
        rig.build(
            study,
            prev,
            "542",
            "541 · 夥伴餵食",
            "542 · 斧盾正劈與衝鋒",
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
            axe = (
                np.array([f["objects"]["axe"] for f in frames])
                .reshape(-1, 4, 4)
                .transpose(0, 2, 1)
            )
            point = pose["rotation"][48].T @ (pose["impact"] - pose["origin"][48])
            hit = axe[12, :3, 3] + axe[12, :3, :3] @ point
            require(np.linalg.norm(hit - pose["impact"]) < 0.00001, "hit")
            stats[key] = dict(
                left_error_m=float(error),
                rotation_max=float(rot),
                hit12=hit.tolist(),
                travel_error_m=float(np.max(abs(expected - z))),
            )
            print("Shield", error, rot)
            require(error < 1e-5 and rot < 1e-4, "left shield transform")
    (OUT / "shield.json").write_text(json.dumps(stats, indent=2))


if __name__ == "__main__":
    rig.run(sys.modules[__name__], config, camera, create)
    if "--preview" in sys.argv:
        check_left()
