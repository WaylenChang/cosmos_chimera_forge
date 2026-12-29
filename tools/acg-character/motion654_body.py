"""654 post-hit drop, bilateral withdrawal and return. Recompute from 428 binds."""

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
import motion625_prop as prop

OUT = h.BASE / "motion654/body"
SOURCE = h.SRC / "amemori_sumiha.glb"


def calibration(doc, arr):
    B, p, parent, roll = normalized(doc, arr)
    inv = {k: np.linalg.inv(v) for k, v in B.items()}
    hands = {}
    for side in h.SIDES:
        r, offset = prop.grip(1 if side == "Left" else -1)
        hands[side] = r, offset, prop.shape(inv, side)
    return B, p, parent, roll, hands


NAME = "chr_atk_harpoon_reel"
CLIPS = {NAME: 30}
# hip xyz, sagittal lean, yaw, head angle, barrel yaw / pitch, right elbow plane, left plane
# New knee load, wind, pull and settling beats. Film directions are relative cues only.
# Order after the elbow pole angles is sternum roll, right and left clavicle reach.
PULL = {
    0: [0.003, 0.784, -0.009, 3, -23, 1.5, 1, 1, 0.88, 0.35, 0, 9, 10],
    4: [0.015, 0.772, 0.018, 8, -20, 2, 1, 2.5, 0.91, 0.4, -2, 12, 11],
    7: [0.023, 0.751, 0.034, 12, -18, 3, 1, 4, 0.94, 0.46, -3, 14, 11],
    10: [0.021, 0.742, 0.041, 12, -19, 3, 1, 4, 0.93, 0.44, -3, 14, 12],
    12: [0.002, 0.74, 0.025, 6, -24, 1, 1, 3, 0.95, 0.37, -2, 8, 12],
    15: [-0.024, 0.743, -0.024, -5, -32, -1, 2, -2, 1.09, 0.29, -2, 3, 11],
    18: [-0.051, 0.736, -0.066, -12, -40, -2, 3, -7, 1.16, 0.28, -5, 1, 9],
    20: [-0.06, 0.729, -0.075, -13, -42, -1, 3, -8, 1.15, 0.27, -6, 0, 9],
    22: [-0.06, 0.731, -0.072, -10, -41, 1, 3, -8, 1.08, 0.28, -5, 1, 9],
    25: [-0.036, 0.746, -0.054, -2, -34, 2, 2, -5, 0.98, 0.34, -2, 2, 10],
    29: [-0.009, 0.772, -0.022, 3, -26, 2, 1, 0, 0.89, 0.37, 0, 7, 10],
}
PAD_TRAVEL = PchipInterpolator(
    list(PULL), np.array([-18, -22, -23, -24, -19, -5, 8, 14, 9, -1, -15]) * 0.001
)


def frame(config, row, travel):
    B, p, parent, roll, hands = config
    x, y, z, lean, yaw, head, az, elev, pr, pl, roll_bend, rear, fore = row
    pitch = lean * 0.35
    heel = 0
    pos = {"Root": np.zeros(3), "Hips": np.array([x, y, z])}
    D = {"Root": np.eye(3), "Hips": rot(yaw * 0.21, pitch, roll_bend * 0.15)}
    report = {}

    def place(k, q):
        par = parent[k]
        pos[k] = pos[par] + D[par] @ (p[k] - p[par])
        D[k] = q

    for side, s in [("Left", 1), ("Right", -1)]:
        up, lo, ft, toe = [side + n for n in ["UpperLeg", "LowerLeg", "Foot", "Toes"]]
        place(up, np.eye(3))
        hgt, advance = roll(heel)
        ankle = np.array([s * 0.151, hgt, s * 0.161]) + rot(s * 19)[:, 2] * advance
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
            k,
            rot(
                yaw * 0.88 * (0.45 + 0.55 * w),
                pitch + (lean - pitch) * w,
                roll_bend * w,
            ),
        )
    place("Neck", rot(yaw * 0.46, (head + lean) * 0.5))
    place("Head", rot(yaw * 0.10, head))
    tool = rot(az, -elev)
    q = {}
    for side, s in [("Right", -1), ("Left", 1)]:
        shoulder, up, lo, hand = [
            side + n for n in ["Shoulder", "UpperArm", "LowerArm", "Hand"]
        ]
        place(
            shoulder,
            D["UpperChest"]
            @ rot(-s * (fore if s > 0 else rear), 0, s * (8 + elev * 0.22)),
        )
        place(up, np.eye(3))
        A = pos[up]
        if side == "Right":
            origin = (
                A
                + np.array([-0.012, 0.018, 0.058])
                - tool @ prop.PAD
                + tool[:, 2] * travel
            )
        r, offset, fingers = hands[side]
        palm = tool @ r
        W = origin + tool @ offset
        plane = pr if side == "Right" else pl
        pole = np.array([s * np.sin(plane), -np.cos(plane), -0.2])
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
    return pos, q, report, origin, tool


