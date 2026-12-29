"""Check all fingers, prop transitions, events, support and quaternion continuity."""

import json
import numpy as np
from scipy.spatial.transform import Rotation as R
from motion616_body import (
    evidence,
    require,
    OUT,
    SRC,
    h,
    read,
    DRAW,
    STOW,
    support,
    PchipInterpolator,
)
from motion616_prop import TIP, SLOT
from motion434_screen import fk
from motion430_fist import surface, deform, candidates, intersections


def run():
    _, doc, arr = read(SRC)
    keys = json.loads((h.BASE / "motion429/rig.json").read_bytes())["core"]
    hands = {s: surface(doc, arr, s) for s in h.SIDES}
    report = {}
    curves = {}
    for clip, c in evidence().items():
        q = dict(np.load(OUT / "body" / (clip + "_69.npz")))
        low = dict(np.load(OUT / "body" / (clip + "_18.npz")))
        curves[clip] = q
        require(
            all(
                np.array_equal(v, q[k][::4] if len(q[k]) == 69 else q[k])
                for k, v in low.items()
            ),
            "30 Hz",
        )
        m, d = fk(doc, arr, q)
        data = dict(events=c["events"])
        report[clip] = data
        jumps = {}
        for step in [1, 4]:
            out = {}
            for k in keys:
                r = R.from_quat(q[k])
                require(np.max(abs(np.linalg.norm(q[k], axis=1) - 1)) < 2e-6, "Quat")
                out[k] = float(
                    np.rad2deg((r[:-step].inv() * r[step:]).magnitude()).max()
                )
            jumps[120 // step] = dict(
                bone=max(out, key=out.get), degrees=max(out.values())
            )
        data["peak_local_step"] = jumps
        phase = np.arange(69) / 4
        if clip == STOW:
            phase = PchipInterpolator([0, 5, 11, 14, 17], [17, 11, 6, 3, 0])(phase)
        data["foot_error_mm"] = max(
            float(
                np.linalg.norm(
                    m[s + "Foot"][:, :3, 3]
                    - np.array(
                        [support(clip, t, 1 if s == "Left" else -1)[0] for t in phase]
                    ),
                    axis=1,
                ).max()
                * 1000
            )
            for s in h.SIDES
        )
        require(data["foot_error_mm"] < 0.001, "Support")
        grasp = q["closed"].astype(bool)
        slotted = phase <= 11
        shaft = q["origin"] + q["rotation"][:, :, 1] * TIP
        local = np.einsum("nji,nj->ni", q["left_rotation"], shaft - q["left_origin"])
        data["tip_in_sheath_local"] = local.tolist()
        require(np.max(abs(local[slotted][:, [0, 2]])) < 1e-6, "Sheath axis")
        require(np.max(abs(local[phase <= 6, 1] - TIP)) < 1e-6, "Dock axis")
        require(
            np.all(local[(phase >= 11) & slotted, 1] < SLOT), "Clearance before turn"
        )
        mat = m["RightHand"] @ q["mount"]
        data["grip_error_mm"] = float(
            np.max(np.linalg.norm(mat[grasp, :3, 3] - q["origin"][grasp], axis=1))
            * 1000
        )
        require(data["grip_error_mm"] < 0.001, "Grip")
        print(clip, jumps, data["foot_error_mm"], data["grip_error_mm"], flush=True)
        for side, (tri, labels, groups, pts) in hands.items():
            hits = {}
            for i in range(69):
                v = deform(groups, {k: d[k][i] for k in groups}, len(pts))
                cross = intersections(v, tri, labels, candidates(v, tri))
                if cross:
                    hits[str(i / 4)] = {str(k): int(v) for k, v in cross.items()}
            data[side] = hits
            print(side, hits, flush=True)
    for a, b in [(DRAW, STOW), (STOW, DRAW)]:
        require(
            all(
                (
                    abs(curves[a][k][-1] @ curves[b][k][0]) > 1 - 1e-6
                    if k in keys
                    else np.max(abs(curves[a][k][-1] - curves[b][k][0])) < 1e-6
                )
                for k in [
                    *keys,
                    "origin",
                    "rotation",
                    "left_origin",
                    "left_rotation",
                    "hip",
                ]
            ),
            "Seam",
        )
    (OUT / "kinematics.json").write_text(json.dumps(report, indent=1), encoding="utf8")
    require(
        not any(row[s] for row in report.values() for s in h.SIDES),
        "Finger intersections",
    )


if __name__ == "__main__":
    run()
