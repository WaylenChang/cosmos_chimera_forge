"""An original equipment retrieval for Amemori on the 428 bind."""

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
from motion433_grip import grip
from motion436_gloves import THUMB
from motion558_prop import PIVOT, HANDLE, HINGE

OUT = h.BASE / "motion558/body"
NAME = "chr_backpack_open"
COUNT = 61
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
    r, grip_offset, fingers, mount = grip("Right", inv)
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
        (r, grip_offset, fingers),
        B,
        p,
        {k: v["parent"] for k, v in rig["bones"].items()},
        inv,
    )


def plan(grid):
    # Height, fore shift, trunk, head, yaw, offset from dock in chest space, pouch pitch,
    # lid lift, left approach, search depth and reach, right easing away.
    # fmt: off
    rows={
    0:[.838,-.004,4,12,0, 0,0,0,0,0,0,0,0,1],
    5:[.834,.001,6,18,-8, 0,0,0,0,0,.08,0,0,.5],
    8:[.833,.003,8,23,-14, 0,0,0,0,0,.12,0,0,.18],
    10:[.832,.004,9,25,-15, 0,0,0,0,0,.15,0,0,0],
    13:[.829,.002,9,25,-14, -.05,-.012,.017,-4,0,.20,0,0,0],
    16:[.827,0,9,27,-12, -.072,-.04,.145,-11,0,.28,0,0,0],
    20:[.829,-.004,8,27,-9, -.049,-.05,.355,-31,0,.48,0,0,0],
    24:[.832,-.005,7,29,-6, .062,-.031,.448,-47,53,.85,0,0,0],
    27:[.833,-.004,7,32,-4, .137,-.012,.461,-52,106,1,0,0,0],
    30:[.832,-.003,8,35,-3, .145,-.009,.456,-54,106,1,1,-.023,0],
    33:[.833,-.003,8,34,-3, .142,-.011,.46,-52,106,1,1,.013,0],
    35:[.833,-.004,7,32,-4, .137,-.012,.461,-52,106,1,0,0,0],
    38:[.832,-.005,7,29,-6, .062,-.031,.448,-47,53,.85,0,0,0],
    42:[.829,-.004,8,27,-9, -.049,-.05,.355,-31,0,.48,0,0,0],
    45:[.827,0,9,27,-12, -.072,-.04,.145,-11,0,.28,0,0,0],
    48:[.829,.002,9,25,-14, -.05,-.012,.017,-4,0,.20,0,0,0],
    50:[.832,.004,9,25,-15, 0,0,0,0,0,.15,0,0,0],
    52:[.833,.003,8,23,-14, 0,0,0,0,0,.12,0,0,.18],
    55:[.834,.001,6,18,-8, 0,0,0,0,0,.08,0,0,.5],
    60:[.838,-.004,4,12,0, 0,0,0,0,0,0,0,0,1]}
    # fmt: on
    return PchipInterpolator(list(rows), list(rows.values()))(grid)


def frame(config, row):
    (grip_frame, grip_offset, hold), B, p, parent, inv = config
    y, z, lean, head, yaw, dx, dy, dz, angle, lift, reach, dip, sweep, free = row
    a = -yaw / 15
    pitch = lean * 0.4
    neck = head * 0.58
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
    for k, w in [("Spine", 0.4), ("Chest", 1), ("UpperChest", 1)]:
        place(
            k, rot(yaw * (0.45 + 0.55 * w), pitch + (lean - pitch) * w, yaw * 0.32 * w)
        )
    place("Neck", rot(yaw * 0.56, neck))
    place("Head", rot(yaw * 2, head))

    D0 = D["Chest"]
    origin = pos["Chest"] + D0 @ (PIVOT - p["Chest"] + [dx, dy, dz])
    tool = D0 @ rot(0, angle)
    lid = tool @ rot(0, lift)
    lidbase = origin + (tool - lid) @ HINGE
    for side, s in [("Left", 1), ("Right", -1)]:
        shoulder, up, lo, hand = [
            side + n for n in ["Shoulder", "UpperArm", "LowerArm", "Hand"]
        ]
        place(shoulder, D["UpperChest"] @ rot(-s * 5, 0, -s * 3))
        place(up, np.eye(3))
        A = pos[up]
        if s == 1:
            u = rot(0, angle) @ rot(-164, 7)
            radial = unit(np.array([-0.42, -0.72, 0.58]))
            normal = unit(np.cross([0, 0.68, 0.81], radial))
            relax = np.column_stack([radial, normal, np.cross(radial, normal)])
            from scipy.spatial.transform import Slerp

            palm = (
                D0
                @ Slerp([0, 0.65, 1], R.from_matrix([relax, rot(-134, -12), u]))(
                    reach
                ).as_matrix()
            )
            search = np.array([0.155, 1.294, 0.218])
            delta = np.clip((reach - 0.84) / 0.16, 0, 1)
            search = (1 - delta) * search + delta * (
                PIVOT
                + [dx, dy, dz]
                + rot(0, angle)
                @ np.array([0.134, 0.102 - 0.03625 * dip, -0.028 + 0.53 * sweep])
            )
            target = (1 - reach) * np.array([0.231, 1.012, 0.112]) + reach * search
            W = pos["Chest"] + D0 @ (target - p["Chest"])
            pole = D0 @ np.array([1.0, -0.55 + 0.22 * reach, -0.7 + reach])
        else:
            handle = tool @ rot(0, 90)
            palm = handle @ grip_frame
            W = (
                origin
                + tool @ HANDLE
                + handle @ grip_offset
                + D0 @ np.array([-0.042 * free, -0.141 * free, 0.220 * free])
            )
            pole = D0 @ np.array(
                [-0.7, 0.55 + 0.5 * np.clip(1 - dz / 0.32, 0, 1), -0.84]
            )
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
    relaxed = hand_pose(
        "Right",
        inv,
        dict(
            zip(h.DIGITS[1:], [[13, 13, 9], [16, 18, 11], [18, 22, 12], [20, 24, 13]])
        ),
        [[17, 6, 21], [19, 6, 6], [13, 4, 1]],
    )
    for k in hold:
        q[k] = Slerp([0, 1], R.from_quat([hold[k], relaxed[k]]))(
            min(free * 1.9, 1)
        ).as_quat()
    q.update(
        hand_pose(
            "Left",
            inv,
            dict(
                zip(
                    h.DIGITS[1:],
                    [[21, 26, 14], [16, 18, 11], [18, 22, 12], [20, 24, 13]],
                )
            ),
            [[17, 6, 21], [19, 6, 6], [13, 4, 1]],
        )
    )
    return pos, q, report, origin, tool, lidbase, lid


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
    pos, q, reports, origin, rotation, lidbase, lid = zip(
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
        lid_origin=np.array(lidbase),
        lid_rotation=np.array(lid),
        visible=((grid >= 10) & (grid <= 50)),
        **curves,
    )
    for n, step in [(61, 4), (241, 1)]:
        np.savez(
            OUT / (NAME + f"_{n}.npz"), **{k: v[::step] for k, v in channels.items()}
        )
    np.savez(OUT / "world.npz", **points)
    events = dict(name=NAME, event={}, loop=False, joint_ranges={})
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
