"""Original AGC vessel throws using normalized 428 anatomy and contract timing."""

import json
import hashlib
import numpy as np
from scipy.spatial.transform import Rotation as R
from scipy.interpolate import PchipInterpolator
import motion429_hands as h
from motion429_rig import require
from motion433_guard import unit, axis, bend, degrees, rot
from motion465_body import continuous
from motion472_body import calibration as normalized
from human_deformation import read
from motion596_grip import SPEC, ITEMS, BASIS, fingers
import motion596_prop as prop

OUT = h.BASE / "motion596/body"
SOURCE = h.SRC / "amemori_sumiha.glb"


def calibration(doc, arr):
    B, p, parent, roll = normalized(doc, arr)
    inv = {k: np.linalg.inv(v) for k, v in B.items()}
    return B, p, parent, roll, inv


# Hip xyz, torso tilt and turn, gaze. Each arm specifies wrist displacement,
# elbow plane, forearm roll, radial deviation, flexion, opening and recovery.
REST = [0.075, -0.324, 0.068, 32, -15, -4, 2, 0, 0]
START = [0.035, -0.185, 0.207, 29, -18, 3, 8, 0, 0]
TABLE = {
    "card": {
        0: [
            0.006,
            0.797,
            0,
            6,
            6,
            3,
            [-0.064, -0.124, 0.197, 54, -22, 2, 1, 0, 0],
            START,
        ],
        4: [
            0.001,
            0.785,
            -0.014,
            8,
            14,
            1,
            [0.075, -0.077, 0.205, 63, -31, 5, 7, 0, 0],
            [0.079, -0.215, 0.187, 35, -24, 0, 0, 0, 0],
        ],
        7: [
            -0.021,
            0.764,
            -0.031,
            9,
            25,
            2,
            [0.127, -0.012, 0.207, 73, 14, 5, 15, 0, 0],
            [0.136, -0.195, 0.156, 41, -30, 3, 6, 0, 0],
        ],
        10: [
            -0.011,
            0.774,
            -0.008,
            7,
            12,
            0,
            [-0.004, 0.016, 0.225, 80, 34, 3, 5, 0, 0],
            [0.139, -0.182, 0.128, 51, -29, 0, 8, 0, 0],
        ],
        11: [
            0.001,
            0.784,
            0.016,
            8,
            0,
            0,
            [-0.073, 0.022, 0.282, 85, 48, 5, -12, 0, 0],
            [0.115, -0.115, 0.145, 55, -33, 1, 5, 0, 0],
        ],
        12: [
            0.018,
            0.784,
            0.035,
            10,
            -14,
            2,
            [-0.049, 0.012, 0.337, 78, 52, 1, -10, 0, 0],
            [0.176, -0.15, 0.068, 64, -30, 0, 5, 0, 0],
        ],
        13: [
            0.031,
            0.779,
            0.043,
            12,
            -23,
            3,
            [0.022, -0.022, 0.353, 69, 44, -6, 9, 0.85, 0],
            [0.202, -0.176, 0.011, 66, -24, 1, 1, 0, 0],
        ],
        15: [
            0.04,
            0.766,
            0.045,
            15,
            -30,
            5,
            [0.176, -0.089, 0.264, 56, 17, -8, 24, 1, 0],
            [0.201, -0.210, -0.039, 71, -18, -3, 4, 0, 0],
        ],
        19: [
            0.031,
            0.777,
            0.035,
            12,
            -21,
            5,
            [0.109, -0.194, 0.215, 46, -28, -3, 13, 0.27, 0.65],
            [0.135, -0.248, -0.023, 56, -19, -4, 3, 0, 0],
        ],
        24: [
            0.013,
            0.794,
            0.008,
            6,
            -3,
            3,
            [-0.059, -0.302, 0.116, 31, -14, 1, 4, 0, 1],
            REST,
        ],
    },
    "bead": {
        0: [
            0.006,
            0.797,
            0,
            6,
            6,
            5,
            [-0.046, -0.177, 0.238, 24, 69, 3, 2, 0, 0],
            START,
        ],
        5: [
            -0.014,
            0.783,
            -0.011,
            9,
            14,
            6,
            [-0.103, -0.24, 0.166, 18, 65, -4, 5, 0, 0],
            [-0.024, -0.11, 0.25, 40, -26, 0, 0, 0, 0],
        ],
        9: [
            -0.035,
            0.745,
            -0.029,
            14,
            24,
            6,
            [-0.148, -0.298, -0.094, 19, 58, -8, 11, 0, 0],
            [-0.084, -0.019, 0.300, 31, -39, 0, 0, 0, 0],
        ],
        11: [
            -0.024,
            0.734,
            -0.019,
            15,
            22,
            4,
            [-0.154, -0.304, -0.095, 22, 64, -8, 8, 0, 0],
            [-0.055, -0.046, 0.296, 33, -34, 0, 4, 0, 0],
        ],
        13: [
            -0.005,
            0.737,
            0.004,
            16,
            10,
            5,
            [-0.125, -0.336, 0.015, 14, 76, -5, 1, 0, 0],
            [0.054, -0.087, 0.256, 46, -30, 0, 0, 0, 0],
        ],
        14: [
            0.008,
            0.742,
            0.023,
            15,
            1,
            6,
            [-0.091, -0.316, 0.135, 12, 77, -4, -1, 0.05, 0],
            [0.122, -0.134, 0.2, 53, -30, 0, 2, 0, 0],
        ],
        15: [
            0.021,
            0.754,
            0.04,
            15,
            -10,
            5,
            [-0.062, -0.246, 0.245, 10, 77, -4, -1, 0.32, 0],
            [0.17, -0.164, 0.135, 54, -30, 0, 2, 0, 0],
        ],
        16: [
            0.03,
            0.763,
            0.046,
            14,
            -16,
            4,
            [-0.039, -0.156, 0.317, 9, 78, -2, -3, 0.86, 0],
            [0.211, -0.184, 0.06, 56, -24, 0, 2, 0, 0],
        ],
        18: [
            0.041,
            0.779,
            0.046,
            11,
            -24,
            1,
            [-0.004, -0.009, 0.348, 14, 53, 5, 3, 1, 0],
            [0.208, -0.214, -0.037, 65, -22, 1, 5, 0, 0],
        ],
        21: [
            0.034,
            0.788,
            0.039,
            9,
            -23,
            1,
            [0.041, 0.021, 0.314, 21, 24, 7, 7, 0.5, 0.45],
            [0.168, -0.243, -0.065, 65, -20, 1, 6, 0, 0],
        ],
        25: [
            0.019,
            0.784,
            0.019,
            8,
            -8,
            3,
            [-0.026, -0.188, 0.224, 29, -2, 1, 6, 0.1, 0.88],
            [0.105, -0.265, 0.015, 49, -23, 0, 4, 0, 0],
        ],
        28: [
            0.01,
            0.793,
            0.008,
            6,
            -1,
            3,
            [-0.062, -0.299, 0.108, 32, -15, 0, 2, 0, 1],
            REST,
        ],
    },
    "cube": {
        0: [
            0,
            0.795,
            -0.003,
            5,
            1,
            18,
            [0.071, -0.17, 0.219, 23, 77, 0, 0, 0, 0],
            [-0.036, -0.1024, 0.205, 82, 30, -1, -11, 0, 0],
            1,
        ],
        4: [
            0,
            0.795,
            -0.003,
            5,
            1,
            18,
            [0.071, -0.17, 0.219, 23, 77, 0, 0, 0, 0],
            [-0.029, -0.1050, 0.197, 82, 30, -1, -11, 0, 0],
            1,
        ],
        7: [
            -0.006,
            0.789,
            -0.006,
            5,
            6,
            12,
            [-0.013, -0.141, 0.207, 39, 63, 2, -2, 0, 0],
            [0.009, -0.025, 0.212, 62, 9, 4, 6, 0, 0],
            0.4,
        ],
        10: [
            -0.021,
            0.778,
            -0.016,
            4,
            18,
            4,
            [-0.183, -0.024, 0.126, 67, 40, 6, -9, 0, 0],
            [-0.041, -0.035, 0.268, 45, -29, 3, 4, 0, 0],
        ],
        13: [
            -0.034,
            0.765,
            -0.023,
            1,
            26,
            -2,
            [-0.252, 0.125, 0.017, 72, 6, 4, -17, 0, 0],
            [-0.119, 0.006, 0.283, 41, -34, 2, 5, 0, 0],
        ],
        15: [
            -0.023,
            0.775,
            -0.011,
            0,
            20,
            -4,
            [-0.22, 0.183, -0.022, 64, -8, 2, -20, 0, 0],
            [0.005, -0.038, 0.255, 51, -33, 1, 5, 0, 0],
        ],
        16: [
            -0.01,
            0.79,
            0.005,
            3,
            11,
            -3,
            [-0.18, 0.219, 0.075, 77, 3, 2, -14, 0, 0],
            [0.038, -0.045, 0.229, 58, -31, 2, 7, 0, 0],
        ],
        17: [
            0.007,
            0.798,
            0.025,
            6,
            -3,
            -2,
            [-0.145, 0.220, 0.173, 81, 6, 1, -14, 0, 0],
            [0.146, -0.107, 0.14, 64, -29, 2, 4, 0, 0],
        ],
        18: [
            0.026,
            0.795,
            0.041,
            10,
            -15,
            0,
            [-0.102, 0.187, 0.265, 83, 6, -2, -20, 0.68, 0],
            [0.177, -0.154, 0.05, 69, -27, 1, 4, 0, 0],
        ],
        19: [
            0.041,
            0.78,
            0.053,
            14,
            -24,
            3,
            [-0.044, 0.076, 0.348, 77, -6, -3, -3, 0.88, 0],
            [0.203, -0.189, -0.018, 72, -23, 0, 2, 0, 0],
        ],
        21: [
            0.049,
            0.758,
            0.055,
            18,
            -32,
            7,
            [0.116, -0.173, 0.281, 62, -19, -6, 22, 1, 0],
            [0.193, -0.247, -0.062, 65, -15, 0, 4, 0, 0],
        ],
        24: [
            0.04,
            0.756,
            0.051,
            17,
            -29,
            7,
            [0.132, -0.269, 0.136, 46, -39, -5, 15, 0.57, 0.4],
            [0.17, -0.257, -0.065, 61, -19, 0, 4, 0, 0],
        ],
        28: [
            0.026,
            0.778,
            0.029,
            11,
            -16,
            5,
            [0.042, -0.285, 0.126, 39, -23, 0, 7, 0.15, 0.8],
            [0.116, -0.293, 0.005, 50, -19, 0, 2, 0, 0],
        ],
        32: [
            0.01,
            0.79,
            0.009,
            6,
            -2,
            4,
            [-0.064, -0.299, 0.113, 33, -15, 0, 2, 0, 1],
            REST,
        ],
    },
}


