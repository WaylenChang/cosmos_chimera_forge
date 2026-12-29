"""Resolve the five video-based 610 designs from rest with an independent forearm constraint."""

import json
from hashlib import sha256
import sys
from pathlib import Path
import numpy as np
import torch as t
from scipy.spatial.transform import Rotation as R
import motion610_body as design
from motion434_screen import fk
from motion429_hands import SRC, MODEL, read, BASE, unit
from motion429_rig import require

OUT = BASE / "motion712"


def elbow_cost(shoulder, E, W, hand, s, ground=False):
    norm = t.nn.functional.normalize

    def dot(a, b):
        return (a * b).sum(1)

    f = norm(W - E)
    # Shortest-arc transport removes swing without artificially twisting the wrist.
    axis = hand[:, :, 0] * (s * 0.99951) - hand[:, :, 1] * 0.0313
    z = hand[:, :, 2]
    thumb = z - (axis + f) * (dot(f, z) / (1 + dot(axis, f)).clamp_min(0.2))[:, None]
    back = shoulder - E
    radial = norm(back - f * dot(f, back)[:, None])
    c = dot(radial, thumb)
    # Do not let a good wrist angle mask a reversed forearm.
    angle = t.atan2(t.linalg.cross(radial, thumb).mul(f).sum(1) * s, c)
    lateral = t.asin(dot(f, z).clamp(-0.999, 0.999))
    pace = angle.new_zeros(())
    for curve in (radial, f, norm(back), thumb):
        speed = t.linalg.vector_norm(curve.diff(dim=0), dim=1)
        pace = (
            pace
            + 1200 * t.relu(speed - 0.102).square().sum()
            + 110 * curve.diff(n=2, dim=0).square().sum()
        )
    if ground:
        pace = pace * 5 + 650 * angle.diff(n=2).square().sum()
    return (
        pace
        + (t.relu(-angle - (1.65 if ground else 1.49)) * 46).square().sum()
        + (t.relu(angle - 1.52) * 46).square().sum()
        + (t.relu(lateral.abs() - 0.29) * 57).square().sum()
        + (t.relu(0.922 - dot(f, axis)) * 69).square().sum()
        + 5 * angle.diff().square().sum()
    )


def measure(doc, arr):
    rows = {}
    for k in design.CLIPS:
        n = 4 * max(design.KEY[k]) + 1
        q = dict(np.load(design.OUT / f"{k}_{n}.npz"))
        m, d = fk(doc, arr, q)
        stats = {}
        for side, s in [("Left", 1), ("Right", -1)]:
            a, e, w = [m[side + b][:, :3, 3] for b in ["UpperArm", "LowerArm", "Hand"]]
            f = unit(w - e)
            radial = unit(a - e - f * np.sum(f * (a - e), 1)[:, None])
            thumb = d[side + "LowerArm"][:, :3, 2]
            proj = unit(thumb - f * (thumb * f).sum(1)[:, None])
            angle = np.degrees(
                np.arctan2(
                    (np.cross(radial, proj) * f).sum(1) * s, (radial * proj).sum(1)
                )
            )
            hand = d[side + "Hand"][:, :3, :3]
            axis = hand[:, :, 0] * s
            lateral = np.degrees(np.arcsin((f * hand[:, :, 2]).sum(1).clip(-1, 1)))
            bend = np.degrees(np.arccos((f * axis).sum(1).clip(-1, 1)))
            grip = q["origin"] + q["rotation"][:, :, 1] * design.prop.LEFT * s
            origin, palm = design.prop.palm(s)
            center = np.array([0.0, design.prop.LEFT * s, 0.0])
            actual = w + hand @ (palm.T @ (center - origin))
            drift = np.linalg.norm(grip - actual, axis=1) * 1e3
            stats[side] = [
                round(float(x), 4)
                for x in [
                    angle.min(),
                    angle.max(),
                    bend.max(),
                    abs(lateral).max(),
                    drift.max(),
                ]
            ]
        steps = {
            b: float(
                np.degrees(
                    (R.from_quat(v[1:]) * R.from_quat(v[:-1]).inv()).magnitude()
                ).max()
            )
            for b, v in q.items()
            if v.shape == (n, 4)
        }
        stats["step_max"] = max(steps.values())
        rows[k] = stats
        print(k, stats, flush=True)
    (design.OUT.parent / "angles.json").write_text(json.dumps(rows, indent=2))


if __name__ == "__main__":
    raw, doc, arr = read(SRC / "amemori_sumiha.glb")
    require(sha256(raw).hexdigest() == MODEL, "428")
    dest = sys.argv[1]
    require(Path(dest).name == dest and dest not in [".", ".."], "study")
    design.OUT = OUT / dest / "body"
    if "--measure" not in sys.argv:
        design.solve(doc, arr, elbow_cost)
    measure(doc, arr)
