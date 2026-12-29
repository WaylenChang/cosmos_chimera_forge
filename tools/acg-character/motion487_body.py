"""Original pick swing with two grips, braced legs and right-hand mounting."""

import csv
import motion487_prop as prop
import json
import hashlib
import numpy as np
from scipy.spatial.transform import Rotation as R
import motion429_hands as h
from motion429_rig import require
from motion431_legs import profile
from motion433_guard import unit, axis, bend, degrees, rot
from motion430_fist import hand_pose
from motion433_grip import grip
from motion436_gloves import THUMB
from motion465_body import continuous
from human_deformation import read
from scipy.interpolate import PchipInterpolator

YAW = {"Left": -38.0, "Right": 28.0}
UPPER = -0.040

OUT = h.BASE / "motion487/body"
NAME = "chr_mine_pick"
COUNT = 36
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
    hands = {side: grip(side, inv) for side in h.SIDES}
    for side in h.SIDES:
        imposed = hand_pose(side, inv, thumb=THUMB)
        for link in h.LINKS:
            k = side + "Thumb" + link
            hands[side][2][k] = imposed[k]
    hands["Right"][2].update(
        hand_pose(
            "Right",
            inv,
            {
                "Index": (35.25, 51, 47.5),
                "Middle": (36.8, 54, 50),
                "Ring": (35.2, 51, 47),
                "Little": (27.8, 51, 46),
            },
            THUMB,
        )
    )
    return B, p, {k: v["parent"] for k, v in rig["bones"].items()}, hands


def plan():
    # Pelvis y,z, pitch, torso pitch,yaw. Then handle x,y,z and YXZ angles.
    # fmt: off
    ready=[.795,.014,8,19,4, -.055,1.025,.393,0,25,5]
    k={0:ready,
       3:[.790,.010,8,17,1, -.066,1.083,.411,0,11,5],
       6:[.804,-.004,4,8,-5, -.095,1.246,.396,-2,-15,8],
       9:[.823,-.016,0,-3,-12, -.141,1.414,.304,-5,-36,9],
       11:[.821,-.014,0,-4,-13, -.158,1.464,.287,-6,-44,9],
       12:[.818,-.004,4,1,-10, -.148,1.440,.32,-5,-31,8],
       14:[.789,.023,15,24,-3, -.091,1.179,.495,-2,12,4],
       15:[.757,.044,23,35,1, -.061,.985,.518,0,43,3],
       16:[.730,.057,28,44,4, -.045,.832,.491,0,71,0],
       17:[.731,.056,27,43,4, -.046,.84,.485,0,69,0],
       20:[.737,.051,25,41,4, -.048,.864,.474,0,62,1],
       24:[.750,.040,21,35,3, -.055,.890,.459,0,52,2],
       30:[.782,.021,14,25,2, -.060,.961,.414,0,36,4],
       35:ready}
    x=PchipInterpolator(list(k),list(k.values()))(np.arange(COUNT))
    x[:,5:8]+=PchipInterpolator([0,3,6,9,11,12,13,14,16,24,30,35],[[0,.035,-.047],[0,.022,-.043],[0,.01,-.054],[0,-.015,-.058],[.02,-.024,-.067],[.012,-.01,-.055],[.01,.00,-.01],[0,-.03,.023],[0,-.027,.033],[0,0,-.025],[0,.013,-.041],[0,.035,-.047]])(np.arange(COUNT))
    # fmt: on
    return x


