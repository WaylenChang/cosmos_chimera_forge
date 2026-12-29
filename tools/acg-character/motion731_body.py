"""Independent 646-projection controls for the 607 bind-space authoring solver."""

import csv
import json
import sys
from functools import lru_cache
from hashlib import sha256
from unittest.mock import patch

import numpy as np
from scipy.interpolate import PchipInterpolator
import motion607_body as author
from motion607_body import h, read, SRC, require, rot, degrees
from motion607_prop import geometry
from motion434_screen import fk

OUT = h.BASE / "motion731"
RAW = h.BASE / "motion646/observations.csv"
REF = h.BASE / "motion607/landmarks.json"
# Role is a design assignment. Camera wing is local to the frame.
# native phase, actor role, source, frame, wing, projection confidence
MAP = {
    "front_l": [
        (3, 0, 0, 24, "B", 0.21),
        (6, 0, 0, 27, "B", 0.38),
        (12, 0, 0, 33, "B", 0.26),
        (12, 1, 0, 33, "A", 0.16),
        (16, 1, 2, 4, "B", 0.15),
    ],
    "front_r": [
        (3, 0, 1, 28, "B", 0.22),
        (5, 0, 0, 42, "A", 0.35),
        (7, 0, 0, 45, "A", 0.20),
        (13, 0, 1, 40, "B", 0.23),
        (13, 1, 1, 40, "A", 0.12),
        (16, 1, 2, 4, "B", 0.17),
    ],
    "sweep_l": [
        (3, 1, 3, 5, "A", 0.25),
        (5, 0, 1, 44, "B", 0.31),
        (8, 0, 1, 48, "B", 0.29),
        (15, 0, 3, 20, "A", 0.33),
        (19, 1, 1, 68, "A", 0.18),
    ],
    "sweep_r": [
        (4, 0, 0, 39, "B", 0.24),
        (6, 0, 0, 42, "A", 0.37),
        (9, 0, 0, 48, "B", 0.21),
        (14, 0, 3, 20, "A", 0.32),
        (17, 1, 3, 25, "A", 0.25),
        (19, 0, 3, 30, "A", 0.21),
    ],
    "dash_l": [
        (4, 0, 0, 105, "B", 0.13),
        (6, 0, 0, 108, "B", 0.20),
        (10, 0, 0, 111, "B", 0.18),
        (12, 0, 0, 117, "B", 0.20),
        (12, 1, 0, 117, "A", 0.28),
        (15, 0, 0, 123, "B", 0.19),
        (15, 1, 1, 76, "A", 0.20),
    ],
    "dash_r": [
        (3, 0, 1, 48, "B", 0.28),
        (6, 0, 0, 105, "B", 0.16),
        (8, 0, 0, 108, "B", 0.17),
        (10, 0, 0, 111, "B", 0.20),
        (10, 1, 1, 68, "A", 0.22),
        (13, 0, 0, 117, "B", 0.20),
        (13, 1, 0, 117, "A", 0.31),
        (16, 0, 0, 123, "B", 0.21),
    ],
}


@lru_cache(None)
def read_observations():
    raw = json.loads(REF.read_bytes())
    require(raw["actor"] == h.MODEL, "source rig")
    with RAW.open(encoding="utf-8-sig") as f:
        rows = {
            (r["clip"], int(r["source"]), int(r["frame30"])): r
            for r in csv.DictReader(f)
            if r["clip"] in raw["catalog"]
        }
    for (k, s, i), r in rows.items():
        rows0 = raw["sources"][s]["observations"]
        require(
            any(v["frame"] == i and v["sha256"] == r["source_sha256"] for v in rows0),
            "source mismatch",
        )
        require(r["design_hand"].lower() == raw["catalog"][k]["hand"], "hand")
    return raw["catalog"], rows


def evidence():
    return read_observations()[0]