def plan(name, grid):
    rows = TABLE[name]
    a = [[*r[:6], *r[6], *r[7], r[8] if len(r) > 8 else 0] for r in rows.values()]
    return PchipInterpolator(list(rows), a)(grid)


def frame(config, name, row):
    B, p, parent, roll, inv = config
    x, y, z, lean, yaw, head = row[:6]
    pitch = lean * 0.5
    heel = 0
    pos = {"Root": np.zeros(3), "Hips": np.array([x, y, z])}
    D = {"Root": np.eye(3), "Hips": rot(0, pitch)}
    report = {}

    def place(k, q):
        par = parent[k]
        pos[k] = pos[par] + D[par] @ (p[k] - p[par])
        D[k] = q

    for side, s in [("Left", 1), ("Right", -1)]:
        up, lo, ft, toe = [side + n for n in ["UpperLeg", "LowerLeg", "Foot", "Toes"]]
        place(up, np.eye(3))
        hgt, advance = roll(heel)
        ankle = np.array([s * 0.145, hgt, s * 0.105]) + rot(s * 18)[:, 2] * advance
        pole = rot(s * 23)[:, 2]
        knee, n = bend(
            pos[up],
            ankle,
            np.linalg.norm(p[lo] - p[up]),
            np.linalg.norm(p[ft] - p[lo]),
            pole,
        )
        original = p[lo] - p[up]
        base = unit(p[ft] - p[up])
        original -= base * (original @ base)
        D[up] = axis(knee - pos[up], n) @ axis(p[lo] - p[up], original).T
        place(lo, axis(ankle - knee, n) @ axis(p[ft] - p[lo], original).T)
        place(ft, rot(s * 18, heel))
        place(toe, D[ft])
        report[side] = {"knee": degrees(pos[up] - knee, ankle - knee)}
    for k, w in [("Spine", 0.4), ("Chest", 0.77), ("UpperChest", 1)]:
        place(
            k, rot(yaw * (0.45 + 0.55 * w), pitch + (lean - pitch) * w, yaw * 0.10 * w)
        )
    place("Neck", rot(yaw * 0.75, (head + lean) * 0.5))
    place("Head", rot(yaw * 0.45, head))
    q = {}
    for side, s in [("Left", 1), ("Right", -1)]:
        shoulder, up, lo, hand = [
            side + n for n in ["Shoulder", "UpperArm", "LowerArm", "Hand"]
        ]
        dx, dy, dz, wing, twist, radial, flex, loosen, relax = (
            row[6:15] if s < 0 else row[15:24]
        )
        place(
            shoulder,
            D["UpperChest"]
            @ rot(-s * 6, 0, s * (4 + np.clip(13 * (dy + 0.10) / 0.25, 0, 12))),
        )
        place(up, np.eye(3))
        A = pos[up]
        W = A + np.array([dx, dy, dz])
        a = np.radians(wing)
        pole = np.array([s * np.sin(a), -np.cos(a), -0.62])
        reach = np.linalg.norm(A - W)
        require(0.13 < reach < 0.373, f"Bad reach {side} {reach} {row}")
        elbow, n = bend(
            A, W, np.linalg.norm(p[lo] - p[up]), np.linalg.norm(p[hand] - p[lo]), pole
        )
        u = unit(elbow - A)
        f = unit(W - elbow)
        X = u * s
        Y = unit(np.cross(f, X))
        D[up] = np.column_stack([X, Y, np.cross(X, Y)])
        axis_lo = np.column_stack([s * f, Y, s * np.cross(f, Y)])
        D[lo] = R.from_rotvec(np.radians(twist) * f).as_matrix() @ axis_lo
        palm = D[lo] @ rot(-s * radial, 0, -s * flex)
        place(lo, D[lo])
        # The forearm bind has a slight longitudinal offset.
        place(hand, palm)
        report[side].update(
            elbow=degrees(-u, f), wrist=degrees(f, palm[:, 0] * s), twist=twist
        )
        if s < 0:
            obj = palm @ BASIS
            orig = pos[hand] + obj @ np.array(SPEC[name][0]) / 1000
        q.update(fingers(inv, side, name, loosen, relax, row[-1]))
    for k, d in D.items():
        par = parent[k]
        r = D[par] @ B[par][:3, :3] if par else np.eye(3)
        q[k] = R.from_matrix(r.T @ d @ B[k][:3, :3]).as_quat()
    return pos, q, report, orig, obj, D


