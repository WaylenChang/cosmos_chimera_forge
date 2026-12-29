"""Amemori 694. A waist-level carry into a measured mouth-level dart shot."""

import hashlib
import json
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation as R
from motion433_guard import unit, axis, bend, degrees, rot
from motion621_body import calibration, SOURCE, prop
from motion429_rig import require
from motion465_body import continuous
import motion429_hands as h
from human_deformation import read

OUT = h.BASE / "motion694/body"
CLIPS = {"chr_wpn_blowgun_idle": 60, "chr_atk_blowgun_shot": 22}
# Hip x/y/z, pelvis and chest yaw, chest pitch, gaze depression, lift weight.
# Mouthpiece offset relative to lips, tube heading, altitude, roll and elbow-out angle.
REST = [
    -0.011,
    0.809,
    -0.014,
    -14,
    -19,
    8,
    8,
    0,
    -0.133,
    -0.374,
    -0.035,
    -56,
    -11,
    123,
    65,
]
PATH = {
    0: REST,
    3: [
        -0.019,
        0.793,
        -0.021,
        -15,
        -22,
        10,
        8,
        0.035,
        -0.138,
        -0.374,
        -0.033,
        -57,
        -10,
        124,
        64,
    ],
    6: [
        -0.016,
        0.783,
        -0.012,
        -12,
        -12,
        10,
        5,
        0.33,
        -0.106,
        -0.249,
        0.018,
        -49,
        -1,
        99,
        66,
    ],
    9: [0.003, 0.781, 0.007, -7, 1, 7, 1, 0.74, -0.021, -0.091, 0.043, -19, 8, 67, 67],
    11: [0.013, 0.780, 0.015, -4, 8, 6, -2, 0.95, -0.007, -0.020, 0.022, -4, 6, 58, 61],
    12: [0.016, 0.779, 0.017, -3, 9, 6, -2, 1, 0, 0, 0, 0, 2, 55, 61],
    14: [0.021, 0.775, 0.023, -3, 11, 8, 0, 1, 0, 0, 0, 0, 0, 54, 61],
    15: [0.022, 0.774, 0.026, -3, 11, 9, 0, 1, 0, 0, 0, 0, 0, 54, 61],
    16: [0.019, 0.778, 0.021, -4, 9, 8, 0, 0.91, -0.012, -0.019, 0.021, -4, 4, 58, 62],
    18: [
        0.004,
        0.795,
        0.009,
        -8,
        -1,
        6,
        4,
        0.52,
        -0.073,
        -0.175,
        0.040,
        -33,
        5,
        86,
        71,
    ],
    21: REST,
}


def plan(name, g):
    if name.endswith("shot"):
        return PchipInterpolator(list(PATH), list(PATH.values()))(g)
    a = np.pi * 2 * g / 59
    wave = (1 - np.cos(a)) * 0.5
    flow = np.sin(a) * 0.5
    result = np.tile(np.array(REST, dtype=float), (len(g), 1))
    result += wave[:, None] * np.array(
        [0.011, -0.009, 0.004, 2, 4, 1.5, -3, 0.06, 0.004, 0.019, 0.006, 5, 3, -2, -1]
    )
    result += flow[:, None] * np.array(
        [0.003, 0.002, 0.001, 1, 1, -0.7, 1, 0.01, 0.005, 0.007, -0.003, 2, 1, 1, 1]
    )
    return result


