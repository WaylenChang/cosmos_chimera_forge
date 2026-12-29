"""Reach, pluck and draw a single berry in normalized 428 space."""

import json
import hashlib
import numpy as np
from scipy.spatial.transform import Rotation as R
import motion429_hands as h
from motion429_rig import require
from motion431_legs import profile
from motion433_guard import unit, axis, bend, degrees, rot
from motion430_fist import hand_pose
from motion465_body import continuous
from human_deformation import read
from scipy.interpolate import PchipInterpolator
from motion511_prop import TARGET, BASE, SOCKET
from motion511_sources import source

OUT = h.BASE / "motion511/body"
NAME = "chr_gather_forage"
COUNT = 42
SOURCE = h.SRC / "amemori_sumiha.glb"


def calibration(doc, arr):
    B = profile(doc, arr)
    p = {k: v[:3, 3] for k, v in B.items()}
    rig = json.loads((h.BASE / "motion429/rig.json").read_bytes())
    for k in rig["core"]:
        require(
            np.linalg.norm(p[k] - rig["bones"][k]["origin_m"]) < 1e-6, "Bind mismatch"
        )
    inv = {k: np.linalg.inv(v) for k, v in B.items()}
    return B, p, {k: v["parent"] for k, v in rig["bones"].items()}, inv


def fingers(side, inv, amount, grip):
    if side == "Left":
        curl = np.array(
            [[18, 22, 12], [22, 27, 15], [23, 30, 19], [27, 33, 20]]
        ) + amount * np.array([5, 8, 4])
        thumb = [[17, 10, 13], [20, 10, 7], [13, 7, 1]]
    else:
        loose = np.array([[15, 23, 12], [19, 26, 14], [21, 29, 16], [24, 32, 19]])
        aim = np.array([[8, 13, 7], [12, 16, 11], [14, 20, 14], [17, 25, 14]])
        closed = np.array([[23, 36, 30], [23, 30, 20], [28, 38, 23], [33, 42, 25]])
        curl = loose + (aim - loose) * amount + (closed - aim) * grip
        thumb = np.array([[17, 19, 16], [18, 13, 7], [12, 3, 4]]) + grip * np.array(
            [[2, 4, -5], [1, 6, -10], [-2, 5, -10]]
        )
    return hand_pose(side, inv, dict(zip(h.DIGITS[1:], curl)), thumb)


def plan(grid):
    # Height, root depth, hip bend, upper bend, yaw, picking hand aim,
    # extension, opposition, horizontal direction, dip, and palm roll.
    # fmt: off
    rows={
        0:[.842,-.01,4,10,1,-.175,.905,.144,0,0,2,69,2],
        4:[.834,-.022,8,17,3,-.195,.872,.208,.12,0,2,66,3],
        8:[.792,-.059,17,31,6,-.213,.811,.303,.38,0,4,62,5],
        12:[.728,-.083,26,45,11,-.229,.709,.381,.75,0,7,56,7],
        16:[.670,-.099,33,56,14,-.218,.613,.426,1,0,9,53,9],
        18:[.651,-.108,35,61,15,-.202,.568,.435,1,.28,10,52,10],
        20:[.642,-.109,36,63,15,*TARGET,1,.72,10,52,10],
        21:[.640,-.109,36,63,15,*TARGET,1,1,10,52,10],
        22:[.640,-.109,36,63,15,*TARGET,1,1,10,52,10],
        23:[.643,-.109,36,62,15,-.193,.562,.438,1,1,10,52,10],
        26:[.662,-.102,34,57,14,-.195,.626,.415,1,1,9,47,14],
        30:[.720,-.083,28,46,11,-.177,.762,.385,1,1,12,38,18],
        34:[.788,-.050,17,31,7,-.139,.907,.365,1,1,14,29,23],
        38:[.829,-.016,8,17,4,-.098,1.018,.357,1,1,15,22,28],
        41:[.838,-.010,6,14,3,-.093,1.049,.362,1,1,16,20,29]}
    # fmt: on
    return PchipInterpolator(list(rows), list(rows.values()))(grid)