def sample(cfg, name):
    n, cut = ITEMS[name]
    grid = np.arange(n * 4 + 1) / 4
    t = (grid / 30).astype("<f4")
    seq = [frame(cfg, name, row) for row in plan(name, grid)]
    p, q, report, o, m, _ = zip(*seq)
    o = np.array(o)
    m = np.array(m)
    i = cut * 4
    anchor = o[i].copy()
    tau = (grid[i:] - cut) / 30
    # After release the object moves independently of the hand and the caster.
    velocity = np.array(
        {
            "card": [0.55, 0.65, 6.5],
            "bead": [0.43, 4.6, 4.4],
            "cube": [0.65, -0.40, 10.6],
        }[name]
    )
    spin = {"card": [0, 0, 24], "bead": [4, 0, 1], "cube": [6, 1, 4]}[name]
    o[i:] = (
        anchor
        + tau[:, None] * velocity
        - 0.5 * tau[:, None] ** 2 * np.array([0, 9.81, 0])
    )
    m[i:] = m[i] @ R.from_rotvec(tau[:, None] * spin).as_matrix()
    hip = np.array([v["Hips"] for v in p], dtype="<f4")
    curves = {k: continuous([v[k] for v in q]) for k in q[0]}
    full = dict(time=t, hip=hip, origin=o, rotation=m, held=grid < cut, **curves)
    if name == "cube":
        full["cube_position"] = prop.turn(prop.geometry()["cube"][0], grid)
    stats = {
        s: {
            k: [
                float(min(r[s][k] for r in report)),
                float(max(r[s][k] for r in report)),
            ]
            for k in report[0][s]
        }
        for s in h.SIDES
    }
    return full, stats, velocity, curves


