"""Offer a wild berry to the earth companion in normalized 428 space."""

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
from motion534_prop import TARGET, PLACEMENT, TURN, SOCKET, MOUTH, verify_target

OUT = h.BASE / "motion534/body"
NAME = "chr_item_use_other"
COUNT = 41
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
    # Pelvis height and shift, lumbar and upper flexion, yaw, berry or empty
    # pinch aim, finger extension, opposition, hand direction and roll.
    # fmt: off
    rows={
        0:[.811,-.041,12,22,3,-.132,.963,.31,1,1,18,27,19],
        3:[.791,-.060,15,26,4,-.151,.925,.333,1,1,17,30,19],
        6:[.745,-.091,21,35,6,-.18,.831,.365,1,1,13,39,20],
        9:[.670,-.115,28,47,9,-.212,.693,.389,1,1,9,52,23],
        12:[.590,-.127,36,58,11,-.232,.542,.409,1,1,4,56,24],
        15:[.528,-.129,42,67,12,-.241,.428,.447,1,1,1,58,27],
        18:[.503,-.124,44,71,13,-.224,.383,.496,1,1,0,58,30],
        20:[.501,-.121,44,71,13,*TARGET,1,1,0,58,31],
        21:[.502,-.122,44,71,13,-.215,.377,.511,1,.94,0,58,31],
        23:[.512,-.127,43,69,12,-.229,.402,.473,1,.36,1,58,29],
        26:[.562,-.127,39,62,10,-.253,.508,.401,.89,0,3,58,24],
        30:[.663,-.106,30,48,8,-.247,.676,.344,.61,0,3,59,16],
        34:[.747,-.071,20,35,5,-.226,.776,.291,.33,0,0,64,9],
        38:[.806,-.037,13,22,3,-.183,.863,.224,.09,0,0,68,5],
        40:[.817,-.030,11,19,2,-.173,.876,.210,0,0,0,69,4]}
    # fmt: on
    return PchipInterpolator(list(rows), list(rows.values()))(grid)


def frame(config, row):
    B, p, parent, inv = config
    y, z, pitch, lean, yaw, x0, y0, z0, amount, grip, direction, dip, roll = row
    a = (lean - 19) / 52
    pos = {"Root": np.zeros(3), "Hips": np.array([-0.053 * a, y, z])}
    D = {"Root": np.eye(3), "Hips": rot(yaw * 0.45, pitch)}
    report = {}

    def place(k, q):
        par = parent[k]
        pos[k] = pos[par] + D[par] @ (p[k] - p[par])
        D[k] = q

    for side, s in [("Left", 1), ("Right", -1)]:
        up, lo, ft, toe = [side + n for n in ["UpperLeg", "LowerLeg", "Foot", "Toes"]]
        place(up, np.eye(3))
        ankle = np.array([s * 0.189, 0.14315, s * 0.033 - 0.024])
        pole = rot(s * 25)[:, 2]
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
        place(ft, rot(s * 25))
        place(toe, D[ft])
        report[side] = {"knee": degrees(pos[up] - knee, ankle - knee)}
    for k, w in [("Spine", 0.4), ("Chest", 0.77), ("UpperChest", 1)]:
        place(
            k, rot(yaw * (0.45 + 0.55 * w), pitch + (lean - pitch) * w, yaw * 0.32 * w)
        )
    place("Neck", rot(yaw * 0.56, lean * 0.7 + 9))
    place("Head", rot(yaw * 0.25, lean * 0.45 + 24))
    poses = {}
    for side, s in [("Left", 1), ("Right", -1)]:
        shoulder, up, lo, hand = [
            side + n for n in ["Shoulder", "UpperArm", "LowerArm", "Hand"]
        ]
        place(shoulder, D["UpperChest"] @ rot(-s * (6 + 8 * a), 0, -s * 4))
        place(up, np.eye(3))
        A = pos[up]
        if s == 1:
            W = A + np.array([0.072 + 0.043 * a, -0.319 + 0.141 * a, 0.105 + 0.038 * a])
            F = rot(-8 - 20 * a, 61 - 50 * a)
            angle = np.radians(8 + 7 * a)
        else:
            F = rot(direction, dip)
            angle = np.radians(roll)
        X = F[:, 2] * s
        Y = F @ np.array([s * np.cos(angle), -np.sin(angle), 0])
        palm = np.column_stack([X, Y, np.cross(X, Y)])
        if s < 0:
            W = np.array([x0, y0, z0]) - palm @ SOCKET
        pole = np.array([s * 0.75, -0.50, -0.88])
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


def evidence(doc, arr):
    takes = json.loads((h.BASE / "motion519/observations.json").read_bytes())
    horse, treat = ([r for r in takes[k]["rows"]] for k in ("horse", "treat"))
    require(horse[4][0] == 2410 and horse[4][5] and horse[5][5] is None, "Transfer cue")
    require(
        treat[4][0] == 150
        and np.linalg.norm(np.subtract(treat[4][4], treat[4][6])) < 3,
        "Recipient",
    )
    (seq,) = [a for a in doc["animations"] if a["name"] == NAME]
    require(
        all(
            np.allclose(arr(s["input"]).ravel(), np.arange(COUNT) / 30)
            for s in seq["samplers"]
        ),
        "Clock",
    )
    verify_target()
    return [takes[k]["url"] for k in ("horse", "treat")]


def solve(doc, arr):
    config = calibration(doc, arr)
    url = evidence(doc, arr)
    grid = np.arange(4 * (COUNT - 1) + 1) / 4
    rows = plan(grid)
    pos, q, reports = zip(*(frame(config, row) for row in rows))
    curves = {k: continuous([v[k] for v in q]) for k in q[0]}
    points = {k: np.array([p[k] for p in pos]) for k in pos[0]}
    time = (grid / 30).astype("<f4")
    hip = points["Hips"].astype("<f4")
    origin = rows[:, 5:8]
    F = R.from_euler("YXZ", rows[:, 10:13], degrees=True).as_matrix()
    rotation = F @ F[80].T
    frame0 = np.array([[0, -1, 0], [0, 0, 1], [-1, 0, 0]])
    T = frame0 @ config[0]["RightHand"][:3, :3]
    mount = np.eye(4)
    mount[:3, 3] = config[0]["RightHand"][:3, :3].T @ SOCKET
    mount[:3, :3] = T.T @ F[80].T
    OUT.mkdir(parents=True, exist_ok=True)
    channels = dict(
        time=time,
        hip=hip,
        origin=origin,
        rotation=rotation,
        visible=grid <= 20,
        **curves,
    )
    for n, step in [(41, 4), (161, 1)]:
        np.savez(
            OUT / (NAME + f"_{n}.npz"),
            **{k: v[::step] for k, v in channels.items()},
            mount=mount,
            stone_origin=PLACEMENT,
            stone_rotation=TURN,
            impact=MOUTH,
        )
    np.savez(OUT / "world.npz", **points)
    events = dict(
        name=NAME,
        url=url,
        event={"ev_release": 20},
        dense_key=80,
        impact=MOUTH.tolist(),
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
