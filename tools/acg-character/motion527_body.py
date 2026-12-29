"""Single drink from a right-handed draught flask in normalized 428 space."""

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
from motion527_prop import MOUTH, OFFSET, RELATIVE
from motion433_grip import grip
from motion436_gloves import THUMB

OUT = h.BASE / "motion527/body"
NAME = "chr_item_use_self"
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
    frame, center, fingers, mount = grip("Right", inv)
    fingers.update(
        hand_pose(
            "Right",
            inv,
            dict(
                zip(
                    h.DIGITS[1:],
                    [[34.1, 51, 47.5], [36.8, 54, 50], [35.25, 51, 47], [27.8, 51, 46]],
                )
            ),
            THUMB,
        )
    )
    return (
        (frame, center, fingers, mount),
        B,
        p,
        {k: v["parent"] for k, v in rig["bones"].items()},
        inv,
    )


def plan(grid):
    # Height, depth, hip pitch, torso, neck, head, body yaw, tilt relative to
    # face, spout displacement from contact point and roll about shaft.
    # fmt: off
    rows={
        0:[.838,-.004,3,4,7,14,1,-3,-.147,-.175,.137,14],
        4:[.835,-.005,4,6,8,16,2,-5,-.151,-.185,.134,14],
        8:[.837,-.004,3,5,5,10,2,-18,-.123,-.144,.158,18],
        11:[.841,-.002,2,2,1,2,1,-35,-.067,-.077,.131,23],
        14:[.840,.001,1,-1,-5,-8,0,-48,-.012,-.017,.055,26],
        16:[.840,.002,1,-2,-9,-14,0,-53,-.002,-.003,.012,27],
        18:[.840,.002,0,-3,-13,-21,0,RELATIVE,0,0,0,28],
        21:[.841,.001,-1,-6,-20,-33,0,RELATIVE,0,0,0,31],
        24:[.842,.001,-2,-8,-24,-39,0,RELATIVE,0,0,0,33],
        26:[.842,.001,-2,-8,-24,-39,0,RELATIVE,0,0,0,33],
        28:[.841,.001,-1,-7,-21,-35,0,RELATIVE,0,0,0,32],
        31:[.840,.002,0,-3,-12,-21,0,RELATIVE,0,0,0,28],
        32:[.839,.002,1,-2,-9,-15,0,-52,-.003,-.006,.019,26],
        35:[.838,.001,2,2,-1,-3,1,-33,-.067,-.082,.128,22],
        38:[.836,-.002,3,4,4,6,2,-14,-.126,-.157,.142,17],
        40:[.838,-.004,3,4,5,8,2,-1,-.149,-.170,.134,14]}
    # fmt: on
    return PchipInterpolator(list(rows), list(rows.values()))(grid)