def support(clip, t, s):
    lead = s == (1 if clip.endswith("_l") else -1)
    z, y = 0.0, 0.0
    if "dash" in clip:
        a, b = (1.75, 8.75) if lead else (10.25, 17.75)
        u = np.clip((t - a) / (b - a), 0, 1)
        z = 0.435 * u * u * (3 - 2 * u)
        y = (0.054 if lead else 0.042) * np.sin(np.pi * u) ** 2
    return np.array([0.148 * s, 0.14345 + y, z]), rot(14 * s), y < 1e-6


def collect(clip):
    rows = read_observations()[1]
    curve = {}
    for key, arm, s, f, wing, weight in MAP[
        clip.removeprefix("chr_atk_").removeprefix("melee_")
    ]:
        r = rows[clip, s, f]
        require(r[wing + "_chain"] == "1", "blocked landmark")
        xy = np.array([np.fromstring(r[wing + "_" + k], sep=" ") for k in "SEW"])
        seg = np.diff(xy, axis=0)
        pitch = np.degrees(np.arctan2(-seg[:, 1], np.abs(seg[:, 0])))
        reach = xy[2] - xy[0]
        sw = np.degrees(np.arctan2(-reach[1], abs(reach[0])))
        bend = degrees(-seg[0], seg[1])
        curve[key, arm] = dict(
            source=s,
            frame=f,
            wing=wing,
            sides=r[wing + "_side"],
            quality=r["detail"],
            se=pitch[0],
            ew=pitch[1],
            sw=sw,
            elbow=bend,
            pitch=90 - float(r["belt_head_deg"]),
            w=weight,
        )
    return curve


