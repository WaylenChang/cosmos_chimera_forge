"""An original reading loop for Amemori on the 428 bind."""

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
from motion539_prop import LEFT, WRIST, edge, page_position

OUT = h.BASE / "motion539/body"
NAME = "chr_handbook_open"
COUNT = 60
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
    fingers = hand_pose(
        "Left",
        inv,
        dict(
            zip(h.DIGITS[1:], [[11.5, 8, 6], [10.2, 7.5, 6], [11.5, 8, 6], [15, 10, 7]])
        ),
        [[12, 17, 15], [14, 23, -4], [8, 1, -13]],
    )
    wrist = np.eye(4)
    wrist[:3, :3] = LEFT @ B["LeftHand"][:3, :3]
    wrist[:3, 3] = WRIST
    return (
        (fingers, np.linalg.inv(wrist)),
        B,
        p,
        {k: v["parent"] for k, v in rig["bones"].items()},
        inv,
    )


def plan(grid):
    # Pelvis Y Z and pitch, trunk lean, neck pitch, head pitch, torso yaw,
    # book X Y Z and incline, page travel, edge offsets, hand release.
    # fmt: off
    rows={
      0:[.838,-.005,3,6,20,34,1,.004,1.176,.330,26,0,-.048,-.047,.016,1],
      6:[.837,-.004,3,6,21,35,1,.004,1.174,.330,26,0,-.044,-.048,.014,.92],
      14:[.835,.001,4,8,22,38,-2,.006,1.158,.335,24,0,-.005,-.051,.004,.22],
      18:[.834,.002,4,8,23,39,-3,.008,1.154,.336,24,0,0,-.05,0,0],
      21:[.834,.003,4,8,23,39,-3,.008,1.154,.336,24,4,0,-.048,0,0],
      28:[.835,.004,4,7,22,36,-1,.003,1.157,.338,25,48,0,-.028,0,0],
      31:[.837,.004,3,7,21,35,1,0,1.160,.338,26,68,0,-.018,0,0],
      34:[.838,.003,3,7,20,34,2,-.004,1.163,.336,26,94,.009,-.015,.004,.08],
      39:[.839,0,3,6,20,33,3,-.008,1.168,.335,27,147,.114,-.021,.023,.45],
      44:[.839,-.003,3,6,20,34,2,-.005,1.174,.333,27,179,.165,-.031,.052,.86],
      47:[.838,-.004,3,6,20,34,2,-.002,1.175,.332,26,180,.172,-.039,.030,.95],
      54:[.838,-.005,3,6,20,34,1,.004,1.176,.330,26,180,.170,-.047,.016,1],
      59:[.838,-.005,3,6,20,34,1,.004,1.176,.330,26,180,.170,-.047,.016,1]}
    # fmt: on
    return PchipInterpolator(list(rows), list(rows.values()))(grid)


def frame(config, row):
    (hold, mount), B, p, parent, inv = config
    y, z, pitch, lean, neck, head, yaw, x0, y0, z0, incline, angle, dx, dy, dz, free = (
        row
    )
    a = (head - 34) / 5
    pos = {"Root": np.zeros(3), "Hips": np.array([0.006 * a, y, z])}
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
    place("Head", rot(yaw * 2, head))

    origin = np.array([x0, y0, z0])
    ic = np.radians(incline)
    tool = rot(yaw * 0.6, 0, yaw * 0.35) @ np.array(
        [[-1, 0, 0], [0, np.sin(ic), np.cos(ic)], [0, np.cos(ic), -np.sin(ic)]]
    )
    ex, ez = edge(angle)
    for side, s in [("Left", 1), ("Right", -1)]:
        shoulder, up, lo, hand = [
            side + n for n in ["Shoulder", "UpperArm", "LowerArm", "Hand"]
        ]
        place(shoulder, D["UpperChest"] @ rot(-s * (8 + 2 * a), 0, -s * 2))
        place(up, np.eye(3))
        A = pos[up]
        if s == 1:
            W = origin + tool @ WRIST
            palm = tool @ LEFT
            pole = np.array([0.65, -0.6, -0.8])
        else:
            W = origin + tool @ np.array(
                [ex + dx + 0.09672, dy - 0.06213, ez + dz + 0.0640]
            )
            palm = (
                tool
                @ R.from_euler(
                    "ZYX", [-44 + free * 2, -7 - free * 3, 101 - free * 4], degrees=True
                ).as_matrix()
            )
            pole = np.array([-1, -0.75, -0.65])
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
            "Right",
            inv,
            dict(
                zip(
                    h.DIGITS[1:],
                    np.array([[20, 26, 15], [13, 18, 10], [15, 21, 12], [18, 22, 15]])
                    + free * np.array([[-6, -7, -4], [1, 1, 1], [2, 2, 1], [3, 4, 2]]),
                )
            ),
            [[17, 6, 21], [19, 6, 6], [13, 4, 1]],
        )
    )
    return pos, q, report, origin, tool, angle


def evidence():
    shot = json.loads((h.BASE / "motion519/observations.json").read_bytes())["pages"]
    pts = {r[0]: dict(zip(shot["keys"].split()[2:], r[2:])) for r in shot["rows"]}
    require(
        shot["clip"] == NAME
        and pts[180]["right_palm"][0] < pts[180]["gutter"][0]
        and pts[220]["sheet_tip"][0] > pts[220]["gutter"][0]
        and pts[240]["sheet_tip"] is None,
        "Sheet direction",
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
        left_origin=np.array(origin),
        left_rotation=np.array(rotation),
        angle=np.array(contact),
        page_position=np.array([page_position(v) for v in contact], dtype="<f4"),
        page_visible=((grid > 3) & (grid < 51)),
        **curves,
    )
    for n, step in [(60, 4), (237, 1)]:
        np.savez(
            OUT / (NAME + f"_{n}.npz"),
            **{k: v[::step] for k, v in channels.items()},
            mount=config[0][-1],
            left_mount=config[0][-1],
        )
    np.savez(OUT / "world.npz", **points)
    events = dict(name=NAME, url=url, event={}, loop=True, joint_ranges={})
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
