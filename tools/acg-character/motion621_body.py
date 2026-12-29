"""Independent 428 tube support on a staggered stance."""

import json
import hashlib
import numpy as np
from scipy.spatial.transform import Rotation as R
from scipy.interpolate import PchipInterpolator
import motion429_hands as h
from motion429_rig import require
from motion433_guard import unit, axis, bend, degrees, rot
from motion430_fist import hand_pose
from motion465_body import continuous
from motion472_body import calibration as normalized
from human_deformation import read
from motion433_grip import grip
from motion436_gloves import THUMB
import motion621_prop as prop

OUT = h.BASE / "motion621/body"
SOURCE = h.SRC / "amemori_sumiha.glb"


def calibration(doc, arr):
    B, p, parent, roll = normalized(doc, arr)
    inv = {k: np.linalg.inv(v) for k, v in B.items()}
    hands = {}
    for side in h.SIDES:
        r, offset, fingers, mount = grip(side, inv)
        left = side == "Left"
        fingers.update(
            hand_pose(
                side,
                inv,
                dict(
                    zip(
                        h.DIGITS[1:],
                        [
                            [34.4 if left else 34.1, 51, 47.5],
                            [36.8, 54, 50],
                            [34.8 if left else 35.25, 51, 47],
                            [26.5 if left else 27.8, 51, 46],
                        ],
                    )
                ),
                THUMB,
            )
        )
        hands[side] = r, offset, fingers
    hands["Left"] = hand_pose(
        "Left",
        inv,
        dict(
            zip(h.DIGITS[1:], [[15, 21, 11], [18, 24, 12], [21, 29, 15], [25, 31, 17]])
        ),
        [[16, 9, 17], [18, 9, 9], [11, 6, 1]],
    )
    return B, p, parent, roll, hands


CLIPS = {"chr_wpn_blowgun_idle": 60, "chr_atk_blowgun_shot": 22}
# Upper body roll and elbow opening are independent of the camera.
# Hip xyz, lean, torso yaw, head tilt, x y z relative to lips, yaw and elevation of tube.
READY = [0.006, 0.792, 0, 6, 8, 3, -0.052, -0.226, 0.086, -36, 27]
SHOT = {
    0: READY,
    3: [0.001, 0.782, -0.008, 8, 12, 4, -0.082, -0.227, 0.091, -39, 28],
    6: [-0.008, 0.774, -0.007, 8, 14, 3, -0.075, -0.163, 0.077, -31, 15],
    9: [0.001, 0.782, 0.003, 6, 11, 1, -0.030, -0.062, 0.047, -19, 8],
    11: [0.012, 0.787, 0.012, 4, 8, 0, -0.007, -0.013, 0.018, -6, 3],
    12: [0.015, 0.785, 0.015, 4, 7, 0, 0, 0, 0, 0, 0],
    14: [0.018, 0.782, 0.019, 5, 7, 0, 0, 0, 0, 0, 0],
    15: [0.020, 0.780, 0.021, 6, 6, 0, 0, 0, 0, 0, 0],
    16: [0.021, 0.778, 0.021, 7, 6, 0, 0, -0.006, 0.016, -4, 1],
    18: [0.016, 0.78, 0.014, 8, 7, 2, -0.043, -0.105, 0.062, -24, 12],
    21: READY,
}


def tool_axis(az, elev, spin):
    basis = rot(az, -elev)
    return np.column_stack((basis[:, 0], -basis[:, 2], basis[:, 1])) @ rot(spin)


def plan(name, grid):
    guide = [
        [98, 1.42],
        [100, 1.42],
        [89, 1.43],
        [74, 1.36],
        [60, 1.19],
        [57, 1.11],
        [57, 1.11],
        [57, 1.11],
        [60, 1.15],
        [76, 1.39],
        [98, 1.42],
    ]
    if name == "chr_atk_blowgun_shot":
        return PchipInterpolator(list(SHOT), np.c_[list(SHOT.values()), guide])(grid)
    theta = 2 * np.pi * grid / 59
    return np.array(
        [
            np.r_[READY, guide[0]]
            + np.array(
                [
                    0.004,
                    0.004,
                    0.003,
                    -0.9,
                    -2,
                    -0.9,
                    0.005,
                    0.004,
                    -0.003,
                    1.8,
                    -1.4,
                    -2.0,
                    0.04,
                ]
            )
            * (1 - np.cos(t))
            * 0.5
            + np.array(
                [
                    0.001,
                    0.002,
                    0.002,
                    0.2,
                    0.4,
                    0.2,
                    0.002,
                    0.003,
                    0.002,
                    0.5,
                    0.4,
                    0.5,
                    0.02,
                ]
            )
            * np.sin(t)
            for t in theta
        ]
    )