def frame(config, row):
    B, p, parent, inv = config
    y, z, pitch, lean, yaw, x0, y0, z0, amount, grip, direction, dip, roll = row
    a = (lean - 10) / 53
    pos = {"Root": np.zeros(3), "Hips": np.array([-0.06 * a, y, z])}
    D = {"Root": np.eye(3), "Hips": rot(yaw * 0.45, pitch)}
    report = {}

    def place(k, q):
        par = parent[k]
        pos[k] = pos[par] + D[par] @ (p[k] - p[par])
        D[k] = q

    for side, s in [("Left", 1), ("Right", -1)]:
        up, lo, ft, toe = [side + n for n in ["UpperLeg", "LowerLeg", "Foot", "Toes"]]
        place(up, np.eye(3))
        ankle = np.array([s * 0.167, 0.14315, -s * 0.035 - 0.018])
        pole = rot(s * 18)[:, 2]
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
        place(ft, rot(s * 18))
        place(toe, D[ft])
        report[side] = {"knee": degrees(pos[up] - knee, ankle - knee)}
    for k, w in [("Spine", 0.4), ("Chest", 0.77), ("UpperChest", 1)]:
        place(
            k, rot(yaw * (0.45 + 0.55 * w), pitch + (lean - pitch) * w, yaw * 0.32 * w)
        )
    place("Neck", rot(yaw * 0.56, lean * 0.7 + 9))
    place("Head", rot(yaw * 0.25, lean * 0.40 + 19))
    poses = {}
    for side, s in [("Left", 1), ("Right", -1)]:
        shoulder, up, lo, hand = [
            side + n for n in ["Shoulder", "UpperArm", "LowerArm", "Hand"]
        ]
        place(shoulder, D["UpperChest"] @ rot(-s * (6 + 8 * a), 0, -s * 4))
        place(up, np.eye(3))
        A = pos[up]
        if s == 1:
            W = A + np.array([0.043 + 0.056 * a, -0.330 + 0.158 * a, 0.095 + 0.024 * a])
            F = rot(-7 - 13 * a, 70 - 54 * a)
            angle = np.radians(8 + 7 * a)
        else:
            F = rot(direction, dip)
            angle = np.radians(roll)
        X = F[:, 2] * s
        Y = F @ np.array([s * np.cos(angle), -np.sin(angle), 0])
        palm = np.column_stack([X, Y, np.cross(X, Y)])
        if s < 0:
            W = np.array([x0, y0, z0]) - palm @ SOCKET
        pole = np.array([s * 0.65, -0.54, -0.85])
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
        poses.update(fingers(side, inv, amount, grip))
    q = {}
    for k, d in D.items():
        par = parent[k]
        r = D[par] @ B[par][:3, :3] if par else np.eye(3)
        q[k] = R.from_matrix(r.T @ d @ B[k][:3, :3]).as_quat()
    q.update(poses)
    return pos, q, report


def evidence():
    shots = source()
    flowers, crouch, stance, pinch = [
        {i[0]: dict(zip(s["keys"].split()[2:], i[2:])) for i in s["rows"]}
        for s in shots
    ]
    require(
        flowers[340]["head"][1] < flowers[380]["head"][1]
        and flowers[400]["reach_hand"][1] > flowers[460]["reach_hand"][1],
        "Reach evidence",
    )
    require(
        crouch[7]["wrist"][0] < crouch[21]["wrist"][0]
        and stance[36]["hip"][1] > stance[108]["hip"][1],
        "Lowering",
    )
    require(3356 in pinch and 3364 in pinch, "Close detail")
    line = next(
        r
        for r in open("docs/pipeline/characters/skeleton_actions.md", encoding="utf8")
        if "| `chr_gather_forage` |" in r
    )
    require("42 | | | `ev_release@22`" in line, "Contract drift")
    return [s["url"] for s in shots]


def solve(doc, arr):
    config = calibration(doc, arr)
    url = evidence()
    grid = np.arange(4 * (COUNT - 1) + 1) / 4
    rows = plan(grid)
    pos, q, reports = zip(*(frame(config, row) for row in rows))
    curves = {k: continuous([v[k] for v in q]) for k in q[0]}
    points = {k: np.array([p[k] for p in pos]) for k in pos[0]}
    time = (grid / 30).astype("<f4")
    hip = points["Hips"].astype("<f4")
    origin = rows[:, 5:8].copy()
    origin[grid <= 22] = TARGET
    rotation = R.from_euler("YXZ", rows[:, 10:13], degrees=True).as_matrix()
    rotation = rotation @ rotation[88].T
    rotation[grid <= 22] = np.eye(3)
    OUT.mkdir(parents=True, exist_ok=True)
    channels = dict(time=time, hip=hip, origin=origin, rotation=rotation, **curves)
    for n, step in [(42, 4), (165, 1)]:
        np.savez(
            OUT / (NAME + f"_{n}.npz"),
            **{k: v[::step] for k, v in channels.items()},
            plant_origin=BASE,
            impact=TARGET,
        )
    np.savez(OUT / "world.npz", **points)
    events = dict(
        name=NAME,
        url=url,
        event={"ev_release": 22},
        dense_key=88,
        impact=TARGET.tolist(),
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