def frame(config, row, params=(0.8, 0.54, -0.55)):
    B, p, parent, hands = config
    y, z, pitch, lean, yaw, *handle = row
    origin = np.array(handle[:3])
    tool = rot(*handle[3:])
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
        ankle = np.array([s * 0.185, 0.14315, s * 0.12 - 0.016])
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
        place(k, rot(yaw * (0.45 + 0.55 * w), pitch + (lean - pitch) * w))
    place("Neck", rot(yaw * 0.56, lean * 0.7 + 9))
    place("Head", rot(yaw * 0.25, lean * 0.4 + 17))
    mounts = {}
    for side, s in [("Left", 1), ("Right", -1)]:
        shoulder, up, lo, hand = [
            side + n for n in ["Shoulder", "UpperArm", "LowerArm", "Hand"]
        ]
        place(shoulder, D["UpperChest"] @ rot(-s * 9, 0, s * (-3 if s == 1 else 3)))
        place(up, np.eye(3))
        # Each grip has its own azimuth on a shared shaft. The palm cannot slide.
        length = -0.150 if s == 1 else UPPER
        yaw = YAW[side]
        frame, center, fingers, mount = hands[side]
        basis = rot(yaw)
        A = pos[up]
        W = origin + tool @ (basis @ center + [0, length, 0])
        pole = np.array([s * (params[0] if s == 1 else params[1]), -1.0, params[2]])
        if s < 0:
            aim = tool @ basis @ frame @ unit(p[hand] - p[lo])
            ray = unit(W - A)
            best = unit(-aim + ray * (ray @ aim))
            pole = unit(pole - ray * (ray @ pole)) * 0.42 + 0.58 * best
        if np.linalg.norm(A - W) > 0.3720:
            raise ValueError(side + str(round(np.linalg.norm(A - W), 3)))
        elbow, n = bend(
            A, W, np.linalg.norm(p[lo] - p[up]), np.linalg.norm(p[hand] - p[lo]), pole
        )
        u = unit(elbow - A)
        f = unit(W - elbow)
        X = u * s
        Y = unit(np.cross(f, X))
        D[up] = np.column_stack([X, Y, np.cross(X, Y)])
        palm = tool @ basis @ frame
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
        adjust = np.eye(4)
        adjust[:3, :3] = basis
        adjust[1, 3] = length
        mounts[side] = mount @ np.linalg.inv(adjust)
    q = {}
    for k, d in D.items():
        par = parent[k]
        r = D[par] @ B[par][:3, :3] if par else np.eye(3)
        q[k] = R.from_matrix(r.T @ d @ B[k][:3, :3]).as_quat()
    for side in h.SIDES:
        q.update(hands[side][2])
    return pos, q, report, mounts


def evidence():
    raw = json.loads((OUT.parent / "observations.json").read_bytes())
    (shot,) = [r for r in raw if r["id"] == NAME and "SPvZ16v9g24" in r["url"]]
    pts = {row[0]: dict(zip(shot["keys"].split()[2:], row[2:])) for row in shot["rows"]}
    require(
        pts[399]["edge"][1] >= pts[399]["shelf"][1] - 2
        and pts[433]["head_eye"][1] < pts[434]["head_eye"][1] < pts[435]["head_eye"][1],
        "Tool sequence",
    )
    require(
        pts[429]["head"][1] < pts[435]["head"][1]
        and pts[396]["edge"][0] > pts[396]["pelvis"][0],
        "Direction",
    )
    with (h.BASE / "motion429/all-actions.csv").open(encoding="utf-8-sig") as f:
        (row,) = [r for r in csv.DictReader(f) if r["clip"] == NAME]
    require(
        any("ev_hit" in s and '"frame": 16' in s for s in row.values()), "Hit timing"
    )
    return shot["url"]


def solve(doc, arr):
    config = calibration(doc, arr)
    url = evidence()
    grid = np.arange(4 * (COUNT - 1) + 1) / 4
    rows = PchipInterpolator(np.arange(COUNT), plan())(grid)
    pos, q, report, mount = zip(*(frame(config, row) for row in rows))
    curves = {k: continuous([v[k] for v in q]) for k in q[0]}
    points = {k: np.array([p[k] for p in pos]) for k in pos[0]}
    time = (grid / 30).astype("<f4")
    hip = points["Hips"].astype("<f4")
    origin = rows[:, 5:8]
    rotation = R.from_euler("YXZ", rows[:, 8:], degrees=True).as_matrix()
    mesh = prop.geometry()["pickaxe"][0]
    strike = mesh @ rotation[64].T + origin[64]
    target = strike[strike[:, 1].argmin()]
    require(np.linalg.norm(target - prop.TARGET) < 0.004, "Impact ledge")
    static = dict(
        mount=mount[0]["Right"], left_mount=mount[0]["Left"], ore_origin=target
    )
    channels = dict(time=time, hip=hip, origin=origin, rotation=rotation, **curves)
    OUT.mkdir(exist_ok=True, parents=True)
    for count, step in [(36, 4), (141, 1)]:
        np.savez(
            OUT / (NAME + f"_{count}.npz"),
            **{k: v[::step] for k, v in channels.items()},
            **static,
        )
    np.savez(OUT / "world.npz", **points)
    events = dict(
        name=NAME,
        url=url,
        base_count=COUNT,
        dense_count=len(grid),
        event_index={36: 16, 141: 64},
        impact=target.tolist(),
        joint_ranges={},
    )
    for s in h.SIDES:
        events["joint_ranges"][s] = {}
        for k in report[0][s]:
            values = [float(r[s][k]) for r in report]
            events["joint_ranges"][s][k] = [min(values), max(values)]
    (OUT / "events.json").write_text(json.dumps(events, indent=2), encoding="utf8")
    return {NAME: (time, hip, curves)}


if __name__ == "__main__":
    raw, doc, arr = read(SOURCE)
    require(hashlib.sha256(raw).hexdigest() == h.MODEL, "Wrong model")
    solve(doc, arr)
    print((OUT / "events.json").read_text())
