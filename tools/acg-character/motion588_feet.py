"""Verify the support soles and ankle angles on the 240 Hz midpoint grid."""

import json
import numpy as np
from scipy.spatial.transform import Rotation as R
from motion588_body import (
    OUT,
    BASE,
    SRC,
    CLIPS,
    KEY,
    tr,
    mv,
    unit,
    read,
    check,
    stride,
    support,
    profile,
)
from motion562_sync import traces
from motion434_screen import fk, skin_mesh


def bounds(x):
    return [round(float(x.min()), 6), round(float(x.max()), 6)]


def run():
    _, doc, arr = read(SRC / "amemori_sumiha.glb")
    names, x, _, _, _, j, w = skin_mesh(doc, arr)
    core = json.loads((BASE / "motion429/rig.json").read_bytes())["core"]
    out = {}
    for clip in CLIPS:
        seq = dict(np.load(OUT / f"{clip}_{4 * max(KEY[clip]) + 1}.npz"))
        q = traces(seq, core)
        m, d = fk(doc, arr, q)
        out[clip] = {"samples": len(q["time"])}
        for side, s in [("Left", 1), ("Right", -1)]:
            sole = (x[:, 1] < 0.06) & (s * x[:, 0] > 0)
            labels = np.array(names)[j[sole]]
            foot = side + "Foot"
            check(np.all((labels == foot) | (w[sole] == 0)), "Rigid sole")
            F = d[foot]
            y = (F[:, 1, :3] @ x[sole].T + F[:, 1, 3:4]).min(1)
            D = F[:, :3, :3]
            upper, knee, ankle = [
                m[side + b][:, :3, 3] for b in ("UpperLeg", "LowerLeg", "Foot")
            ]
            flex = np.rad2deg(
                np.arccos((unit(knee - upper) * unit(ankle - knee)).sum(1).clip(-1, 1))
            )
            axis = mv(tr(D), unit(knee - ankle))
            pitch = np.rad2deg(np.arctan2(axis[:, 2], axis[:, 1]))
            tilt = np.rad2deg(np.arctan2(axis[:, 0], axis[:, 1]))
            yaw = R.from_matrix(tr(D) @ d[side + "LowerLeg"][:, :3, :3]).as_euler(
                "yxz", degrees=True
            )[:, 0]
            advance, lift = stride(clip, np.arange(len(y)) / 8, s)
            planted = lift < 1e-6
            planned, _ = support(
                clip, np.arange(len(y)) / 8, s, profile(doc, arr), x, side
            )
            drift = np.linalg.norm(ankle - planned, axis=1) * 1000
            result = out[clip][side] = dict(
                knee_flexion_deg=bounds(flex),
                sagittal_deg=bounds(pitch),
                lateral_deg=bounds(tilt),
                lower_leg_yaw_deg=bounds(yaw),
                floor_mm=bounds(y[planted] * 1000),
                support_drift_mm=bounds(drift[planted]),
                ankle_error_mm=bounds(drift),
                lift_mm=bounds(y * 1000),
            )
            print(clip[-4:], side, *result.values())
    (OUT.parent / "feet.json").write_text(json.dumps(out, indent=2), encoding="utf8")


if __name__ == "__main__":
    run()
