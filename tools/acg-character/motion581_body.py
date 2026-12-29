"""Independent 428 standard bearer on a staggered stance."""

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
import motion581_prop as prop

OUT = h.BASE / "motion581/body"
NAME = "chr_sup_war_banner_plant"
COUNT = 36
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
    return B, p, parent, roll, hands


def plan(grid):
    # Hip X Y Z, lean, yaw, head, mid-grip target XYZ, shaft roll/pitch, banner turn, opening.
    # fmt: off
    rows={
      0:[0,.759,-.022,7,8,2,.014,1.14,.349,24,1,8,0],
      4:[.018,.738,-.028,10,14,4,.053,1.117,.34,28,0,11,0],
      8:[.006,.749,-.018,7,8,1,.03,1.18,.356,-12,0,12,0],
      11:[-.017,.782,-.005,3,-4,-4,-.034,1.299,.327,-19,-6,4,0],
      14:[-.037,.804,.004,1,-10,-8,-.084,1.372,.302,-9,-7,-8,0],
      16:[-.036,.795,.002,1,-9,-5,-.092,1.363,.298,-1,-5,-9,0],
      18:[-.042,.75,.015,8,-11,6,-.104,1.213,.326,1,1,-10,.04],
      20:[-.047,.699,.033,14,-12,13,-.101,1.05,.351,0,0,-10,.18],
      21:[-.049,.696,.036,15,-12,13,-.101,1.05,.351,0,0,-10,.38],
      24:[-.046,.709,.033,13,-11,10,-.101,1.05,.351,0,0,-10,.82],
      28:[-.042,.729,.026,11,-10,5,-.101,1.05,.351,0,0,-10,1],
      35:[-.038,.741,.021,10,-9,4,-.101,1.05,.351,0,0,-10,1]}
    # fmt: on
    # Arm plane and grip roll follow the reach while keeping both centres fixed to the shaft.
    guide = {
        0: [-35, 1.0, 37, 1.00],
        4: [-37, 1.08, 41, 1.0],
        8: [-35, 0.76, 36, 1.32],
        11: [-47, 0.89, 29, 1.48],
        14: [-54, 1.24, 33, 1.5],
        16: [-52, 1.32, 39, 1.49],
        18: [-49, 1.21, 49, 1.39],
        20: [-35, 0.82, 54, 1.27],
        24: [-31, 0.7, 53, 1.21],
        28: [-28, 0.67, 48, 1.16],
        35: [-26, 0.65, 45, 1.09],
    }
    return np.column_stack(
        [
            PchipInterpolator(list(keys), list(keys.values()))(grid)
            for keys in (rows, guide)
        ]
    )


def frame(config, row):
    B, p, parent, roll, hands = config
    (
        x,
        y,
        z,
        lean,
        yaw,
        head,
        tx,
        ty,
        tz,
        rake,
        pole_pitch,
        turn,
        opening,
        al,
        pl,
        ar,
        pr,
    ) = row
    pitch = lean * 0.5
    standard = rot(turn, pole_pitch, rake)
    origin = np.array([tx, ty, tz]) - standard[:, 1] * 0.17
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
        ankle = np.array([s * 0.179, hgt, -s * 0.104]) + rot(s * 26)[:, 2] * advance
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
    place("Neck", rot(yaw * 0.75, (head + lean) * 0.5))
    place("Head", rot(yaw * 0.45, head))
    q = {}
    for side, s in [("Left", 1), ("Right", -1)]:
        shoulder, up, lo, hand = [
            side + n for n in ["Shoulder", "UpperArm", "LowerArm", "Hand"]
        ]
        place(
            shoulder,
            D["UpperChest"]
            @ rot(-s * 4, 0, s * (3 + 9 * np.clip((ty - 1.17) / 0.21, 0, 1))),
        )
        place(up, np.eye(3))
        A = pos[up]
        r, offset, fingers = hands[side]
        angle, plane = (al, pl) if s > 0 else (ar, pr)
        basis = standard @ rot(angle)
        palm = basis @ r
        W = origin + standard[:, 1] * prop.GRIP[side] + basis @ offset
        pole = np.array([s * np.sin(plane), -np.cos(plane), -0.59])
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
    return pos, q, report, origin, standard, prop.posed(opening)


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
    pos, q, reports, origin, rotation, positions = zip(
        *(frame(config, row) for row in plan(grid))
    )
    curves = {k: continuous([v[k] for v in q]) for k in q[0]}
    points = {k: np.array([p[k] for p in pos]) for k in pos[0]}
    time = (grid / 30).astype("<f4")
    hip = points["Hips"].astype("<f4")
    OUT.mkdir(parents=True, exist_ok=True)
    origin = np.array(origin)
    rotation = np.array(rotation)
    contact = origin - 0.88 * rotation[:, :, 1]
    require(
        np.allclose(contact[80:], contact[80])
        and abs(contact[80, 1]) < 1e-6
        and contact[:80, 1].min() > 0,
        "Ground",
    )
    channels = dict(
        time=time,
        hip=hip,
        origin=origin,
        rotation=rotation,
        banner_position=np.array(positions, dtype="<f4"),
        contact=contact,
        **curves,
    )
    for n, step in [(36, 4), (141, 1)]:
        np.savez(
            OUT / (NAME + f"_{n}.npz"),
            **{k: v[::step] for k, v in channels.items()},
            impact=contact[80],
        )
    np.savez(OUT / "world.npz", **points)
    events = dict(
        name=NAME,
        event={"ev_spawn_fx": 20},
        impact=contact[80].tolist(),
        loop=False,
        pole_vertices=prop.STAFF,
        cloth_vertices=prop.MOVING,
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
