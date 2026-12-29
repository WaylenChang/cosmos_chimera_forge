"""Two-palmed camp meal toss in normalized 428 space."""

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
from scipy.interpolate import PchipInterpolator, CubicHermiteSpline
from motion505_prop import RELEASE, POT, flight, SPLASH

OUT = h.BASE / "motion505/body"
NAME = "chr_cook_camp"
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
    return B, p, {k: v["parent"] for k, v in rig["bones"].items()}, inv


def fingers(side, inv, open_, relax):
    # Opposed cupping against the spherical flesh. A light roll on release
    # leaves the middle and ring fingers last to open.
    hold = np.array(
        [[16.027, 25, 17], [10.911, 22, 16], [9.7, 21, 16], [13.115, 24, 18]]
    )
    spread = np.array([[2, 4, 4], [4, 5, 4], [4, 6, 5], [5, 6, 6]])
    idle = np.array([[15, 20, 9], [17, 22, 11], [20, 25, 12], [22, 29, 14]])
    curl = hold + (spread - hold) * open_ + (idle - hold) * relax
    thumb = np.array([[18, 3.456, 13], [19, 12, 2], [13, 6, -4]])
    thumb = (
        thumb
        + (np.array([[19, 3, 12], [20, 4, 8], [12, 3, 3]]) - thumb) * open_
        + (np.array([[18, 10, 13], [20, 10, 7], [13, 6, 1]]) - thumb) * relax
    )
    return hand_pose(side, inv, dict(zip(h.DIGITS[1:], curl)), thumb)


def plan(grid):
    # Hip height, travel, hip and torso bend, yaw, focus YZ, palm spacing,
    # palm direction, roll, release, rest, elbow guide and asymmetric return.
    # fmt: off
    ready=[.833,-.018,4,8,-2, 1.100,.353,0,-18,-9,33,0,0,.72,0]
    knots={
        0:ready,
        5:[.831,-.020,4,8,-2,1.099,.352,0,-18,-9,33,0,0,.72,0],
        10:[.814,-.032,6,11,-4,1.033,.300,0,-23,-15,34,0,0,.85,0],
        12:[.814,-.029,6,11,-4,1.025,.302,0,-23,-15,34,0,0,.85,0],
        14:[.822,-.004,6,13,-2,1.118,.373,0,-17,-1,34,0,0,.72,0],
        15:[.829,.008,6,14,-1,*RELEASE[1:],0,-15,6,33,0,0,.62,0],
        16:[.834,.018,7,16,0,1.210,.460,.029,-12,10,36,.48,0,.50,0],
        17.5:[.838,.025,8,18,1,1.215,.517,.072,-8,9,36,.95,0,.40,0],
        20:[.836,.030,8,20,2,1.156,.549,.101,-3,-5,34,1,0,.37,0],
        24:[.829,.032,9,22,3,1.027,.497,.117,0,-26,23,.82,.18,.42,.35],
        28:[.823,.030,8,21,2,.935,.39,.129,4,-43,17,.46,.54,.46,.62],
        30:[.824,.024,7,18,1,.918,.330,.142,6,-48,12,.31,.69,.48,.8],
        34:[.829,.013,6,14,0,.894,.246,.150,8,-64,6,.05,.95,.62,1],
        39:[.828,.002,6,15,-1,.882,.201,.152,6,-72,1,0,1,.63,1],
        43:[.825,-.002,7,16,-2,.885,.213,.149,5,-70,2,0,1,.64,.92],
        49:[.826,-.012,6,12,-4,.975,.315,.111,-5,-38,12,.094,.75,.78,.65],
        54:[.830,-.017,5,9,-3,1.063,.356,.029,-14,-16,28,.1,.20,.77,.18],
        58:ready,59:ready}
    # fmt: on
    time = np.array(list(knots))
    path = PchipInterpolator(time, list(knots.values()))
    vel = path(time, 1)
    # Match carried and free-flight velocity precisely at release.
    vel[time == 15, 5:7] = [
        (SPLASH[1] + 0.05 - RELEASE[1] + 4.905 * 0.25) / 15,
        (SPLASH[2] - RELEASE[2]) / 15,
    ]
    return CubicHermiteSpline(time, path(time), vel)(grid)