def solve(doc, arr):
    cfg = calibration(doc, arr)
    OUT.mkdir(parents=True, exist_ok=True)
    result = {}
    events = {}
    for name, (n, cut) in ITEMS.items():
        clip = "chr_throw_" + name
        (src,) = [a for a in doc["animations"] if a["name"] == clip]
        require(
            all(
                np.allclose(arr(s["input"]).ravel(), np.arange(n + 1) / 30)
                for s in src["samplers"]
            ),
            "Timing",
        )
        data, stats, vel, curves = sample(cfg, name)
        for step in [1, 4]:
            count = 4 * n // step + 1
            np.savez(
                OUT / (clip + f"_{count}.npz"),
                **{k: v[::step] for k, v in data.items()},
                release=cut / 30,
                launch=data["origin"][4 * cut],
                velocity=vel,
            )
        events[clip] = dict(
            ev_release=cut,
            launch=data["origin"][4 * cut].tolist(),
            velocity=vel.tolist(),
            ranges=stats,
        )
        result[clip] = data["time"], data["hip"], curves
    (OUT / "events.json").write_text(json.dumps(events, indent=2), encoding="utf8")
    return result


if __name__ == "__main__":
    raw, doc, arr = read(SOURCE)
    require(hashlib.sha256(raw).hexdigest() == h.MODEL, "Wrong control")
    print(list(solve(doc, arr)))
