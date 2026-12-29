"""Original shield-loss response from 428 bind geometry and sparse 454 observations."""

import hashlib
import json
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation as R, Slerp

from human_deformation import read
import motion429_hands as h
from motion429_rig import require
from motion430_fist import hand_pose
from motion433_grip import grip, payload as base_payload
from motion433_guard import rot, axis, unit, degrees, bend
from motion436_gloves import THUMB

OUT = h.BASE / "motion454"
SOURCE = h.SRC / "amemori_sumiha.glb"
NAME = "chr_shield_break"
COUNT = 33
BREAK = 8


def payload(doc, arr):
    return {"Left": base_payload(doc, arr)["Left"]}


def plan():
    # Recipient-local coordinates. Hip, torso, retreat of the right foot, then
    # azimuth and elevation of each humerus and forearm, roll, wrist depression.
    keys = {
        0: [
            0.014,
            0.809,
            0.018,
            -12,
            -21,
            7,
            -2,
            0,
            0,
            22,
            -55,
            -9,
            21,
            -6,
            12,
            -36,
            -67,
            -17,
            -21,
            14,
            7,
        ],
        4: [
            0.018,
            0.797,
            0.029,
            -13,
            -23,
            10,
            -3,
            0,
            0,
            19,
            -50,
            -9,
            17,
            -7,
            11,
            -42,
            -62,
            -22,
            -17,
            18,
            8,
        ],
        7: [
            0.021,
            0.787,
            0.039,
            -14,
            -24,
            12,
            -4,
            0,
            0,
            15,
            -43,
            -9,
            13,
            -8,
            9,
            -49,
            -58,
            -27,
            -12,
            20,
            8,
        ],
        8: [
            0.019,
            0.784,
            0.036,
            -13,
            -22,
            11,
            -4,
            0,
            0,
            19,
            -44,
            -7,
            16,
            -8,
            11,
            -52,
            -56,
            -30,
            -10,
            21,
            8,
        ],
        10: [
            0.008,
            0.790,
            0.004,
            -8,
            -9,
            1,
            -1,
            0.08,
            0.015,
            44,
            -38,
            8,
            38,
            -11,
            9,
            -66,
            -46,
            -39,
            13,
            24,
            6,
        ],
        13: [
            -0.011,
            0.812,
            -0.030,
            -2,
            8,
            -10,
            6,
            0.64,
            0.056,
            76,
            -11,
            44,
            56,
            -20,
            -4,
            -81,
            -22,
            -48,
            44,
            18,
            -3,
        ],
        15: [
            -0.021,
            0.804,
            -0.054,
            3,
            15,
            -8,
            8,
            0.95,
            0.019,
            84,
            -12,
            57,
            49,
            -24,
            -6,
            -84,
            -21,
            -54,
            39,
            17,
            -3,
        ],
        17: [
            -0.025,
            0.776,
            -0.069,
            6,
            17,
            2,
            7,
            1,
            0,
            82,
            -28,
            53,
            26,
            -24,
            -4,
            -80,
            -36,
            -55,
            18,
            16,
            2,
        ],
        20: [
            -0.031,
            0.742,
            -0.075,
            4,
            13,
            17,
            5,
            1,
            0,
            76,
            -59,
            48,
            -18,
            -20,
            6,
            -70,
            -63,
            -52,
            -18,
            18,
            6,
        ],
        22: [
            -0.030,
            0.746,
            -0.072,
            2,
            8,
            21,
            3,
            1,
            0,
            67,
            -70,
            39,
            -34,
            -16,
            7,
            -59,
            -75,
            -41,
            -31,
            19,
            8,
        ],
        26: [
            -0.025,
            0.772,
            -0.062,
            -3,
            -4,
            14,
            0,
            1,
            0,
            40,
            -69,
            11,
            -19,
            -12,
            5,
            -46,
            -76,
            -32,
            -28,
            17,
            7,
        ],
        30: [
            -0.017,
            0.791,
            -0.052,
            -8,
            -12,
            6,
            -2,
            1,
            0,
            25,
            -62,
            3,
            2,
            -8,
            6,
            -34,
            -71,
            -18,
            -19,
            15,
            6,
        ],
        32: [
            -0.016,
            0.794,
            -0.051,
            -8,
            -13,
            6,
            -2,
            1,
            0,
            24,
            -62,
            2,
            3,
            -8,
            6,
            -33,
            -71,
            -18,
            -19,
            15,
            6,
        ],
    }
    return PchipInterpolator(list(keys), list(keys.values()))(np.arange(COUNT))