def frame(config, row):
    B, p, parent, roll, hands = config
    x, y, z, lean, yaw, head, dx, dy, dz, az, elev, spin, plane = row
    a = 1 + dy / 0.251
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
        ankle = np.array([s * 0.143, hgt, s * 0.083]) + rot(s * 19)[:, 2] * advance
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
        place(ft, rot(s * 19, heel))
        place(toe, D[ft])
        report[side] = {"knee": degrees(pos[up] - knee, ankle - knee)}
    for k, w in [("Spine", 0.4), ("Chest", 0.77), ("UpperChest", 1)]:
        place(
            k, rot(yaw * (0.45 + 0.55 * w), pitch + (lean - pitch) * w, yaw * 0.10 * w)
        )
    place("Neck", rot(yaw * 0.46, (head + lean) * 0.5))
    place("Head", rot(yaw * 0.10, head))
    contact = pos["Head"] + D["Head"] @ prop.OFFSET
    spout = contact + np.array([dx, dy, dz])
    tool = tool_axis(az, elev, spin)
    origin = spout - prop.MOUTH * tool[:, 1]
    q = {}
    for side, s in [("Left", 1), ("Right", -1)]:
        shoulder, up, lo, hand = [
            side + n for n in ["Shoulder", "UpperArm", "LowerArm", "Hand"]
        ]
        place(
            shoulder,
            D["UpperChest"]
            @ rot(-s * (5 + 8 * a), 0, s * (4 + 10 * a if s < 0 else 1)),
        )
        place(up, np.eye(3))
        A = pos[up]
        if side == "Right":
            r, offset, fingers = hands[side]
            palm = tool @ r
            W = origin + tool @ offset
            pole = np.array([-np.sin(plane), -np.cos(plane), 0.16])
        else:
            W = A + np.array([0.089 + 0.061 * a, -0.31 + 0.053 * a, 0.096 - 0.067 * a])
            pole = np.array([0.62, -0.37, -1.0])
            fingers = hands["Left"]
        reach = np.linalg.norm(A - W)
        require(reach < 0.37209, f"Reach {side} {A} {W} {reach} {row}")
        elbow, n = bend(
            A, W, np.linalg.norm(p[lo] - p[up]), np.linalg.norm(p[hand] - p[lo]), pole
        )
        u = unit(elbow - A)
        f = unit(W - elbow)
        X = u * s
        Y = unit(np.cross(f, X))
        D[up] = np.column_stack([X, Y, np.cross(X, Y)])
        if side == "Left":
            palm = R.from_rotvec(
                np.radians(-13 - 11 * a) * f
            ).as_matrix() @ np.column_stack([f, Y, np.cross(f, Y)])
        v = palm @ unit(p[hand] - p[lo])
        align = R.from_quat(np.r_[np.cross(v, f), 1 + v @ f])
        place(lo, align.as_matrix() @ palm)
        place(hand, palm)
        require(np.linalg.norm(pos[hand] - W) < 2e-6, "Wrist drift")
        report[side].update(
            elbow=degrees(-u, f),
            wrist=np.degrees(align.magnitude()),
            twist=np.degrees(
                np.arctan2(D[lo][:, 2] @ Y, D[lo][:, 2] @ np.cross(f, Y) * s)
            ),
        )
        q.update(fingers)
    for k, d in D.items():
        par = parent[k]
        r = D[par] @ B[par][:3, :3] if par else np.eye(3)
        q[k] = R.from_matrix(r.T @ d @ B[k][:3, :3]).as_quat()
    return pos, q, report, origin, tool, contact


def solve(doc, arr):
    cfg = calibration(doc, arr)
    OUT.mkdir(parents=True, exist_ok=True)
    events = {}
    output = {}
    for name, n in CLIPS.items():
        (src,) = [a for a in doc["animations"] if a["name"] == name]
        require(
            all(
                np.allclose(arr(c["input"]).ravel(), np.arange(n) / 30)
                for c in src["samplers"]
            ),
            "Clock",
        )
        shot = name.endswith("shot")
        grid = np.arange(4 * (n - 1) + 1) / 4
        pos, q, report, o, m, contact = zip(
            *(frame(cfg, row) for row in plan(name, grid))
        )
        hip = np.asarray([p["Hips"] for p in pos], dtype="<f4")
        time = (grid / 30).astype("<f4")
        curves = {bone: continuous([v[bone] for v in q]) for bone in q[0]}
        o, m = np.array(o), np.array(m)
        aim = -m[:, :, 1]
        muzzle = o + prop.TIP * m[:, :, 1]
        spout = o + prop.MOUTH * m[:, :, 1]
        channels = dict(
            time=time,
            hip=hip,
            origin=o,
            rotation=m,
            muzzle=muzzle,
            contact=np.array(contact),
            mouthpiece=spout,
            aim=aim,
            **curves,
        )
        rel = 14 if shot else -1
        data = dict(release_frame=rel)
        if shot:
            impact = muzzle[56]
            target = impact + aim[56] * 3.6
            data.update(target=target, velocity=aim[56] * 8)
            channels.update(
                dart_origin=impact + ((grid - 14) / 30 * 8 + 0.032)[:, None] * aim[56],
                dart_rotation=np.tile(m[56], (len(grid), 1, 1)),
                dart_visible=grid >= 14,
            )
        B = cfg[0]
        r, offset, _ = cfg[-1]["Right"]
        wrist = np.eye(4)
        wrist[:3, :3] = r @ B["RightHand"][:3, :3]
        wrist[:3, 3] = offset
        data["mount"] = np.linalg.inv(wrist)
        for step in [1, 4]:
            count = len(grid[::step])
            np.savez(
                OUT / (name + f"_{count}.npz"),
                **data,
                **{k: v[::step] for k, v in channels.items()},
            )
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
        events[name] = dict(
            loop=not shot, events={"ev_release": 14} if shot else {}, joints=stats
        )
        output[name] = time, hip, curves
        print(name, stats["Right"])
    (OUT / "events.json").write_text(json.dumps(events, indent=2), encoding="utf8")
    return output


if __name__ == "__main__":
    raw, doc, arr = read(SOURCE)
    require(hashlib.sha256(raw).hexdigest() == h.MODEL, "Control")
    solve(doc, arr)