def frame(config, row):
    (right, center, hold, mount), B, p, parent, inv = config
    y, z, pitch, lean, neck, head, yaw, tilt, x0, y0, z0, roll = row
    a = (14 - head) / 53
    pos = {"Root": np.zeros(3), "Hips": np.array([0.018 * a, y, z])}
    D = {"Root": np.eye(3), "Hips": rot(yaw * 0.45, pitch)}
    report = {}

    def place(k, q):
        par = parent[k]
        pos[k] = pos[par] + D[par] @ (p[k] - p[par])
        D[k] = q

    for side, s in [("Left", 1), ("Right", -1)]:
        up, lo, ft, toe = [side + n for n in ["UpperLeg", "LowerLeg", "Foot", "Toes"]]
        place(up, np.eye(3))
        ankle = np.array([s * 0.139, 0.14315, s * 0.049 - 0.016])
        pole = rot(s * 12)[:, 2]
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
        place(ft, rot(s * 12))
        place(toe, D[ft])
        report[side] = {"knee": degrees(pos[up] - knee, ankle - knee)}
    for k, w in [("Spine", 0.4), ("Chest", 0.77), ("UpperChest", 1)]:
        place(
            k, rot(yaw * (0.45 + 0.55 * w), pitch + (lean - pitch) * w, yaw * 0.32 * w)
        )
    place("Neck", rot(yaw * 0.56, neck))
    place("Head", rot(yaw * 0.25, head))

    contact = pos["Head"] + D["Head"] @ OFFSET
    spout = contact + np.array([x0, y0, z0])
    tool = D["Head"] @ rot(0, tilt) @ rot(roll)
    origin = spout - tool[:, 1] * MOUTH
    for side, s in [("Left", 1), ("Right", -1)]:
        shoulder, up, lo, hand = [
            side + n for n in ["Shoulder", "UpperArm", "LowerArm", "Hand"]
        ]
        place(
            shoulder,
            D["UpperChest"]
            @ rot(-s * (5 + 7 * a), 0, -s * 3 if s == 1 else -2 - 11 * a),
        )
        place(up, np.eye(3))
        A = pos[up]
        if s == 1:
            W = A + np.array([0.052 + 0.022 * a, -0.349 + 0.009 * a, 0.061 - 0.021 * a])
            F = rot(-9, 76 - 4 * a)
            angle = np.radians(8 + 4 * a)
            X = F[:, 2]
            Y = F @ np.array([np.cos(angle), -np.sin(angle), 0])
            palm = np.column_stack([X, Y, np.cross(X, Y)])
            pole = np.array([s * 0.38, -0.1, -1])
        else:
            palm = tool @ right
            W = origin + tool @ center
            pole = np.array([-1.05, -1, 0.16])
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
    q = {}
    for k, d in D.items():
        par = parent[k]
        r = D[par] @ B[par][:3, :3] if par else np.eye(3)
        q[k] = R.from_matrix(r.T @ d @ B[k][:3, :3]).as_quat()
    q.update(hold)
    q.update(
        hand_pose(
            "Left",
            inv,
            dict(
                zip(
                    h.DIGITS[1:],
                    np.array([[17, 18, 10], [19, 24, 13], [25, 27, 14], [27, 30, 18]])
                    - a * np.array([5, 6, 3]),
                )
            ),
            [[17, 10, 13], [20, 10, 7], [13, 7, 1]],
        )
    )
    return pos, q, report, origin, tool, contact


def evidence():
    shot = json.loads((h.BASE / "motion519/observations.json").read_bytes())["drink"]
    pts = {r[0]: dict(zip(shot["keys"].split()[2:], r[2:])) for r in shot["rows"]}
    require(
        shot["clip"] == NAME
        and pts[50]["base"][1] > pts[50]["spout"][1]
        and abs(pts[100]["base"][1] - pts[100]["spout"][1]) < 3
        and pts[225]["base"][1] > pts[225]["spout"][1],
        "Sip angle",
    )
    require(
        max(
            np.linalg.norm(np.subtract(pts[k]["mouth"], pts[k]["spout"]))
            for k in (75, 100, 125, 150, 175, 200)
        )
        < 5,
        "Lip proximity",
    )
    return shot["url"]


def solve(doc, arr):
    config = calibration(doc, arr)
    url = evidence()
    (seq,) = [a for a in doc["animations"] if a["name"] == NAME]
    require(
        all(
            np.allclose(arr(s["input"]).ravel(), np.arange(COUNT) / 30)
            for s in seq["samplers"]
        ),
        "Time drift",
    )
    grid = np.arange(4 * (COUNT - 1) + 1) / 4
    pos, q, reports, origin, rotation, contact = zip(
        *(frame(config, row) for row in plan(grid))
    )
    curves = {k: continuous([v[k] for v in q]) for k in q[0]}
    points = {k: np.array([p[k] for p in pos]) for k in pos[0]}
    time = (grid / 30).astype("<f4")
    hip = points["Hips"].astype("<f4")
    OUT.mkdir(parents=True, exist_ok=True)
    channels = dict(
        time=time,
        hip=hip,
        origin=np.array(origin),
        rotation=np.array(rotation),
        contact=np.array(contact),
        **curves,
    )
    for n, step in [(41, 4), (161, 1)]:
        np.savez(
            OUT / (NAME + f"_{n}.npz"),
            **{k: v[::step] for k, v in channels.items()},
            mount=config[0][-1],
            impact=contact[96],
        )
    np.savez(OUT / "world.npz", **points)
    events = dict(
        name=NAME,
        url=url,
        event={"ev_spawn_fx": 24},
        dense_key=96,
        impact=contact[96].tolist(),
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
