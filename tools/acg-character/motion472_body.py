"""New half-kneel and sowing motion calibrated on the Amemori 428 bind."""

import csv
import json
import hashlib
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation as R, Slerp
from scipy.integrate import cumulative_trapezoid
from human_deformation import read
from motion429_rig import require
import motion429_hands as h
from motion431_legs import profile
from motion433_check import surface
from motion433_guard import unit, rot, axis, bend, degrees
from motion430_fist import hand_pose
from motion465_body import continuous
from motion472_prop import RELEASE, payload

NAME = "chr_farm_plant"
COUNT = 83
SOURCE = h.SRC / "amemori_sumiha.glb"
OUT = h.BASE / "motion472/body"


def calibration(doc, arr):
    rig = json.loads((h.BASE / "motion429/rig.json").read_bytes())
    B = profile(doc, arr)
    p = {k: v[:3, 3] for k, v in B.items()}
    for k in rig["core"]:
        require(
            np.linalg.norm(p[k] - rig["bones"][k]["origin_m"]) < 1e-6, "Bind mismatch"
        )
    parents = {k: v["parent"] for k, v in rig["bones"].items()}
    groups, n, faces, labels = surface(doc, arr)
    foot = groups["RightFoot"][1]
    outline = np.unique(
        (foot[:, :3] / foot[:, 3, None] - p["RightFoot"])[:, 1:].round(6), axis=0
    )
    # Integrate the rolling support curve. The lowest support point is instantaneously stationary.
    theta = np.linspace(0, 90, 361)
    d = np.radians(theta)
    high = np.max(outline @ np.vstack([-np.cos(d), np.sin(d)]), axis=0)
    forward = cumulative_trapezoid(high, d, initial=0)
    return B, p, parents, PchipInterpolator(theta, np.stack([high, forward], axis=1))


def frame(row, config):
    B, p, parent, roll = config
    x, y, z, pitch, lean, yaw, heel, roll_r, *arms = row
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
        if s > 0:
            ankle = np.array([0.311, 0.14315, 0.349])
            angle = 0
            foot_yaw = 41
            knee_yaw = 44
        else:
            hgt, dz = roll(heel)
            ankle = np.array([-0.143, hgt, -0.308 + dz])
            angle = heel
            foot_yaw = 0
            knee_yaw = 1
        pole = rot(knee_yaw)[:, 2]
        knee, n = bend(
            pos[up],
            ankle,
            np.linalg.norm(p[lo] - p[up]),
            np.linalg.norm(p[ft] - p[lo]),
            pole,
        )
        orig = p[lo] - p[up]
        base = unit(p[ft] - p[up])
        orig -= base * (base @ orig)
        D[up] = axis(knee - pos[up], n) @ axis(p[lo] - p[up], orig).T
        place(lo, axis(ankle - knee, n) @ axis(p[ft] - p[lo], orig).T)
        place(ft, rot(foot_yaw, angle))
        place(toe, D[ft])
        report[side] = {
            "knee": degrees(pos[up] - knee, ankle - knee),
            "ankle": degrees(knee - ankle, D[ft][:, 2]),
        }
    for k, w in [("Spine", 0.42), ("Chest", 0.77), ("UpperChest", 1)]:
        place(k, rot(yaw * w, pitch + (lean - pitch) * w))
    place("Neck", rot(yaw * 0.82, lean * 0.78 + 10))
    place("Head", rot(yaw * 0.6, lean * 0.62 + 19))
    for side, s in [("Left", 1), ("Right", -1)]:
        shoulder, up, lo, hand = [
            side + n for n in ["Shoulder", "UpperArm", "LowerArm", "Hand"]
        ]
        place(shoulder, D["UpperChest"] @ rot(-s * 8, 0, 0))
        place(up, np.eye(3))
        offset, dip, rear, bias, tilt, turn = arms[:6] if s == 1 else arms[6:]
        # Arm swing in world coordinates measured from straight down, with independent lateral reach.
        u = unit([offset, -np.cos(np.radians(dip)), np.sin(np.radians(dip))])
        f = unit([bias, -np.cos(np.radians(rear)), np.sin(np.radians(rear))])
        X = u * s
        Y = unit(np.cross(f, X))
        D[up] = np.column_stack([X, Y, np.cross(X, Y)])
        palm = (
            rot(turn) @ rot(0, tilt) @ rot(-90 * s) @ rot(0, roll_r if s < 0 else -28)
        )
        v = palm @ unit(p[hand] - p[lo])
        align = R.from_quat(np.r_[np.cross(v, f), 1 + v @ f])
        place(lo, align.as_matrix() @ palm)
        place(hand, palm)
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
    return pos, q, D, report


