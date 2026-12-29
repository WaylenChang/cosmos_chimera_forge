"""Author two ordinary right-sword attacks from the 428 bind. No pose curves are read."""

import csv
import hashlib
import json

import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation as R

import motion429_hands as h
from motion429_rig import require
from motion430_fist import hand_pose
from motion433_grip import grip, payload as base_payload
from motion433_guard import unit, axis, bend, rot, degrees
from motion436_gloves import THUMB
from human_deformation import read


OUT = h.BASE / "motion449"
SOURCE = h.SRC / "amemori_sumiha.glb"
FRONT = "chr_atk_sword_1h_front"
SWEEP = "chr_atk_sword_1h_sweep"
EVENT = {FRONT: 10, SWEEP: 12}
COUNT = {FRONT: 24, SWEEP: 28}


# The prop's wide axis is X. Rotate the hilt about Y so +X becomes
# the leading edge along the palm's original +Z at both impact events.
EDGE = np.eye(4)
EDGE[:3, :3] = rot(-90)


def payload(doc, arr):
    kit = base_payload(doc, arr)
    mount = np.reshape(kit["Right"]["mount"], (4, 4)).T
    kit["Right"]["mount"] = (mount @ EDGE).T.ravel().tolist()
    return kit


def plan(clip):
    # Pelvis xyz, pelvis yaw, thorax yaw/pitch/roll, left foot extension and lift.
    # Left wrist relative to shoulder, normal yaw and shield roll.
    # Right humerus azimuth and elevation, forearm azimuth and elevation,
    # forearm roll from vertical, ulnar deviation.
    ready = [
        0,
        0.815,
        0,
        -8,
        -13,
        4,
        -1,
        0,
        0,
        0.118,
        -0.146,
        0.224,
        32,
        -8,
        -18,
        -67,
        6,
        7,
        12,
        28,
    ]
    if clip == FRONT:
        keys = {
            0: ready,
            3: [
                -0.018,
                0.805,
                -0.018,
                -13,
                -24,
                2,
                3,
                0.00,
                0.000,
                0.102,
                -0.105,
                0.235,
                36,
                -11,
                -28,
                -45,
                0,
                39,
                7,
                18,
            ],
            6: [
                -0.027,
                0.817,
                -0.014,
                -14,
                -29,
                -4,
                5,
                0.54,
                0.033,
                0.161,
                -0.075,
                0.222,
                48,
                -13,
                -23,
                -8,
                4,
                66,
                6,
                14,
            ],
            7: [
                -0.014,
                0.811,
                0.003,
                -11,
                -20,
                -2,
                4,
                0.85,
                0.014,
                0.180,
                -0.068,
                0.221,
                49,
                -13,
                -15,
                1,
                7,
                56,
                3,
                17,
            ],
            9: [
                0.012,
                0.787,
                0.041,
                0,
                6,
                8,
                -2,
                1,
                0,
                0.210,
                -0.092,
                0.207,
                57,
                -15,
                2,
                -23,
                9,
                4,
                0,
                32,
            ],
            10: [
                0.022,
                0.780,
                0.055,
                5,
                14,
                12,
                -4,
                1,
                0,
                0.214,
                -0.110,
                0.213,
                60,
                -14,
                5,
                -41,
                4,
                -23,
                1,
                37,
            ],
            12: [
                0.031,
                0.777,
                0.062,
                10,
                22,
                16,
                -6,
                1,
                0,
                0.183,
                -0.127,
                0.222,
                54,
                -10,
                13,
                -68,
                12,
                -49,
                3,
                39,
            ],
            14: [
                0.026,
                0.786,
                0.050,
                8,
                18,
                14,
                -5,
                1,
                0,
                0.153,
                -0.151,
                0.235,
                49,
                -9,
                10,
                -71,
                7,
                -47,
                12,
                36,
            ],
            17: [
                0.001,
                0.802,
                0.018,
                -1,
                2,
                9,
                -2,
                1,
                0,
                0.081,
                -0.171,
                0.238,
                35,
                -7,
                -16,
                -77,
                -3,
                -16,
                23,
                29,
            ],
            20: [
                -0.012,
                0.812,
                -0.008,
                -9,
                -15,
                4,
                0,
                0.28,
                0.024,
                0.109,
                -0.145,
                0.225,
                30,
                -8,
                -19,
                -66,
                4,
                10,
                14,
                26,
            ],
            23: ready,
        }
    else:
        keys = {
            0: ready,
            3: [
                -0.020,
                0.805,
                -0.018,
                -15,
                -25,
                6,
                2,
                0,
                0,
                0.087,
                -0.109,
                0.245,
                26,
                -7,
                -36,
                -55,
                -8,
                12,
                37,
                27,
            ],
            6: [
                -0.034,
                0.790,
                -0.025,
                -23,
                -43,
                8,
                4,
                0,
                0,
                0.038,
                -0.091,
                0.266,
                16,
                -8,
                -42,
                -40,
                -36,
                20,
                62,
                29,
            ],
            8: [
                -0.031,
                0.785,
                -0.020,
                -20,
                -40,
                7,
                4,
                0,
                0,
                0.065,
                -0.115,
                0.256,
                24,
                -7,
                -37,
                -39,
                -34,
                19,
                72,
                30,
            ],
            10: [
                -0.011,
                0.780,
                0.006,
                -6,
                -10,
                7,
                1,
                0,
                0,
                0.179,
                -0.145,
                0.152,
                54,
                -7,
                -10,
                -41,
                -8,
                16,
                81,
                32,
            ],
            12: [
                0.017,
                0.783,
                0.029,
                11,
                21,
                7,
                -3,
                0,
                0,
                0.228,
                -0.164,
                0.021,
                74,
                -5,
                36,
                -46,
                40,
                8,
                85,
                34,
            ],
            14: [
                0.036,
                0.789,
                0.037,
                21,
                44,
                6,
                -6,
                0,
                0,
                0.245,
                -0.173,
                -0.078,
                88,
                -6,
                65,
                -45,
                70,
                3,
                85,
                33,
            ],
            16: [
                0.039,
                0.795,
                0.030,
                23,
                47,
                6,
                -6,
                0,
                0,
                0.236,
                -0.164,
                -0.092,
                89,
                -8,
                70,
                -47,
                77,
                1,
                84,
                30,
            ],
            19: [
                0.020,
                0.805,
                0.012,
                16,
                31,
                7,
                -4,
                0,
                0,
                0.226,
                -0.173,
                -0.062,
                82,
                -9,
                53,
                -53,
                60,
                -8,
                68,
                29,
            ],
            22: [
                -0.004,
                0.808,
                -0.006,
                -1,
                2,
                6,
                -2,
                0,
                0,
                0.175,
                -0.164,
                0.094,
                54,
                -8,
                4,
                -63,
                17,
                -8,
                36,
                31,
            ],
            25: [
                -0.008,
                0.813,
                -0.004,
                -10,
                -16,
                4,
                0,
                0,
                0,
                0.118,
                -0.143,
                0.221,
                32,
                -8,
                -20,
                -68,
                6,
                8,
                14,
                27,
            ],
            27: ready,
        }
    return PchipInterpolator(list(keys), list(keys.values()))(np.arange(COUNT[clip]))


