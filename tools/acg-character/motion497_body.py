"""Original smithing strike and fixed tong support in normalized 428 space."""

import csv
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
from motion497_prop import STRIKE, RIM, BED, FORWARD, TONGS

YAW = {"Left": -87.0, "Right": 20.0}


OUT = h.BASE / "motion497/body"
NAME = "chr_craft_forge"
COUNT = 48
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
    hands["Left"][2].update(
        hand_pose(
            "Left",
            inv,
            {
                "Index": (33.8, 51, 47.5),
                "Middle": (38.3, 54, 50),
                "Ring": (29.35, 51, 47),
                "Little": (19, 51, 46),
            },
            THUMB,
        )
    )
    hands["Right"][2].update(
        hand_pose(
            "Right",
            inv,
            {
                "Index": (30.95, 51, 47.5),
                "Middle": (34.2, 54, 50),
                "Ring": (31.1, 51, 47),
                "Little": (23.7, 51, 46),
            },
            THUMB,
        )
    )
    return B, p, {k: v["parent"] for k, v in rig["bones"].items()}, hands


CENTER = {
    "Left": np.array([0.0384, 0.131, -0.06605]),
    "Right": np.array([-0.0394, -0.105, -0.0664]),
}


def plan():
    # Vertical pulse, trunk and hammer center and angle. F18 has +Z down and +Y forward.
    # fmt: off
    start=[.800,.016,9,20,-5, -.083,1.019,.305,0,77,0]
    knots={
        0:start,4:[.799,.016,9,21,-5, -.084,1.008,.306,0,81,0],
        7:[.802,.015,8,20,-6, -.100,1.069,.321,-2,60,2],
        10:[.807,.013,8,18,-8, -.131,1.184,.367,-3,17,3],
        13:[.810,.011,7,17,-10, -.158,1.293,.355,-4,-23,5],
        14:[.810,.011,7,17,-10, -.157,1.290,.356,-4,-20,5],
        16:[.800,.016,9,21,-5, -.113,1.143,.381,-2,24,2],
        17:[.795,.020,10,23,-3, -.084,1.029,.36,0,59,0],
        18:[.791,.022,11,24,-2,*STRIKE,0,90,0],
        19:[.792,.022,11,24,-2, -.069,.976,.322,0,84,0],
        21:[.795,.02,10,23,-3, -.075,1.036,.326,0,66,0],
        27:[.796,.017,10,22,-5, -.078,1.017,.321,0,78,0],
        33:[.799,.015,9,20,-5, -.085,1.008,.306,0,82,0],
        40:[.802,.015,8,19,-5, -.092,1.031,.313,0,74,0],
        47:start}
    for key,val in knots.items():
        if key not in [18,47]:
            val[5]-=.055
    pole=PchipInterpolator([0,4,7,10,13,15,16,17,18,19,21,27,40,47],[0,1,4,7,13,10,5,2,8,6,3,1,1,0])(np.arange(COUNT))
    # fmt: on
    return np.column_stack(
        [PchipInterpolator(list(knots), list(knots.values()))(np.arange(COUNT)), pole]
    )


def frame(config, row):
    B, p, parent, hands = config
    y, z, pitch, lean, yaw, *handle = row[:-1]

    lean += 8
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
        ankle = np.array([s * 0.179, 0.14315, s * 0.084 - 0.035])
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
        place(k, rot(yaw * (0.45 + 0.55 * w), pitch + (lean - pitch) * w, -6 * w))
    place("Neck", rot(yaw * 0.56, lean * 0.7 + 9))
    place("Head", rot(yaw * 0.25, lean * 0.4 + 17))
    mounts = {}
    for side, s in [("Left", 1), ("Right", -1)]:
        shoulder, up, lo, hand = [
            side + n for n in ["Shoulder", "UpperArm", "LowerArm", "Hand"]
        ]
        place(shoulder, D["UpperChest"] @ rot(-s * 9, 0, s * (-3 if s == 1 else 3)))
        place(up, np.eye(3))
        origin, tool = (
            (TONGS, FORWARD) if s == 1 else (np.array(handle[:3]), rot(*handle[3:]))
        )
        yaw = YAW[side]
        frame, center, fingers, mount = hands[side]
        basis = rot(yaw)
        A = pos[up]
        W = origin + tool @ basis @ CENTER[side]
        pole = np.array([s * 0.95, -0.55, -0.18])
        phi = np.radians(34.5 if s == 1 else row[-1])
        pole = R.from_rotvec(unit(W - A) * phi).apply(pole)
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
        adjust[:3, 3] = basis @ (CENTER[side] - center)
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
    data = json.loads((h.BASE / "motion487/observations.json").read_bytes())
    (shot,) = [r for r in data if r["id"] == NAME]
    pts = {row[0]: dict(zip(shot["keys"].split()[2:], row[2:])) for row in shot["rows"]}
    require(
        pts[4093]["hammer"][1] < pts[4096]["hammer"][1] < pts[4098]["hammer"][1],
        "Working face",
    )
    require(
        pts[4093]["fist"][0] < pts[4093]["glow"][0]
        and abs(pts[4098]["glow"][1] - pts[4098]["hammer"][1]) < 15,
        "Strike",
    )
    require(
        max(abs(pts[k]["support_elbow"][0] - 175) for k in pts) < 5, "Support stability"
    )
    with (h.BASE / "motion429/all-actions.csv").open(encoding="utf-8-sig") as f:
        (row,) = [r for r in csv.DictReader(f) if r["clip"] == NAME]
    require(
        any(
            "ev_hit" in v and "ev_spawn_fx" in v and '"frame": 18' in v
            for v in row.values()
        ),
        "Timing drift",
    )
    return shot["url"]


def solve(doc, arr):
    config = calibration(doc, arr)
    url = evidence()
    grid = np.arange(4 * (COUNT - 1) + 1) / 4
    rows = PchipInterpolator(np.arange(COUNT), plan())(grid)
    pos, q, reports, mounts = zip(*(frame(config, row) for row in rows))
    curves = {k: continuous([v[k] for v in q]) for k in q[0]}
    points = {k: np.array([p[k] for p in pos]) for k in pos[0]}
    time = (grid / 30).astype("<f4")
    hip = points["Hips"].astype("<f4")
    origin = rows[:, 5:8]
    rotation = R.from_euler("YXZ", rows[:, 8:11], degrees=True).as_matrix()
    OUT.mkdir(parents=True, exist_ok=True)
    channels = dict(
        time=time,
        hip=hip,
        origin=origin,
        rotation=rotation,
        left_origin=np.broadcast_to(TONGS, (len(grid), 3)),
        left_rotation=np.broadcast_to(FORWARD, (len(grid), 3, 3)),
        **curves,
    )
    static = dict(
        mount=mounts[0]["Right"],
        left_mount=mounts[0]["Left"],
        anvil_origin=BED,
        stock_origin=BED,
        impact=RIM,
    )
    for n, step in [(48, 4), (189, 1)]:
        np.savez(
            OUT / (NAME + f"_{n}.npz"),
            **{k: v[::step] for k, v in channels.items()},
            **static,
        )
    np.savez(OUT / "world.npz", **points)
    events = dict(
        name=NAME,
        url=url,
        source_window=[4087, 4101],
        dense_key=72,
        impact=RIM.tolist(),
        event={"ev_hit": 18, "ev_spawn_fx": 18},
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