def frame(config, row):
    B, p, parent, inv = config
    (
        y,
        z,
        pitch,
        lean,
        yaw,
        cy,
        cz,
        space,
        direction,
        elevation,
        roll,
        open_,
        relax,
        pole_x,
        lag,
    ) = row
    pos = {"Root": np.zeros(3), "Hips": np.array([0.0, y, z])}
    D = {"Root": np.eye(3), "Hips": rot(yaw * 0.45, pitch)}
    report = {}

    def place(k, q):
        par = parent[k]
        pos[k] = pos[par] + D[par] @ (p[k] - p[par])
        D[k] = q

    for side, s in [("Left", 1), ("Right", -1)]:
        up, lo, ft, toe = [side + n for n in ["UpperLeg", "LowerLeg", "Foot", "Toes"]]
        place(up, np.eye(3))
        ankle = np.array([s * 0.145, 0.14315, s * 0.062 - 0.014])
        pole = rot(s * 14)[:, 2]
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
        place(ft, rot(s * 14))
        place(toe, D[ft])
        report[side] = {"knee": degrees(pos[up] - knee, ankle - knee)}
    for k, w in [("Spine", 0.4), ("Chest", 0.77), ("UpperChest", 1)]:
        place(
            k, rot(yaw * (0.45 + 0.55 * w), pitch + (lean - pitch) * w, -yaw * 0.44 * w)
        )
    place("Neck", rot(yaw * 0.56, lean * 0.7 + 9))
    place("Head", rot(yaw * 0.25, lean * 0.40 + 19))
    poses = {}
    for side, s in [("Left", 1), ("Right", -1)]:
        shoulder, up, lo, hand = [
            side + n for n in ["Shoulder", "UpperArm", "LowerArm", "Hand"]
        ]
        place(shoulder, D["UpperChest"] @ rot(-s * 9, 0, s * (-2 + 4 * open_)))
        place(up, np.eye(3))
        F = rot(s * direction, -elevation)
        X = F[:, 2] * s
        Y = F @ np.array([s * np.cos(np.radians(roll)), -np.sin(np.radians(roll)), 0.0])
        palm = np.column_stack([X, Y, np.cross(X, Y)])
        center = np.array([s * space, cy + s * 0.006 * lag, cz + s * 0.014 * lag])
        W = center - palm @ np.array([s * 0.081, -0.06217684, 0.0])
        A = pos[up]
        pole = np.array([s * pole_x, -1.0, -0.27])
        reach = np.linalg.norm(A - W)
        require(reach < 0.37209, f"bad reach {reach} {side} {row}")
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
        poses.update(fingers(side, inv, open_, relax))
    q = {}
    for k, d in D.items():
        par = parent[k]
        r = D[par] @ B[par][:3, :3] if par else np.eye(3)
        q[k] = R.from_matrix(r.T @ d @ B[k][:3, :3]).as_quat()
    q.update(poses)
    return pos, q, report


def evidence():
    data = json.loads((h.BASE / "motion487/observations.json").read_bytes())
    (shot,) = [r for r in data if r["id"] == NAME]
    pts = {row[0]: dict(zip(shot["keys"].split()[2:], row[2:])) for row in shot["rows"]}
    require(
        pts[401]["palm"][0] > pts[406]["palm"][0]
        and pts[406]["ingredient"][1] < pts[401]["ingredient"][1],
        "Launch",
    )
    require(
        pts[416]["ingredient"][1] < pts[421]["ingredient"][1]
        and pts[426]["splash"][1] < pts[426]["rim"][1],
        "Landing",
    )
    require(all(v["fire"] for v in pts.values()), "Expected lit hearth")
    line = next(
        record
        for record in open(
            "docs/pipeline/characters/skeleton_actions.md", encoding="utf8"
        )
        if "| `chr_cook_camp` |" in record
    )
    require("60 | ✓ | | `ev_spawn_fx@30`" in line, "Contract drift")
    return shot["url"]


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
    origin, rotation, visible = flight(grid, rows)
    OUT.mkdir(parents=True, exist_ok=True)
    channels = dict(
        time=time, hip=hip, origin=origin, rotation=rotation, visible=visible, **curves
    )
    for n, step in [(60, 4), (237, 1)]:
        np.savez(
            OUT / (NAME + f"_{n}.npz"),
            **{k: v[::step] for k, v in channels.items()},
            pot_origin=POT,
            impact=SPLASH,
        )
    np.savez(OUT / "world.npz", **points)
    events = dict(
        name=NAME,
        url=url,
        source_window=[381, 451],
        release_frame=15,
        impact=SPLASH.tolist(),
        event={"ev_spawn_fx": 30},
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