def plan():
    # Pelvis XYZ, pelvic and trunk pitch, trunk yaw, toe roll, right palm roll.
    # Then each arm uses upper-arm lateral/swing, forearm swing/lateral and hand pitch/yaw.
    # fmt: off
    rest=[0,.751,.035,5,10,0,38,-6, .24,13,69,-.34,17,-24, -.24,15,82,.32,12,18]
    keys={
      0:rest,
      6:[.013,.741,.036,9,17,0,41,-4, .24,13,68,-.34,17,-24, -.24,13,79,.30,12,18],
      16:[.021,.614,.075,18,30,0,60,-3, .27,7,61,-.35,24,-26, -.20,10,74,.28,15,16],
      25:[.012,.447,.14,30,45,0,81,-3, .12,3,58,-.40,29,-27, -.16,7,68,.21,19,13],
      32:[.006,.37650,.178,43,61,0,89,-5, -.08,0,50,-.36,32,-26, -.12,7,62,.18,20,12],
      37:[.006,.37650,.178,56,72,0,89,-5, -.12,0,45,-.34,34,-26, -.08,6,52,.15,26,10],
      39:[.006,.37650,.178,56,72,0,89,-5, -.12,0,45,-.34,34,-26, -.08,6,52,.15,26,10],
      43:[.006,.37650,.178,56,72,0,89,-5, -.12,0,45,-.34,34,-26, -.22,4,47,.02,27,7],
      47:[.006,.37650,.178,61,79,0,89,-5, -.04,-3,42,-.33,35,-23, -.29,2,43,-.02,31,3],
      53:[.006,.37650,.178,61,79,0,89,-5, -.11,-3,42,-.34,35.65,-23, -.08,2,44.3,.15,30.9,6],
      60:[.012,.447,.14,30,45,0,81,-3, .12,3,58,-.40,29,-27, -.16,7,68,.21,19,13],
      69:[.021,.614,.075,18,30,0,60,-3, .27,7,61,-.35,24,-26, -.20,10,74,.28,15,16],
      77:[.013,.741,.036,9,17,0,41,-4, .24,13,68,-.34,17,-24, -.24,13,79,.30,12,18],
      82:rest}
    # fmt: on
    rows = PchipInterpolator(list(keys), list(keys.values()))(np.arange(COUNT))
    # Track the rounded surface with a small change of forearm elevation.
    rows[:, 16] += PchipInterpolator(
        [0, 47, 48, 49, 50, 51, 52, 53, 54, 82],
        [0, 0, 0.07, 0.24, 0.43, 0.48, 0.37, 0.20, 0.04, 0],
    )(np.arange(COUNT))
    return rows


def animate(config):
    rows = plan()
    B = config[0]
    inv = {k: np.linalg.inv(m) for k, m in B.items()}
    frames = [frame(row, config) for row in rows]
    pos, q, D, report = zip(*frames)
    p = {k: np.array([v[k] for v in pos]) for k in pos[0]}
    m = {k: np.array([v[k] for v in D]) for k in D[0]}
    pc = {
        "Index": (35, 43, 31),
        "Middle": (51, 64, 38),
        "Ring": (54, 65, 41),
        "Little": (56, 68, 43),
    }
    tc = ((14, 20, 6), (18, 12, -4), (12, 5, -7))
    spread = {
        "Index": (9, 13, 6),
        "Middle": (10, 15, 8),
        "Ring": (12, 17, 10),
        "Little": (15, 19, 12),
    }
    loose = {
        "Index": (18, 20, 13),
        "Middle": (20, 23, 14),
        "Ring": (23, 25, 14),
        "Little": (26, 29, 17),
    }
    thumb = ((16, 10, 19), (17, 7, 10), (12, 5, 3))
    open_right = hand_pose("Right", inv, spread, thumb)
    clamped = hand_pose("Right", inv, pc, tc)
    right = hand_pose("Right", inv, loose, thumb)
    left = hand_pose("Left", inv, loose, thumb)
    open_left = hand_pose("Left", inv, spread, thumb)
    curves = {k: continuous([v[k] for v in q]) for k in q[0]}
    for poses, t in [
        (
            [clamped, clamped, open_right, open_right, right, right],
            [0, RELEASE, 43, 54, 67, 82],
        ),
        ([left, left, open_left, open_left, left, left], [0, 18, 36, 54, 71, 82]),
    ]:
        for k in poses[0]:
            progress = PchipInterpolator(t, np.arange(len(t)))(np.arange(COUNT))
            curves[k] = continuous(
                Slerp(np.arange(len(t)), R.from_quat([pose[k] for pose in poses]))(
                    progress.clip(0, len(t) - 1)
                ).as_quat()
            )
    return p, m, curves, report