# New controls. Each row uses normalized hip offsets and rotations in degrees,
# followed by two arm beams, forearm yaw/elevation, roll and wrist offsets.
def score(clip):
    start = [
        0,
        0.81,
        0,
        0,
        0,
        6,
        0,
        -66,
        -60,
        6,
        -25,
        12,
        21,
        1,
        66,
        -60,
        -6,
        -25,
        -12,
        21,
        -1,
    ]
    left = clip.endswith("_l")
    if "front" in clip:
        ctrl = {
            0: start,
            3: [
                0.023,
                0.793,
                -0.031,
                -11,
                -23,
                9,
                -5,
                -91,
                -38,
                -32,
                5,
                15,
                15,
                3,
                36,
                -48,
                -8,
                -11,
                -29,
                24,
                -2,
            ],
            6: [
                0.014,
                0.779,
                -0.002,
                -12,
                -27,
                9,
                -4,
                -79,
                -22,
                -9,
                18,
                22,
                16,
                8,
                48,
                -48,
                3,
                -21,
                -24,
                23,
                -3,
            ],
            9: [
                -0.028,
                0.768,
                0.075,
                11,
                17,
                13,
                -2,
                -10,
                -35,
                24,
                -11,
                15,
                31,
                22,
                89,
                -48,
                41,
                -34,
                -6,
                21,
                -4,
            ],
            12: [
                -0.035,
                0.758,
                0.096,
                19,
                37,
                16,
                2,
                26,
                -41,
                58,
                -33,
                13,
                34,
                4,
                114,
                -51,
                61,
                -40,
                -9,
                18,
                -4,
            ],
            16: [
                -0.022,
                0.784,
                0.042,
                9,
                20,
                11,
                3,
                -3,
                -55,
                32,
                -29,
                8,
                23,
                2,
                86,
                -51,
                18,
                -28,
                -11,
                17,
                -6,
            ],
            21: start,
        }
        if not left:
            ctrl[5] = [
                0.022,
                0.784,
                -0.024,
                -16,
                -31,
                8,
                -6,
                -92,
                -27,
                -24,
                13,
                13,
                14,
                4,
                36,
                -48,
                -3,
                -16,
                -26,
                22,
                -4,
            ]
            ctrl[7] = [
                0.006,
                0.777,
                0.018,
                -7,
                -14,
                10,
                -4,
                -62,
                -24,
                2,
                7,
                24,
                21,
                13,
                57,
                -47,
                9,
                -26,
                -21,
                21,
                -4,
            ]
            ctrl[13] = [
                -0.038,
                0.762,
                0.087,
                17,
                36,
                15,
                3,
                23,
                -45,
                57,
                -31,
                14,
                32,
                3,
                112,
                -52,
                54,
                -35,
                -7,
                18,
                -4,
            ]
            del ctrl[6], ctrl[12]
    elif "sweep" in clip:
        ctrl = {
            0: start,
            3: [
                0.019,
                0.795,
                -0.04,
                -14,
                -29,
                10,
                -3,
                -101,
                -46,
                -27,
                -14,
                14,
                18,
                3,
                33,
                -48,
                -3,
                -12,
                -28,
                19,
                -2,
            ],
            5: [
                0.032,
                0.774,
                -0.055,
                -22,
                -43,
                11,
                -6,
                -114,
                -34,
                -42,
                -4,
                22,
                19,
                5,
                22,
                -47,
                -9,
                -8,
                -28,
                19,
                -3,
            ],
            8: [
                0.018,
                0.755,
                -0.011,
                -14,
                -24,
                13,
                -4,
                -85,
                -33,
                -8,
                -1,
                28,
                23,
                8,
                47,
                -49,
                13,
                -24,
                -28,
                24,
                -5,
            ],
            11: [
                -0.02,
                0.752,
                0.074,
                14,
                25,
                15,
                -1,
                -4,
                -36,
                33,
                -4,
                31,
                30,
                23,
                99,
                -46,
                41,
                -36,
                -17,
                23,
                -3,
            ],
            15: [
                -0.042,
                0.743,
                0.107,
                29,
                58,
                16,
                5,
                55,
                -39,
                87,
                -15,
                26,
                34,
                4,
                135,
                -53,
                77,
                -35,
                -15,
                21,
                -3,
            ],
            19: [
                -0.023,
                0.778,
                0.046,
                14,
                30,
                12,
                3,
                9,
                -50,
                51,
                -22,
                18,
                25,
                2,
                106,
                -52,
                42,
                -29,
                -11,
                21,
                -2,
            ],
            24: start,
        }
        if not left:
            ctrl[4] = ctrl.pop(3)
            ctrl[6] = ctrl.pop(5)
            ctrl[9] = [
                0.003,
                0.747,
                0.026,
                -7,
                -13,
                15,
                -3,
                -61,
                -38,
                3,
                -8,
                29,
                25,
                13,
                60,
                -48,
                21,
                -26,
                -23,
                23,
                -4,
            ]
            ctrl[14] = ctrl.pop(15)
            ctrl[17] = [
                -0.035,
                0.754,
                0.083,
                22,
                48,
                16,
                5,
                41,
                -39,
                78,
                -20,
                26,
                31,
                4,
                124,
                -51,
                64,
                -32,
                -14,
                21,
                -2,
            ]
            del ctrl[8]
    else:
        ctrl = {
            0: start,
            3: [
                0.043,
                0.766,
                -0.044,
                -11,
                -24,
                14,
                -4,
                -99,
                -50,
                -19,
                -16,
                17,
                20,
                4,
                33,
                -44,
                -5,
                -7,
                -25,
                26,
                -4,
            ],
            6: [
                0.024,
                0.732,
                0.063,
                -1,
                -12,
                19,
                -6,
                -82,
                -46,
                -4,
                -23,
                23,
                27,
                4,
                63,
                -43,
                11,
                -21,
                -17,
                23,
                -3,
            ],
            8: [
                -0.007,
                0.712,
                0.156,
                11,
                9,
                21,
                -4,
                -43,
                -52,
                14,
                -44,
                11,
                32,
                5,
                95,
                -49,
                38,
                -26,
                -14,
                21,
                -3,
            ],
            10: [
                -0.044,
                0.708,
                0.245,
                18,
                31,
                23,
                -3,
                -15,
                -51,
                12,
                -42,
                6,
                37,
                4,
                125,
                -46,
                57,
                -35,
                -7,
                21,
                -3,
            ],
            12: [
                -0.068,
                0.717,
                0.317,
                22,
                41,
                22,
                2,
                -8,
                -50,
                12,
                -39,
                6,
                38,
                3,
                140,
                -54,
                71,
                -35,
                -8,
                20,
                -2,
            ],
            15: [
                -0.058,
                0.746,
                0.388,
                16,
                25,
                15,
                3,
                -25,
                -48,
                19,
                -25,
                15,
                30,
                3,
                111,
                -49,
                41,
                -30,
                -13,
                19,
                -2,
            ],
            18: [
                -0.021,
                0.777,
                0.428,
                7,
                11,
                12,
                1,
                -54,
                -51,
                15,
                -12,
                15,
                22,
                2,
                82,
                -54,
                12,
                -26,
                -15,
                21,
                -3,
            ],
            23: [*start[:2], 0.435, *start[3:]],
        }
        if left:
            ctrl[4] = ctrl.pop(3)
        else:
            ctrl[13] = ctrl.pop(12)
            ctrl[16] = ctrl.pop(15)
    return ctrl


