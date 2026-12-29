"""Paired-hand 801 draw and sweep. Use the calibrated forward grip on both handle sizes."""

import copy
from unittest.mock import patch
from pathlib import Path

import numpy as np
import torch as t
from scipy.interpolate import PchipInterpolator as Curve
from motion791_body import rig, rot, tr, mv
from motion794_stage import read

OUT = Path(__file__).resolve().parents[2] / "Art/_incoming/motion801/heavy"


def solve(kind):
    # The tool tip trails past the right flank. Rotate the torso first, then
    # lift the shaft and unfold the elbows into the transverse cutting plane.
    n = 54
    f = np.arange(n * 4 + 1) / 4
    carry = [-59, 12, 5, 2, -0.197, 0.974, 0.169, -116, 103, 0, 90]
    keys = np.array(
        [
            [0, *carry],
            [6, *carry],
            [11, -58, 15, 5, 3, -0.203, 0.994, 0.183, -111, 94, 0, 90],
            [16, -52, 12, 7, 4, -0.221, 1.083, 0.196, -96, 80, 0, 90],
            [21, -32, 12, 5, 6, -0.182, 1.138, 0.24, -68, 84, 0, 90],
            [26, 12, 14, 0, 5, -0.012, 1.094, 0.41, -2, 87, 0, 90],
            [29, 26, 16, -4, 4, 0.093, 1.076, 0.383, 22, 89, 0, 90],
            [34, 29, 19, -2, 3, 0.12, 1.005, 0.34, 30, 83, 0, 87],
            [41, 3, 16, 1, 4, -0.051, 1.104, 0.29, -22, 56, -9, 28],
            [48, -39, 14, 1, 3, -0.21, 1.058, 0.174, -103, 87, 0, 82],
            [54, *carry],
        ]
    )
    controls = Curve(keys[:, 0], keys[:, 1:])(f)
    x = np.c_[0 * f, 0.745 + 0 * f, 0 * f, controls]
    plan = x, f, 1, 0, 0 * f, 0 * f, 0 * f, "sweep"
    rig.B, rig.inv, rig.par, rig.core = rig.bind()
    fit = copy.deepcopy(read(rig.OUT / "fit.json"))
    if kind == "hammer":
        for side, sign in (("Left", 1), ("Right", -1)):
            g = fit["grips"]["sword"][side] = fit["grips"]["hammer"][side]
            g["center"][1] = -0.068 * sign
    limit = rig.limit
    chest = t.tensor(tr(rot("y", x[:, 3]) @ rot("x", x[:, 4]) @ rot("z", x[:, 5])))

    def joints(a, e, w, h, s):
        d = t.linalg.vector_norm(w - a, dim=1)
        elbow = mv(chest, e - a)
        extra = t.relu(
            0.047
            - s * elbow[:, 0]
            - t.relu(elbow[:, 1] - 0.035)
            - 0.5 * t.relu(elbow[:, 2] - 0.155)
        )
        forearm = t.nn.functional.normalize(w - e)
        u = t.nn.functional.normalize(e - a)
        aim = h[:, :, 0] * s
        cross = t.linalg.cross(aim, forearm)
        dot = (aim * forearm).sum(1)
        v = h[:, :, 2]
        lifted = (
            v
            + t.linalg.cross(cross, v)
            + t.linalg.cross(cross, t.linalg.cross(cross, v)) / (1 + dot[:, None])
        )
        normal = t.nn.functional.normalize(t.linalg.cross(forearm, u))
        neutral = (t.linalg.cross(forearm, normal) * lifted).sum(1)
        turn = 2800 * t.relu(0.11 - neutral).square().sum()
        bend = 8800 * t.relu(0.76 - dot).square().sum()
        return (
            turn
            + bend
            + limit(a, e, w, h, s)
            + 3e6 * t.relu(d - 0.365).square().sum()
            + 9e5 * extra.square().sum()
        )

    yaw, pitch = controls[:, 7], controls[:, 8]
    shaft = t.tensor((rot("y", yaw) @ rot("x", pitch))[:, :, 1])
    weight = t.tensor(
        np.interp(
            f,
            [0, 8, 14, 20, 24, 30, 36, 41, 48, 54],
            [645, 645, 215, 180, 590, 590, 130, 35, 185, 645],
        )
    )

    def shape(o, m):
        butt = o - 0.17 * m[:, :, 1]
        loss = (weight * (m[:, :, 1] - shaft).square().sum(1)).sum()
        loss += (
            2e4
            * t.relu(0.187 - t.linalg.vector_norm(butt[:, [0, 2]], dim=1))
            .square()
            .sum()
        )
        loss += 170 * (m[90:122, :, 2] - t.tensor([1.0, 0.0, 0.0])).square().sum()
        loss += 3800 * t.relu(0.218 + o[:27, 0]).square().sum()
        return loss

    name = "_reach_" + kind
    with patch.multiple(
        rig,
        limit=joints,
        fit=fit,
        create=True,
        SPEC={name: ("sword", n, 26)},
        OUT=OUT,
        plan=lambda _: plan,
    ):
        rig.solve(name, path_cost=shape)
    q = dict(np.load(OUT / (name + ".npz")))
    print(
        kind,
        np.round(
            np.c_[
                f,
                q["origin"] - q["hip"],
                q["rotation"][:, :, 1],
                q["rotation"][:, :, 2],
            ][:72:16],
            3,
        ),
    )


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for kind in ["hammer", "sword"]:
        solve(kind)