def skin(doc, arr, p, m, q):
    from motion449_check import order_all
    from motion430_fist import deform

    g, n, faces, labels = surface(doc, arr)
    order, inv, _ = h.rig(doc, arr)
    order_all(doc, order)
    tracks = {(k, "rotation"): a for k, a in q.items()}
    tracks["Hips", "translation"] = p["Hips"]
    world = h.pose(doc["nodes"], order, tracks, COUNT)
    err = max(np.max(np.abs(world[k][:, :3, 3] - v)) for k, v in p.items())
    require(err < 1e-5, "FK drift")
    return (
        lambda i: deform(g, {k: world[k][i] @ inv[k] for k in g}, n) / 1000,
        faces,
        labels,
        world,
    )


def evidence():
    shots = {
        r["shot"]: r
        for r in json.loads((h.BASE / "motion459/observations.json").read_bytes())[
            "records"
        ]
        if r["clip"] == NAME
    }
    samples = {
        k: {row["frame"]: row["points"] for row in shot["observations"]}
        for k, shot in shots.items()
    }
    kneel = samples["kneel"]
    require(
        kneel[3379]["pelvis"][1] > kneel[3360]["pelvis"][1]
        and kneel[3436]["knee_a"][1] > kneel[3436]["knee_b"][1] + 25,
        "Knee order",
    )
    require(
        kneel[3626]["glove_a"][0] < kneel[3626]["knee_a"][0]
        and abs(kneel[3626]["glove_a"][0] - kneel[3626]["furrow"][0]) < 4,
        "Work side",
    )
    pinch = samples["pinch"]
    require(
        np.linalg.norm(
            np.subtract(pinch[2140]["active_tip"][:2], pinch[2140]["cell"][:2])
        )
        < 4,
        "Insert",
    )
    require(
        samples["cover"][4338]["glove_b"][1]
        > samples["cover"][4170]["glove_b"][1] + 50,
        "Closing sweep",
    )
    with (h.BASE / "motion429/expansion/sources/candidates.csv").open(
        encoding="utf-8-sig"
    ) as f:
        (row,) = [r for r in csv.DictReader(f) if r["clip"] == NAME]
    require(
        int(row["selected_samples"]) == COUNT
        and abs(float(row["duration_s"]) - (COUNT - 1) / 30) < 1e-6,
        "Duration drift",
    )
    return {
        k: dict(url=shots[k]["url"], reviewed=list(samples[k]))
        for k in ["kneel", "pinch", "cover"]
    }


def solve(doc, arr):
    config = calibration(doc, arr)
    reference = evidence()
    p, m, curves, report = animate(config)
    require(len(curves) == 53, "Core coverage")
    OUT.mkdir(parents=True, exist_ok=True)
    time = (np.arange(COUNT) / 30).astype("<f4")
    hips = p["Hips"].astype("<f4")
    np.savez(OUT / (NAME + ".npz"), time=time, hip=hips, **payload(p, m), **curves)
    np.savez(OUT / "world.npz", **p)
    events = dict(
        name=NAME,
        sources=reference,
        knee=[32, 53],
        release=RELEASE,
        land=41,
        sweep=[47, 53],
        authored_rise=[54, 82],
        degrees={},
    )
    for side in h.SIDES:
        events["degrees"][side] = {}
        for k in report[0][side]:
            values = [float(v[side][k]) for v in report]
            events["degrees"][side][k] = [min(values), max(values)]
    (OUT / "events.json").write_text(json.dumps(events, indent=2), encoding="utf8")
    return {NAME: (time, hips, curves)}


if __name__ == "__main__":
    raw, doc, arr = read(SOURCE)
    require(hashlib.sha256(raw).hexdigest() == h.MODEL, "Wrong control")
    solve(doc, arr)
    print((OUT / "events.json").read_text())
