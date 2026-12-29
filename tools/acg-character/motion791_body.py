"""Amemori 790 derivative. Solve in a turning frame, then place on the ground plane."""

import os
import sys

os.environ["AMEMORI_STUDY"] = "790"
import numpy as np
import torch as t
from unittest.mock import patch
from scipy.interpolate import PchipInterpolator as Curve
import motion787_body as rig
import motion788_stage as base
from motion787_body import mv, rot, tr, ramp
from motion788_stage import read

REV = 793
REF = base.OUT.with_name("motion791")
OUT = base.OUT.with_name(f"motion{REV}")
SPIN = "chr_atk_sword_2h_whirlwind"
SPEC = {
    "chr_atk_sword_2h_front": ("sword", 72, 34),
    "chr_atk_sword_2h_dash": ("sword", 64, 29),
    "chr_atk_sword_2h_sweep": ("sword", 70, 33),
    "chr_atk_axe_hammer_2h_front": ("hammer", 78, 37),
    "chr_atk_axe_hammer_2h_sweep": ("hammer", 74, 35),
    "chr_atk_dash": ("hammer", 66, 30),
    "chr_atk_melee_front": ("hammer", 62, 29),
    "chr_atk_melee_sweep": ("hammer", 60, 28),
    SPIN: ("sword", 111, 71),
}