def frame(cfg, row):
    B, p, parent, foot, hands = cfg
    x, y, z, hy, cy, pitch, head, t, dx, dy, dz, yaw, elev, spin, pole = row
    pos = {"Root": np.zeros(3), "Hips": np.array([x, y + 0.0018, z])}
    D = {"Root": np.eye(3), "Hips": rot(hy, pitch * 0.48, 1.7 - 3 * t)}
    report = {}

    def place(k, mat):
        prev = parent[k]
        pos[k] = pos[prev] + D[prev] @ (p[k] - p[prev])
        D[k] = mat

    def lenof(a, b):
        return np.linalg.norm(p[a] - p[b])

    for s, sign in [("Right", -1), ("Left", 1)]:
        u, v, w, b = [s + k for k in ["UpperLeg", "LowerLeg", "Foot", "Toes"]]
        place(u, np.eye(3))
        step = rot(12 if sign > 0 else -28)
        heel = np.array([0.139 * sign, foot(0)[0] + 0.0018, 0.126 * sign])
        knee, normal = bend(
            pos[u], heel, lenof(u, v), lenof(v, w), rot(19 if sign > 0 else -29)[:, 2]
        )
        base = unit(p[w] - p[u])
        orig = p[v] - p[u]
        orig -= base * (base @ orig)
        D[u] = axis(knee - pos[u], normal) @ axis(p[v] - p[u], orig).T
        place(v, axis(heel - knee, normal) @ axis(p[w] - p[v], orig).T)
        place(w, step)
        place(b, step)
        report[s] = {"knee": degrees(pos[u] - knee, heel - knee)}
    for k, u in [("Spine", 0.28), ("Chest", 0.64), ("UpperChest", 1)]:
        place(
            k, rot(hy + (cy - hy) * u, pitch * (0.48 + 0.52 * u), 1.7 - 3 * t + 1.4 * u)
        )
    place("Neck", rot(cy * 0.48, 0.49 * (pitch + head), 1 - t))
    place("Head", rot(-5 * (1 - t), head, 1.7 * (1 - t)))
    contact = pos["Head"] + D["Head"] @ prop.OFFSET
    mouth = contact + [dx, dy, dz]
    tool = rot(yaw, -elev) @ rot(0, -90) @ rot(spin)
    origin = mouth - prop.MOUTH * tool[:, 1]
    q = {}
    for s, sign in [("Right", -1), ("Left", 1)]:
        clav, u, v, w = [s + k for k in ["Shoulder", "UpperArm", "LowerArm", "Hand"]]
        raise_clav = (
            rot(7 + 13 * t, 0, -5 - 8 * t)
            if sign < 0
            else rot(-5 + 9 * t, -1, -1 - 3 * t)
        )
        place(clav, D["UpperChest"] @ raise_clav)
        place(u, np.eye(3))
        A = pos[u]
        if sign < 0:
            r, offset, fingers = hands[s]
            palm = tool @ r
            wrist = origin + tool @ offset
            rad = np.deg2rad(pole)
            guide = np.array([-np.sin(rad), -np.cos(rad), -0.28 + 0.39 * t])

        else:
            wrist = A + np.array(
                [0.064 + 0.108 * t, -0.299 + 0.043 * t, 0.11 - 0.168 * t]
            )
            guide = np.array([0.84, -0.08, -1.1])
            fingers = hands[s]
        reach = np.linalg.norm(wrist - A)
        require(reach < lenof(u, v) + lenof(v, w), f"overreach {s} {reach} {row}")
        elbow, _ = bend(A, wrist, lenof(u, v), lenof(v, w), guide)
        a = unit(elbow - A)
        b = unit(wrist - elbow)
        trans = unit(np.cross(b, a * sign))
        D[u] = np.column_stack([a * sign, trans, np.cross(a * sign, trans)])
        if sign > 0:
            palm = R.from_rotvec(
                b * np.deg2rad(-32 + 17 * t)
            ).as_matrix() @ np.column_stack([b, trans, np.cross(b, trans)])
        direction = palm @ unit(p[w] - p[v])
        swing = R.from_quat(np.r_[np.cross(direction, b), 1 + direction @ b])
        place(v, swing.as_matrix() @ palm)
        place(w, palm)
        require(np.linalg.norm(pos[w] - wrist) < 1e-6, "wrist drift")
        report[s].update(
            elbow=degrees(-a, b),
            wrist=np.degrees(swing.magnitude()),
            twist=np.degrees(
                np.arctan2(D[v][:, 2] @ trans, D[v][:, 2] @ np.cross(b, trans) * sign)
            ),
        )
        q.update(fingers)
    for k, delta in D.items():
        par = parent[k]
        pred = D[par] @ B[par][:3, :3] if par else np.eye(3)
        q[k] = R.from_matrix(pred.T @ delta @ B[k][:3, :3]).as_quat()
    return pos, q, report, origin, tool, contact


def solve():
    raw, doc, arr = read(SOURCE)
    require(hashlib.sha256(raw).hexdigest() == h.MODEL, "Expected Amemori 428")
    cfg = calibration(doc, arr)
    B = cfg[0]
    r, offset, _ = cfg[-1]["Right"]
    hand = np.eye(4)
    hand[:3, :3] = r @ B["RightHand"][:3, :3]
    hand[:3, 3] = offset
    mount = np.linalg.inv(hand)
    OUT.mkdir(exist_ok=True, parents=True)
    clips = {}
    for name, n in CLIPS.items():
        (src,) = [a for a in doc["animations"] if a["name"] == name]
        for sampler in src["samplers"]:
            clock = arr(sampler["input"]).ravel()
            require(
                len(clock) == n and np.allclose(clock, np.arange(n) / 30),
                "Unexpected authored clock",
            )
        g = np.arange(4 * (n - 1) + 1) / 4
        pos, Q, checks, o, T, lips = zip(*(frame(cfg, row) for row in plan(name, g)))
        o, T = np.array(o), np.stack(T)
        aim = -T[:, :, 1]
        muzzle = o - prop.TIP * aim
        q = {k: continuous([f[k] for f in Q]) for k in Q[0]}
        require(len(q) == 53, "Core 53")
        time = (g / 30).astype("<f4")
        time[::4] = clock
        shot = name.endswith("shot")
        meta = {"release_frame": 14 if shot else -1, "mount": mount}
        packed = dict(
            time=time,
            hip=np.array([p["Hips"] for p in pos], dtype="<f4"),
            origin=o,
            rotation=T,
            muzzle=muzzle,
            mouthpiece=o - prop.MOUTH * aim,
            aim=aim,
            contact=np.array(lips),
            **q,
        )
        if shot:
            require(np.linalg.norm(aim[56] - [0, 0, 1]) < 1e-6, "Forward shot")
            velocity = 8 * aim[56]
            meta.update(target=muzzle[56] + 3.6 * aim[56], velocity=velocity)
            packed.update(
                dart_origin=muzzle[56]
                + 0.032 * aim[56]
                + ((g - 14) / 30)[:, None] * velocity,
                dart_rotation=np.repeat(T[56][None], len(g), axis=0),
                dart_visible=g >= 14,
            )
        else:
            require(
                all(np.allclose(x[0], x[-1]) for k, x in packed.items() if k != "time"),
                "Loop",
            )
        for step in [1, 4]:
            np.savez(
                OUT / f"{name}_{len(g[::step])}.npz",
                **meta,
                **{k: x[::step] for k, x in packed.items()},
            )
        stats = {
            s: {
                k: [float(fn(rec[s][k] for rec in checks)) for fn in (min, max)]
                for k in checks[0][s]
            }
            for s in h.SIDES
        }
        clips[name] = dict(
            loop=not shot, events={"ev_release": 14} if shot else {}, joints=stats
        )
        print(name, stats["Right"], flush=True)
    (OUT / "events.json").write_text(json.dumps(clips, indent=2) + "\n")


if __name__ == "__main__":
    solve()
