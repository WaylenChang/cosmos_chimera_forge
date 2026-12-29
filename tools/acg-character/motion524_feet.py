"""Audit 428 boot support in the 30 Hz clips and at 240 Hz interpolation samples."""

import json
import numpy as np
from scipy.spatial.transform import Rotation as R, Slerp
from motion524_body import (
    OUT,
    CLIPS,
    IDLE,
    DASH,
    TRAVEL,
    SRC,
    read,
    tr,
    mv,
    unit,
    check,
)
from motion434_screen import fk, skin_mesh


def bounds(x):
    return [float(x.min()), float(x.max())]


def run(doc, arr, clip):
    names, x, n, c, faces, j, w = skin_mesh(doc, arr)
    q = dict(np.load(OUT / (clip + ".npz")))
    root = dict(np.load(OUT.parent / (clip + "_root.npz")))
    check(np.array_equal(root["time"], q["time"]), "Time base")
    travel = root["displacement"]
    check(
        not travel[:, :2].any()
        and (np.diff(travel[:, 2]) >= 0).all()
        and travel[0, 2] == 0
        and abs(travel[-1, 2] - (TRAVEL if clip == DASH else 0)) < 1e-7,
        "Travel",
    )
    check(np.linalg.norm(q["hip"][-1] - q["hip"][0] - travel[-1]) < 1e-6, "Root split")
    check(
        np.linalg.norm(q["origin"][-1] - q["origin"][0] - travel[-1]) < 1e-6,
        "Socket split",
    )
    t = q["time"]
    u = np.arange((len(t) - 1) * 8 + 1) / 240
    dense = {
        b: Slerp(t, R.from_quat(a))(u).as_quat()
        for b, a in q.items()
        if a.shape == (len(t), 4)
    }
    dense.update(time=u, hip=np.stack([np.interp(u, t, c) for c in q["hip"].T], axis=1))
    pose, d = fk(doc, arr, dense)
    evidence = {
        "motion": clip,
        "net_displacement_m": travel[-1].tolist(),
        "support": "fixed soles or front boot pivots, 428 Fitting surface, no secondary garment displacement",
        "axes": "Ankle angles in degrees, tibia relative to foot axes and shin yaw relative to foot (extrinsic yxz).",
        "body_keys": len(t),
        "dense_samples": len(u),
    }
    floors = []
    for side, sign in [("Left", 1), ("Right", -1)]:
        foot = side + "Foot"
        lo = side + "LowerLeg"
        sole = (x[:, 1] < 0.060) & (x[:, 0] * sign > 0)
        labels = np.asarray(names)[j[sole]]
        check(np.all((labels == foot) | (w[sole] == 0)), "Rigid sole expected")
        B = d[foot]
        v = x[sole]
        y = np.min(B[:, 1, :3] @ v.T + B[:, 1, 3:4], axis=1)
        floors.append(y)
        pivot = v[v[:, 2].argmax()]
        p = B[:, :3, :3] @ pivot + B[:, :3, 3]
        thigh, knee, ankle = [
            pose[side + b][:, :3, 3] for b in ("UpperLeg", "LowerLeg", "Foot")
        ]
        a = mv(tr(B[:, :3, :3]), unit(knee - ankle))
        pitch = np.degrees(np.arctan2(a[:, 2], a[:, 1]))
        side_angle = np.degrees(np.arctan2(a[:, 0], a[:, 1]))
        yaw = R.from_matrix(tr(B[:, :3, :3]) @ d[lo][:, :3, :3]).as_euler(
            "yxz", degrees=True
        )[:, 0]
        knee_flex = np.degrees(
            np.arccos((unit(knee - ankle) * unit(thigh - knee)).sum(1).clip(-1, 1))
        )
        spans = (
            [(0, len(t) - 1)]
            if clip == IDLE
            else ([(0, 4), (15, 27)] if side == "Left" else [(0, 9), (22, 27)])
        )
        stats = []
        for first, last in spans:
            use = slice(8 * first, 8 * last + 1)
            drift = np.linalg.norm((p[use] - p[use][0])[:, [0, 2]], axis=1) * 1000
            stats.append(
                {
                    "key_range": [first, last],
                    "sole_mm_240Hz": bounds(y[use] * 1000),
                    "horizontal_support_drift_mm_240Hz": float(drift.max()),
                    "horizontal_support_drift_mm_30Hz": float(drift[::8].max()),
                }
            )
            check(drift[::8].max() < 0.001, "Support keys")
        evidence[side] = dict(
            contacts=stats,
            sole_mm_30Hz=np.round(y[::8] * 1000, 5).tolist(),
            sole_mm_240Hz=bounds(y * 1000),
            ankle_sagittal=bounds(pitch),
            ankle_lateral=bounds(side_angle),
            shin_to_foot_yaw=bounds(yaw),
            knee_flexion=bounds(knee_flex),
        )
        check(
            y[::8].min() > -1e-6
            and max(abs(side_angle)) < 15
            and max(abs(pitch)) < 33
            and max(abs(yaw)) < 19
            and min(knee_flex) > 0,
            "Ankle or sole",
        )
        print(clip, side, bounds(y * 1000), stats)
    floor = np.min(floors, axis=0)
    lift = np.maximum(0.0, -floor)
    lift[::8] = 0
    check(
        abs(lift.max()) < 0.0021 and (floor + lift).min() > -1e-6, "Support refinement"
    )
    evidence["optional_recovery"] = {
        "file": clip + "_lift.npz",
        "usage": "Add linearly interpolated lift to both hip Y and spear socket Y exactly once. Only required when playing between 30 Hz keys. Exclude if the controller has floor correction.",
        "peak_mm": float(lift.max() * 1000),
        "minimum_sole_with_lift_mm": float((floor + lift).min() * 1000),
    }
    np.savez(OUT.parent / (clip + "_lift.npz"), time=u, lift=lift)
    (OUT.parent / (clip + "_feet.json")).write_text(
        json.dumps(evidence, indent=2), encoding="utf8"
    )


if __name__ == "__main__":
    _, doc, arr = read(SRC / "amemori_sumiha.glb")
    for k in CLIPS:
        run(doc, arr, k)
