"""Measure palm facing on the mounted 445 hand, using the observed wrist-to-knuckle fan."""

import json
import csv
import numpy as np
from scipy.spatial.transform import Rotation as R
from motion445_stage import OUT as CONTROL, STAGE, MODEL
from motion429_rig import require
from motion429_hands import read, rig
from motion430_free import intent, facing, phase
from motion432_extra import unit

OUT = CONTROL.parent / "motion463"


def main():
    measure(
        CONTROL,
        STAGE,
        OUT,
        [
            "command_attack",
            "command_point",
            "command_recall",
            "command_overload",
            "pet_xs",
            "pet_s",
            "pet_m",
            "pet_l",
            "pet_xl",
            "summon",
            "sup_self",
            "sup_ally",
            "revive_ally",
            "victory",
            "talk_gesture",
        ],
    )


def measure(control, stage, out, names):
    _, d, a = read(stage / MODEL)
    _, inv, _ = rig(d, a)
    bind = {k: np.linalg.inv(v)[:3, 3] for k, v in inv.items()}
    rows = []
    for name in names:
        clip = "chr_" + name
        data = json.loads((control / "views" / (clip + ".json")).read_bytes())
        require(data["bare"] and data["clip"] == clip, "pose")
        frames = data["frames"]
        t = np.arange(len(frames)) / 30

        def point(k):
            return np.array([f["joints"][k][:3] for f in frames])

        lateral = unit(point("LeftShoulder") - point("RightShoulder"))
        vertical = unit(point("UpperChest") - point("Spine"))
        front = unit(np.cross(lateral, vertical))
        body = np.stack([lateral, np.cross(front, lateral), front], axis=-1)
        for side, s in [("Left", 1), ("Right", -1)]:
            _, grip, mode = intent(name, side)
            w = phase(name, t, side, None)
            use = np.flatnonzero(w >= 0.9)
            if len(use) == 0:
                use = [int(np.argmax(w))]
            target = unit(np.array(facing(mode, s)))
            goal = (
                (body @ target)
                if mode in ("out", "in", "chest", "balance")
                else np.tile(target, (len(t), 1))
            )
            k = side + "Hand"
            knuckles = [
                side + g + "Proximal" for g in ["Index", "Middle", "Ring", "Little"]
            ]
            template = np.array([bind[b] - bind[k] for b in knuckles])
            observed = np.stack([point(b) - point(k) for b in knuckles], axis=1)
            errors = []
            normals = []
            residual = []
            for i, fan in enumerate(observed):
                r, res = R.align_vectors(fan, template)
                palm = r.apply([0, -1, 0])
                normals.append(palm)
                residual.append(res * 1000)
                errors.append(np.rad2deg(np.arccos(np.clip(palm @ goal[i], -1, 1))))
            rows.append(
                dict(
                    clip=clip,
                    side=side,
                    intent=grip,
                    facing=mode,
                    first=int(use[0]),
                    last=int(use[-1]),
                    median_deg=round(float(np.median(np.array(errors)[use])), 1),
                    peak_deg=round(float(np.max(np.array(errors)[use])), 1),
                    residual_mm=round(max(residual), 4),
                    normal=np.array(normals)[use].mean(0).round(3).tolist(),
                )
            )
    out.mkdir(exist_ok=True)
    with (out / "facing.csv").open("w", newline="") as file:
        wr = csv.DictWriter(file, fieldnames=list(rows[0]))
        wr.writeheader()
        wr.writerows(rows)
    for r in rows:
        if r["facing"] not in ("in", "balance"):
            print(
                r["clip"],
                r["side"][0],
                r["facing"],
                r["median_deg"],
                r["peak_deg"],
                r["normal"],
            )
    print("max residual mm", max(r["residual_mm"] for r in rows))


if __name__ == "__main__":
    main()