def plan(clip, t):
    ctrl = score(clip)
    links = []
    for (k, role), source in collect(clip).items():
        state = ctrl[k]
        j = 7 + 7 * role
        weight = source["w"]
        upper, lower = np.array([source["se"], source["ew"]])
        # A projected elbow can be fully extended because depth is hidden.
        # Keep wrist roll and sagittal depth independent of the viewing angle.
        before = np.array([state[j + 1], state[j + 3]])
        state[j + 1], state[j + 3] = before + weight * (
            np.array([upper, lower]) - before
        )
        if "dash" in clip and not role:
            state[5] = 0.86 * state[5] + 0.14 * source["pitch"]
        links.append(
            dict(
                key=k,
                role="trailing" if role else "active",
                **source,
                upper_deg=state[j + 1],
                lower_deg=state[j + 3],
                torso_deg=state[5],
            )
        )
    keys = sorted(ctrl)
    (OUT / (clip + "_control.json")).write_text(
        json.dumps(dict(measurements=links, canonical=ctrl), indent=1)
    )
    out = PchipInterpolator(keys, [ctrl[i] for i in keys])(t)
    if clip.endswith("_l"):
        out[:, [0, 3, 4, 6, 7, 9, 11, 13, 14, 16, 18, 20]] *= -1
    else:
        out[:, 7:21] = np.c_[out[:, 14:21], out[:, 7:14]]
    return out


def inspect(k, c, doc, arr):
    n = c["frames"]
    q = dict(np.load(OUT / "body" / (k + "_" + str(4 * n - 3) + ".npz")))
    m, d = fk(doc, arr, q)
    i = c["events"][0]["frame"] * 4
    side = "Left" if k.endswith("_l") else "Right"
    p = "left_" if side == "Left" else ""
    r = q[p + "rotation"]
    o = q[p + "origin"]
    v = o + r[:, :, 1] * geometry()["right"][0][:, 1].max()
    vel = (v[i + 1] - v[i - 1]) * 60
    axis = r[i, :, 1 if "dash" in k else 2]
    theta = degrees(axis, vel)
    print(
        "EVENT",
        k,
        "tip",
        np.round(v[i], 3),
        "vel",
        np.round(vel, 2),
        "axis",
        round(theta, 2),
        flush=True,
    )


def main():
    import motion607_check as checker
    import motion607_fingers as fingers

    (OUT / "body").mkdir(parents=True, exist_ok=True)
    raw, d, a = read(SRC)
    require(sha256(raw).hexdigest() == h.MODEL, "428")
    cases = {
        k: c
        for k, c in evidence().items()
        if len(sys.argv) < 3 or any(f in k for f in sys.argv[2:])
    }
    if sys.argv[1] == "build":
        # Temporarily bind only authoring inputs in this standalone process.
        with patch.multiple(
            author, OUT=OUT, plan=plan, support=support, evidence=evidence
        ):
            for k, c in cases.items():
                author.solve(d, a, k)
                inspect(k, c, d, a)
    if sys.argv[1] == "hands":
        with patch.multiple(fingers, OUT=OUT, support=support, evidence=lambda: cases):
            fingers.run()
    if sys.argv[1] in ("fast", "full"):
        with patch.multiple(checker, OUT=OUT, evidence=lambda: cases):
            checker.run(fast=sys.argv[1] == "fast")


if __name__ == "__main__":
    main()