def solve(doc, arr):
    cfg = calibration(doc, arr)
    OUT.mkdir(parents=True, exist_ok=True)
    (src,) = [a for a in doc["animations"] if a["name"] == NAME]
    require(
        all(
            np.allclose(arr(c["input"]).ravel(), np.arange(30) / 30)
            for c in src["samplers"]
        ),
        "Clock",
    )
    grid = np.arange(117) / 4
    pos, q, report, o, m = zip(
        *(
            frame(cfg, row, t)
            for row, t in zip(
                PchipInterpolator(list(PULL), list(PULL.values()))(grid),
                PAD_TRAVEL(grid),
            )
        )
    )
    hip = np.asarray([p["Hips"] for p in pos], dtype="<f4")
    time = (grid / 30).astype("<f4")
    curves = {bone: continuous([v[bone] for v in q]) for bone in q[0]}
    o, m = np.array(o), np.array(m)
    aim = m[:, :, 2]
    muzzle = o + m @ prop.MUZZLE
    target_z = PchipInterpolator(
        [0, 8, 10, 13, 17, 21, 25, 29],
        [3.75, 3.75, 3.745, 3.64, 3.06, 2.29, 2.02, 1.96],
    )(grid)
    target = np.column_stack(
        [
            np.full_like(grid, -0.04),
            PchipInterpolator([0, 9, 14, 20, 29], [1.34, 1.34, 1.32, 1.15, 1.14])(grid),
            target_z,
        ]
    )
    s = np.linspace(0, 1, 13)[None, :, None]
    nodes = (1 - s) * muzzle[:, None, :] + s * target[:, None, :]
    nodes[:, :, 1] -= (
        4
        * (s * (1 - s))[0, :, 0]
        * PchipInterpolator(
            [0, 7, 10, 20, 24, 29], [0.024, 0.008, 0.001, 0.002, 0.011, 0.044]
        )(grid)[:, None]
    )
    channels = dict(
        time=time,
        hip=hip,
        origin=o,
        rotation=m,
        muzzle=muzzle,
        aim=aim,
        nodes=nodes,
        target=target,
        **curves,
    )
    data = {}
    for side, mount in [("Left", "left_mount"), ("Right", "mount")]:
        r, offset, _ = cfg[-1][side]
        wrist = np.eye(4)
        wrist[:3, :3] = r @ cfg[0][side + "Hand"][:3, :3]
        wrist[:3, 3] = offset
        data[mount] = np.linalg.inv(wrist)
    for step in [1, 4]:
        count = len(grid[::step])
        np.savez(
            OUT / (NAME + f"_{count}.npz"),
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
    events = {NAME: dict(loop=False, events={"ev_spawn_fx": 10}, joints=stats)}
    print(stats)
    (OUT / "events.json").write_text(json.dumps(events, indent=2), encoding="utf8")
    return {NAME: (time, hip, curves)}


if __name__ == "__main__":
    raw, doc, arr = read(SOURCE)
    require(hashlib.sha256(raw).hexdigest() == h.MODEL, "Control")
    solve(doc, arr)