def frame(a, bind, parent, hands):
    p = {k: m[:3, 3] for k, m in bind.items()}
    pos = {"Root": np.zeros(3), "Hips": a[:3]}
    D = {"Root": np.eye(3), "Hips": rot(a[3])}
    report = {}

    def place(k, q):
        par = parent[k]
        pos[k] = pos[par] + D[par] @ (p[k] - p[par])
        D[k] = q

    for side, s in [("Left", 1), ("Right", -1)]:
        up, lo, ft, toe = [side + n for n in ["UpperLeg", "LowerLeg", "Foot", "Toes"]]
        place(up, np.eye(3))
        ankle = np.array([s * 0.176, p[ft][1], 0.114 * s])
        if s == 1:
            ankle += [a[7] * 0.051, a[8], a[7] * 0.058]
        yaw = 12 if s == 1 else -22
        pole = rot(yaw)[:, 2]
        knee, n = bend(
            pos[up],
            ankle,
            np.linalg.norm(p[lo] - p[up]),
            np.linalg.norm(p[ft] - p[lo]),
            pole,
        )
        base_ray = unit(p[ft] - p[up])
        orig = p[lo] - p[up]
        orig -= base_ray * (orig @ base_ray)
        D[up] = axis(knee - pos[up], n) @ axis(p[lo] - p[up], orig).T
        place(lo, axis(ankle - knee, n) @ axis(p[ft] - p[lo], orig).T)
        place(ft, rot(yaw))
        place(toe, rot(yaw))
        require(np.linalg.norm(pos[ft] - ankle) < 1e-6, "Foot drift")
        report[side] = {"knee": degrees(pos[up] - knee, ankle - knee)}
    for k, w in [("Spine", 0.32), ("Chest", 0.69), ("UpperChest", 1)]:
        place(k, rot(a[3] + (a[4] - a[3]) * w, a[5] * w, a[6] * w))
    place("Neck", rot(0.50 * a[4], a[5] * 0.6, a[6] * 0.5))
    place("Head", rot(0.11 * a[4], 4 + 0.24 * a[5], 0.24 * a[6]))
    props = {}
    for side, s in [("Left", 1), ("Right", -1)]:
        shoulder, upper, lower, hand = [
            side + n for n in ["Shoulder", "UpperArm", "LowerArm", "Hand"]
        ]
        place(
            shoulder,
            D["UpperChest"]
            @ rot(
                -s * (5 if s == 1 else 11),
                0,
                s * (1 if s == 1 else 5 + 0.15 * (a[14] + 65)),
            ),
        )
        place(upper, np.eye(3))
        A = pos[upper]
        if s == 1:
            W = A + a[9:12]
            elbow, pole = bend(
                A,
                W,
                np.linalg.norm(p[lower] - p[upper]),
                np.linalg.norm(p[hand] - p[lower]),
                np.array([0.74, -1, -0.46]),
            )
            u, f = unit(elbow - A), unit(W - elbow)
        else:
            u = rot(a[14], -a[15])[:, 2]
            f = rot(a[16], -a[17])[:, 2]
            elbow = A + u * np.linalg.norm(p[lower] - p[upper])
            W = elbow + f * np.linalg.norm(p[hand] - p[lower])
        X = u * s
        Y = unit(np.cross(f, X))
        D[upper] = np.column_stack([X, Y, np.cross(X, Y)])
        up = np.array([0.0, 1.0, 0.0])
        ex = unit(np.cross(up, f))
        arm = np.column_stack([ex, np.cross(f, ex), f])
        if s == 1:
            normal = unit(0.48 * rot(a[12], 6)[:, 2] + 0.52 * f)
            ex = unit(np.cross(up, normal))
            tool = np.column_stack([ex, np.cross(normal, ex), normal]) @ rot(
                0, 0, a[13]
            )
        else:
            tool = arm @ rot(0, 0, a[18]) @ rot(0, a[19], 0)
        palm = tool @ hands[side][0]
        v = palm @ unit(p[hand] - p[lower])
        align = R.from_quat(np.r_[np.cross(v, f), 1 + v @ f])
        place(lower, align.as_matrix() @ palm)
        place(hand, palm)
        require(np.linalg.norm(pos[hand] - W) < 2e-6, "Wrist drift")
        props[side] = np.eye(4)
        props[side][:3, :3] = tool
        props[side][:3, 3] = W - tool @ hands[side][1]
        if s == -1:
            props[side] = props[side] @ EDGE
        report[side].update(
            elbow=degrees(-u, f),
            wrist=float(np.degrees(align.magnitude())),
            hinge=Y.tolist(),
            twist=float(
                np.degrees(
                    np.arctan2(D[lower][:, 2] @ Y, D[lower][:, 2] @ np.cross(f, Y) * s)
                )
            ),
        )
    q = {}
    for k, d in D.items():
        par = parent[k]
        r = D[par] @ bind[par][:3, :3] if par else np.eye(3)
        q[k] = R.from_matrix(r.T @ d @ bind[k][:3, :3]).as_quat()
    for side in hands:
        q.update(hands[side][2])
    return pos, q, props, report