def design(k):
    kind, n, e = SPEC[k]
    spin = k == SPIN
    hammer = kind == "hammer"
    sweep = "sweep" in k or spin
    dash = "dash" in k
    ref = "sweep" if sweep else "slam" if hammer else "sword"
    signals = rig.fit["signals"][ref]["samples"]
    obs = read(REF / (ref + ".json"))["observations"]
    # Use only registered key observations for trunk inclination. Visibility is not an identity check.
    key = "28" if sweep else "60" if hammer else "34"
    prior = read(rig.OUT / (ref + ".json"))["observations"]
    common = set(prior) & set(obs)
    assert common and all(obs[i]["rgb"] == prior[i]["rgb"] for i in common)
    lean = min(22, abs(signals[key]["lean"]))
    f = np.arange(n * 4 + 1) / 4
    delta = e - (33 if spin else e)
    travel = (0.46 if hammer else 0.42) if dash else 0
    front = ramp(f, e * 0.18, e * 0.94)
    back = ramp(f, e + 6, n - 10)
    stride = travel * (front + back) / 2
    ready = (
        [0, 0.792, 0, 19, 10, 0, 3, -0.043, 1.13, 0.27, -24, 49, -23, 0]
        if hammer
        else [0, 0.8, 0, 6, 8, 0, 2, -0.054, 1.099, 0.337, -14, 38, -7, 2]
    )
    # Hips XYZ, chest yaw/flexion/bank, clavicle lift, grip XYZ, shaft yaw/pitch/bank and edge roll.
    if sweep:
        load = [
            -0.056,
            0.731,
            -0.045,
            -37 - lean,
            19,
            8,
            5,
            -0.256,
            1.19,
            0.185,
            -83,
            65,
            -9,
            78,
        ]
        drive = [
            -0.026,
            0.727,
            -0.012,
            -26,
            16,
            6,
            5,
            -0.238,
            1.145,
            0.255,
            -65,
            79,
            -7,
            85,
        ]
        hit = [
            0.014,
            0.713,
            0.032,
            30 if hammer else 12,
            19,
            1,
            5,
            -0.025,
            1.056,
            0.425,
            0,
            93,
            0,
            90,
        ]
        tail = [
            0.05,
            0.699,
            0.056,
            73 if hammer else 66,
            24,
            -7,
            2,
            0.254,
            0.929,
            0.271,
            72,
            107,
            9,
            96,
        ]
        brace = [0.046, 0.69, 0.042, 64, 25, -6, 2, 0.24, 0.88, 0.269, 73, 111, 10, 95]
        returnPose = [
            0.025,
            0.745,
            0.01,
            42,
            16,
            -3,
            2,
            0.11,
            0.922,
            0.345,
            31,
            83,
            6,
            52,
        ]
    elif hammer:
        load = [
            -0.053,
            0.786,
            -0.046,
            -12,
            3,
            7,
            19,
            -0.148,
            1.46,
            0.214,
            -16,
            -21 - lean,
            -29,
            0,
        ]
        drive = [
            -0.026,
            0.767,
            -0.006,
            9,
            9,
            5,
            18,
            -0.113,
            1.502,
            0.31,
            -10,
            -7,
            -23,
            0,
        ]
        hit = [0.024, 0.704, 0.05, 32, 29, -4, 8, -0.005, 1.033, 0.492, 6, 82, -5, 1]
        tail = [0.046, 0.632, 0.102, 47, 54, -7, 1, 0.026, 0.663, 0.518, 10, 136, -5, 2]
        brace = [0.044, 0.622, 0.095, 44, 56, -5, 0, 0.027, 0.64, 0.511, 10, 136, -6, 2]
        returnPose = [
            0.018,
            0.704,
            0.044,
            33,
            33,
            -4,
            2,
            -0.008,
            0.83,
            0.384,
            2,
            93,
            -6,
            4,
        ]
    else:
        load = [
            -0.048,
            0.786,
            -0.058,
            -21 - lean,
            2,
            7,
            19,
            -0.23,
            1.49,
            0.23,
            -25,
            -28,
            -24,
            0,
        ]
        drive = [
            -0.021,
            0.776,
            -0.012,
            -15,
            6,
            4,
            19,
            -0.14,
            1.54,
            0.315,
            -16,
            -6,
            -18,
            0,
        ]
        hit = [0.016, 0.714, 0.054, 13, 24, -2, 8, 0, 1.078, 0.525, 0, 84, 0, 1]
        tail = [0.048, 0.655, 0.095, 35, 45, -6, 2, 0.102, 0.723, 0.509, 14, 130, 1, 3]
        brace = [0.046, 0.646, 0.09, 33, 47, -5, 1, 0.116, 0.703, 0.499, 15, 129, 1, 3]
        returnPose = [
            0.028,
            0.722,
            0.028,
            26,
            25,
            -3,
            3,
            0.124,
            0.91,
            0.39,
            20,
            89,
            4,
            10,
        ]
    if hammer and sweep:
        tail = [0.032, 0.709, 0.032, 46, 20, -3, 4, 0.093, 1.06, 0.376, 24, 91, 6, 95]
        brace = [0.03, 0.699, 0.034, 45, 21, -3, 3, 0.097, 1.034, 0.378, 23, 96, 5, 94]
        returnPose = [
            0.015,
            0.752,
            0.016,
            29,
            17,
            -2,
            3,
            0.04,
            1.065,
            0.345,
            4,
            79,
            1,
            51,
        ]
    if hammer and not sweep:
        tail = [0.02, 0.617, 0.078, 31, 52, -4, 3, -0.037, 0.791, 0.501, 5, 106, -8, 0]
        brace = [0.02, 0.614, 0.074, 29, 53, -4, 2, -0.042, 0.787, 0.494, 3, 107, -9, 0]
        returnPose = [
            0.014,
            0.704,
            0.04,
            27,
            31,
            -2,
            3,
            -0.028,
            0.944,
            0.393,
            -4,
            82,
            -10,
            1,
        ]
    keys = [
        [0, *ready],
        [min(round((e - delta) * 0.56), e - 16 - delta), *load],
        [e - 11 - delta, *drive],
    ]
    if spin:
        keys += [
            [32, 0, 0.717, 0, -16, 14, 3, 6, -0.15, 1.12, 0.323, -42, 87, -4, 88],
            [51, 0, 0.715, 0, -12, 15, 3, 5, -0.122, 1.113, 0.35, -30, 90, -4, 89],
            [62, 0, 0.713, 0, -9, 16, 2, 5, -0.103, 1.09, 0.38, -24, 92, -2, 90],
        ]
    stop = e + (7 if sweep else 6)
    keys += [
        [e, *hit],
        [stop, *tail],
        [stop + 6, *brace],
        [round(n - 0.35 * (n - stop - 6)), *returnPose],
        [n, *ready],
    ]
    X = Curve([r[0] for r in keys], [r[1:] for r in keys])(f)
    # Eight alternating steps. In the local turning frame the support foot counter-rotates.
    yaw = (
        Curve([0, 22, 30, 60, 71, 78, n], [0, 0, 36, 282, 360, 373, 360])(f)
        if spin
        else f * 0
    )
    if hammer and sweep:
        yaw = Curve([0, e - 9, e, e + 9, e + 14, n], [0, -22, 3, 47, 48, 0])(f)
    heading = rot("y", yaw)

    def feet(s, ankle, shoe):
        if not spin:
            if hammer and sweep:
                return mv(tr(heading), ankle), rot("y", -0.43 * yaw) @ shoe
            return ankle, shoe
        leg = 0 if s == 1 else 1
        angle = 0 * f
        lift = 0 * f
        for j in range(leg, 8, 2):
            step = ramp(yaw, 45 * j, 45 * (j + 1))
            angle += step * (67.5 if j == 0 or j == 7 else 90)
            lift += 4 * step * (1 - step)
        # Replant at the starting stance before deceleration finishes.
        angle += (360 - angle[-1]) * ramp(f, 72 + leg * 8, 80 + leg * 8)
        lift += np.sin(np.pi * ramp(f, 72 + leg * 8, 80 + leg * 8)) ** 2
        offset = rot("y", angle - yaw)
        ankle[:, 1] += 0.065 * lift
        return mv(offset, ankle), offset @ shoe

    local = rig.hammer.mark("chr_atk_melee_front") if hammer else [0, 0.76, 0]

    def cost(o, M):
        p = o + M @ t.as_tensor(local, dtype=M.dtype)
        j = e * 4
        marker = p[j]
        target = [
            0,
            1.04 if sweep else 0.97 if hammer else 1.125,
            (0.835 if hammer else 1.15) + stride[j],
        ]
        # A forward target and a distinct end of travel. Keep the working face leading through contact.
        loss = 6500 * ((marker - t.tensor(target)) ** 2).sum()
        desired = t.tensor([1.0, 0.0, 0.0] if sweep else [0.0, -1.0, 0.0])
        loss = loss + 48 * ((M[j - 7 : j + 8, :, 2] - desired) ** 2).sum()
        first = stop * 4
        last = (stop + 6) * 4
        if sweep:
            loss += 420 * ((p[first:last, 0] - (0.365 if hammer else 0.84)) ** 2).sum()
            loss += 240 * ((p[first:last, 1] - (1.07 if hammer else 0.87)) ** 2).sum()
        else:
            bottom = p if hammer else o + M[:, :, 1] * 1.03775
            loss += (
                1700 * ((bottom[first:last, 1] - (0.40 if hammer else 0.12)) ** 2).sum()
            )
            loss += 25000 * t.relu(0.055 - bottom[:, 1]).square().sum()
            if hammer:
                loss += 1400 * (p[j : first + 45, 0] + 0.11).square().sum()
        if not hammer:
            # Keep the pommel outside the moving belt and lower spine, including the braking interval.
            belt = t.as_tensor(np.c_[X[:, 0], X[:, 1], X[:, 2] + stride])
            gap = o - 0.151 * M[:, :, 1] - belt
            if sweep:
                outward = 0.6 * gap[:, 0] + 0.8 * gap[:, 2]
                weight = t.as_tensor(ramp(f, e - 6, e + 2))
                loss += 36000 * (weight * t.relu(0.174 - outward).square()).sum()
                if spin:
                    loss += (
                        38
                        * (
                            t.as_tensor(ramp(f, 26, 35) * (1 - ramp(f, 58, 67)))
                            * (p[:, 1] - 1.28).square()
                        ).sum()
                    )
            else:
                loss += 45000 * t.relu(0.177 - gap[:, 2]).square().sum()
        loss += 7 * M[::4].diff(n=2, dim=0).square().sum()
        return loss

    return (
        (X, f, -1 if dash and hammer else 1, travel, front, back, stride, ref),
        cost,
        feet,
        heading,
    )


def solve(k):
    plan, cost, feet, heading = design(k)
    with (
        patch.object(rig, "OUT", OUT),
        patch.object(rig, "SPEC", SPEC),
        patch.object(rig, "plan", lambda _: plan),
    ):
        rig.solve(k, path_cost=cost, footwork=feet, heading=heading)
    source = "chr_atk_sword_2h_sweep" if k == SPIN else k
    q = dict(np.load(OUT / (k + ".npz")))
    with np.load(base.BODY / (source + ".npz")) as old:
        digits = [b for b in q if b.endswith(("Proximal", "Intermediate", "Distal"))]
        assert len(digits) == 30
        for b in digits:
            q[b] = np.tile(old[b][0], (len(q["time"]), 1))
    np.savez(OUT / (k + ".npz"), **q)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    rig.fit = read(rig.OUT / "fit.json")
    rig.B, rig.inv, rig.par, rig.core = rig.bind()
    for k in sys.argv[1:] or SPEC:
        solve(k)