def fingers(side, inv, held):
    # Thumb comes away before the four digits uncurl after losing the handle.
    loose = {
        "Index": (13, 17, 8),
        "Middle": (16, 20, 10),
        "Ring": (18, 24, 12),
        "Little": (22, 27, 14),
    }
    wide = {
        "Index": (4, 6, 5),
        "Middle": (5, 8, 5),
        "Ring": (7, 11, 7),
        "Little": (10, 14, 8),
    }
    clutch = {
        "Index": (34, 43, 27),
        "Middle": (39, 49, 31),
        "Ring": (42, 54, 34),
        "Little": (44, 55, 36),
    }
    ready = hand_pose(side, inv, loose, ((12, 13, 17), (17, 9, 6), (12, 5, 1)))
    opened = hand_pose(side, inv, wide, ((15, 11, 18), (19, 6, 8), (13, 2, 5)))
    close = hand_pose(side, inv, clutch, ((8, 21, 14), (17, 14, -5), (12, 7, -4)))
    left = side == "Left"
    times = [0, 8, 14, 16, 23, 32] if left else [0, 6, 14, 17, 25, 32]
    poses = (
        [held, held, opened, opened, close, ready]
        if left
        else [ready, close, opened, opened, ready, ready]
    )
    out = {}
    for k in ready:
        grid = times.copy()
        if left and "Thumb" in k:
            grid[2] = 12
        elif left:
            grid[1] = 9
        rot = R.from_quat([p[k] for p in poses])
        # Express each interpolation interval with zero endpoint velocity.
        j = np.arange(COUNT)
        u = np.interp(j, grid, np.arange(len(grid)))
        v = u % 1
        smooth = np.floor(u) + v * v * (3 - 2 * v)
        out[k] = Slerp(np.arange(len(grid)), rot)(smooth).as_quat()
    return out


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
        if s == -1:
            ankle += [-a[7] * 0.024, a[8], -a[7] * 0.095]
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
            @ rot(-s * 8, 0, s * (3 + 0.12 * (a[10 if s == 1 else 16] + 65))),
        )
        place(upper, np.eye(3))
        A = pos[upper]
        yaw, elev, fyaw, felev, roll, depress = a[9:15] if s == 1 else a[15:21]
        u = rot(yaw, -elev)[:, 2]
        f = rot(fyaw, -felev)[:, 2]
        elbow = A + u * np.linalg.norm(p[lower] - p[upper])
        W = elbow + f * np.linalg.norm(p[hand] - p[lower])
        X = u * s
        Y = unit(np.cross(f, X))
        D[upper] = np.column_stack([X, Y, np.cross(X, Y)])
        up = np.array([0.0, 1.0, 0.0])
        ex = unit(np.cross(up, f))
        arm = np.column_stack([ex, np.cross(f, ex), f])
        tool = arm @ rot(0, 0, roll) @ rot(0, depress, 0)
        palm = tool @ hands[side][0]
        v = palm @ unit(p[hand] - p[lower])
        align = R.from_quat(np.r_[np.cross(v, f), 1 + v @ f])
        place(lower, align.as_matrix() @ palm)
        place(hand, palm)
        require(np.linalg.norm(pos[hand] - W) < 2e-6, "Wrist drift")
        props[side] = np.eye(4)
        props[side][:3, :3] = tool
        props[side][:3, 3] = W - tool @ hands[side][1]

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
    ref = json.loads((OUT / "reference.json").read_bytes())
    require(ref["events"]["fragments"] == 10617 and ref["clip"] == NAME, "Review event")
    hands = {side: grip(side, inv) for side in h.SIDES}
    digits = {}
    for side in h.SIDES:
        angles = hand_pose(side, inv, thumb=THUMB)
        for link in h.LINKS:
            key = side + "Thumb" + link
            hands[side][2][key] = angles[key]
        digits.update(fingers(side, inv, hands[side][2]))
    solved = [frame(a, bind, parent, hands) for a in plan()]
    positions, quats, props, records = zip(*solved)
    require(set(quats[0]) == set(profile["core"]), "Missing channels")
    t = np.arange(COUNT, dtype="<f4") / 30
    hips = np.array([p["Hips"] for p in positions], dtype="<f4")
    rotations = {}
    steps = {}
    for k in profile["core"]:
        q = digits[k] if k in digits else np.array([r[k] for r in quats])
        sign = np.cumprod(np.r_[1, np.where((q[1:] * q[:-1]).sum(axis=1) < 0, -1, 1)])
        rotations[k] = (q * sign[:, None]).astype("<f4")
        r = R.from_quat(q)
        steps[k] = float(np.degrees((r[1:] * r[:-1].inv()).magnitude()).max())
    event = dict(
        frame=BREAK,
        time_s=BREAK / 30,
        remove="Left",
        source_event="first visible fragments",
        policy="once, latch absent until new equipment state",
    )
    data = dict(
        name=NAME,
        event=event,
        body={k: [p[k].tolist() for p in positions] for k in positions[0]},
        props={"Left": [r["Left"].tolist() for r in props]},
        visible={"Left": [i < BREAK for i in range(COUNT)]},
        joints=records,
        max_steps=steps,
    )
    (OUT / "kinematics.json").write_text(
        json.dumps(data, indent=1, allow_nan=False), encoding="utf8"
    )
    return {NAME: (t, hips, rotations)}


if __name__ == "__main__":
    raw, doc, arr = read(SOURCE)
    require(hashlib.sha256(raw).hexdigest() == h.MODEL, "428 drift")
    solve(doc, arr)
    data = json.loads((OUT / "kinematics.json").read_bytes())
    print(NAME, sorted(data["max_steps"].items(), key=lambda a: -a[1])[:7])
    for side in h.SIDES:
        for k in ["elbow", "wrist", "knee", "twist"]:
            a = [r[side][k] for r in data["joints"]]
            print(side, k, np.round([min(a), max(a)], 2))
    print("Shield", np.array(data["props"]["Left"])[7])