def solve(doc, arr):
    _, inv, _ = h.rig(doc, arr)
    bind = {k: np.linalg.inv(m) for k, m in inv.items()}
    profile = json.loads((OUT.parent / "motion429/rig.json").read_bytes())
    parent = {k: v["parent"] for k, v in profile["bones"].items()}
    for k in profile["core"]:
        require(
            np.linalg.norm(bind[k][:3, 3] - profile["bones"][k]["origin_m"]) < 1e-6,
            "Bind mismatch",
        )
    hands = {side: grip(side, inv) for side in h.SIDES}
    for side in h.SIDES:
        angles = hand_pose(side, inv, thumb=THUMB)
        for link in h.LINKS:
            key = side + "Thumb" + link
            hands[side][2][key] = angles[key]
    with (OUT.parent / "motion429/all-actions.csv").open(encoding="utf-8-sig") as f:
        catalog = {r["clip"]: r for r in csv.DictReader(f)}
    ref = json.loads((OUT.parent / "motion444/observations.json").read_bytes())[
        "studies"
    ]
    OUT.mkdir(exist_ok=True, parents=True)
    clips = {}
    for clip in EVENT:
        event = json.loads(catalog[clip]["event_by_mode"])["one_hand_shield"]
        require(
            event == ref[clip]["target_events"] and event[0]["frame"] == EVENT[clip],
            "Contract mismatch",
        )
        solved = [frame(a, bind, parent, hands) for a in plan(clip)]
        positions, quats, props, records = zip(*solved)
        require(set(quats[0]) == set(profile["core"]), "Missing channels")
        t = np.arange(COUNT[clip], dtype="<f4") / 30
        hips = np.array([p["Hips"] for p in positions], dtype="<f4")
        rotations = {}
        steps = {}
        for k in profile["core"]:
            q = np.array([r[k] for r in quats])
            sign = np.cumprod(
                np.r_[1, np.where((q[1:] * q[:-1]).sum(axis=1) < 0, -1, 1)]
            )
            rotations[k] = (q * sign[:, None]).astype("<f4")
            r = R.from_quat(q)
            steps[k] = float(np.degrees((r[1:] * r[:-1].inv()).magnitude()).max())
        data = dict(
            name=clip,
            event=event,
            body={k: [p[k].tolist() for p in positions] for k in positions[0]},
            props={k: [r[k].tolist() for r in props] for k in h.SIDES},
            joints=records,
            max_steps=steps,
        )
        (OUT / (clip + ".json")).write_text(
            json.dumps(data, indent=1, allow_nan=False), encoding="utf8"
        )
        clips[clip] = t, hips, rotations
    return clips


if __name__ == "__main__":
    raw, doc, arr = read(SOURCE)
    require(hashlib.sha256(raw).hexdigest() == h.MODEL, "428 drift")
    for clip, (t, hips, q) in solve(doc, arr).items():
        (action,) = [a for a in doc["animations"] if a["name"] == clip]
        require(
            np.allclose(t, arr(action["samplers"][0]["input"]).ravel(), atol=1e-7),
            "Time grid",
        )
        data = json.loads((OUT / (clip + ".json")).read_bytes())
        print(clip, sorted(data["max_steps"].items(), key=lambda a: -a[1])[:7])
        for side in h.SIDES:
            for k in ["elbow", "wrist", "knee", "twist"]:
                a = [r[side][k] for r in data["joints"]]
                print(side, k, np.round([min(a), max(a)], 2))
        props = np.array(data["props"]["Right"])
        i = EVENT[clip]
        print(
            "Blade @0.6m",
            np.round((props[:, :3, 3] + 0.6 * props[:, :3, 1])[i - 3 : i + 4], 3),
        )
