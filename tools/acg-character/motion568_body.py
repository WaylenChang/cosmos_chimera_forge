"""Two-hand placement on level ground in the 428 bind, preserving f22."""

import json
import hashlib
import numpy as np
from scipy.spatial.transform import Rotation as R, Slerp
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
import motion568_prop as prop

OUT = h.BASE / "motion568/body"
NAME = "chr_trap_place"
COUNT = 40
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
        loose = hand_pose(
            side,
            inv,
            dict(
                zip(
                    h.DIGITS[1:],
                    [[12, 12, 9], [13, 16, 11], [16, 19, 12], [19, 23, 15]],
                )
            ),
            [[17, 6, 21], [19, 6, 6], [13, 4, 1]],
        )
        hands[side] = r, offset, fingers, loose
    return B, p, parent, roll, hands


def plan(grid):
    # hips Y Z, pelvic pitch, torso pitch, heel rise, wrist drop, wrist forward and release.
    # fmt: off
    rows={
      0:[.782,-.003,10,21,0,.257,.182,0],
      4:[.764,-.014,14,30,0,.263,.183,0],
      8:[.706,-.042,24,47,2,.274,.168,0],
      12:[.605,-.071,36,65,8,.284,.141,0],
      16:[.488,-.077,48,81,15,.297,.115,0],
      20:[.408,-.059,56,91,19,.314,.087,0],
      22:[.408,-.059,56,91,19,.314,.087,0],
      24:[.408,-.059,56,91,19,.314,.087,.62],
      26:[.424,-.062,55,88,18,.299,.078,1],
      29:[.491,-.072,47,77,14,.279,.08,1],
      33:[.638,-.049,30,49,6,.258,.112,1],
      37:[.766,-.014,13,24,0,.294,.109,1],
      39:[.798,-.007,8,13,0,.322,.094,1]}
    # fmt: on
    return PchipInterpolator(list(rows), list(rows.values()))(grid)


def frame(config, row):
    B, p, parent, roll, hands = config
    y, z, pitch, lean, heel, drop, dz, release = row
    yaw = 0
    pos = {"Root": np.zeros(3), "Hips": np.array([0, y, z])}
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
        ankle = np.array([s * 0.184, hgt, 0]) + rot(s * 26)[:, 2] * advance
        pole = rot(s * 34)[:, 2]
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
        place(ft, rot(s * 26, heel))
        place(toe, D[ft])
        report[side] = {"knee": degrees(pos[up] - knee, ankle - knee)}
    for k, w in [("Spine", 0.4), ("Chest", 0.77), ("UpperChest", 1)]:
        place(
            k, rot(yaw * (0.45 + 0.55 * w), pitch + (lean - pitch) * w, yaw * 0.32 * w)
        )
    place("Neck", rot(0, lean * 0.76 + 13))
    place("Head", rot(0, lean * 0.54 + 29))
    q = {}
    for side, s in [("Left", 1), ("Right", -1)]:
        shoulder, up, lo, hand = [
            side + n for n in ["Shoulder", "UpperArm", "LowerArm", "Hand"]
        ]
        place(shoulder, D["UpperChest"] @ rot(-s * 4, 0, 0))
        place(up, np.eye(3))
        A = pos[up]
        r, offset, fingers, loose = hands[side]
        basis = rot(0, prop.ANGLE)
        palm = basis @ r
        origin = np.array(
            [
                0,
                A[1] - drop - prop.HEIGHT - 0.066 * basis[2, 1],
                A[2] + dz + 0.066 * basis[1, 1],
            ]
        )
        W = (
            origin
            + prop.grip(s)
            + basis @ offset
            + np.array(
                [
                    s * 0.051 * release,
                    0.049 * release + 0.070 * release**2 * (1 - release),
                    0.070 * release**2 * np.clip((lean - 43) / 35, 0, 1),
                ]
            )
        )
        pole = np.array([s * 0.61, -0.57, -1])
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
        for k in fingers:
            q[k] = Slerp([0, 1], R.from_quat([fingers[k], loose[k]]))(
                release if "Thumb" in k else 1 - (1 - release) ** 1.75
            ).as_quat()
    for k, d in D.items():
        par = parent[k]
        r = D[par] @ B[par][:3, :3] if par else np.eye(3)
        q[k] = R.from_matrix(r.T @ d @ B[k][:3, :3]).as_quat()
    return pos, q, report, origin


def solve(doc, arr):
    config = calibration(doc, arr)

    (seq,) = [a for a in doc["animations"] if a["name"] == NAME]
    require(
        all(
            np.allclose(arr(s["input"]).ravel(), np.arange(COUNT) / 30)
            for s in seq["samplers"]
        ),
        "Time drift",
    )
    grid = np.arange(4 * (COUNT - 1) + 1) / 4
    pos, q, reports, origin = zip(*(frame(config, row) for row in plan(grid)))
    curves = {k: continuous([v[k] for v in q]) for k in q[0]}
    points = {k: np.array([p[k] for p in pos]) for k in pos[0]}
    time = (grid / 30).astype("<f4")
    hip = points["Hips"].astype("<f4")
    OUT.mkdir(parents=True, exist_ok=True)
    origin = np.array(origin)
    origin[88:] = origin[88]
    channels = dict(
        time=time,
        hip=hip,
        origin=origin,
        rotation=np.broadcast_to(np.eye(3), (len(grid), 3, 3)),
        **curves,
    )
    for n, step in [(40, 4), (157, 1)]:
        np.savez(
            OUT / (NAME + f"_{n}.npz"),
            **{k: v[::step] for k, v in channels.items()},
            impact=origin[88],
        )
    np.savez(OUT / "world.npz", **points)
    events = dict(
        name=NAME,
        event={"ev_spawn_fx": 22},
        impact=origin[88].tolist(),
        loop=False,
        joint_ranges={},
    )
    for s in h.SIDES:
        events["joint_ranges"][s] = {}
        for k in reports[0][s]:
            v = [float(r[s][k]) for r in reports]
            events["joint_ranges"][s][k] = [min(v), max(v)]
    (OUT / "events.json").write_text(json.dumps(events, indent=2), encoding="utf8")
    return {NAME: (time, hip, curves)}


if __name__ == "__main__":
    raw, doc, arr = read(SOURCE)
    require(hashlib.sha256(raw).hexdigest() == h.MODEL, "Wrong control")
    solve(doc, arr)
    print((OUT / "events.json").read_text())
