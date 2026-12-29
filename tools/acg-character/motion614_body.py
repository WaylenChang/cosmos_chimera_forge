"""Independent 428 two-hand focus on a staggered stance."""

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
import motion614_prop as prop

OUT = h.BASE / "motion614/body"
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


CLIPS = {
    "ranged_line": (30, 14),
    "ranged_cone": (30, 14),
    "ranged_arc": (34, 18),
    "burst_target": (34, 16),
}
TARGET = {
    "ranged_line": [0, 1.22, 6.4],
    "ranged_cone": [0, 1.22, 4.65],
    "ranged_arc": [0, 1.1, 5.8],
    "burst_target": [0.28, 0.97, 5.9],
}
# Each motion has independent weight transfer, focus travel and recovery.
# Hip xyz, lean, torso turn, gaze, handle centre xyz, shaft cant, pitch and yaw offsets.
# fmt: off
READY=[-.018,.785,-.01,6,-5,1,-.112,1.121,.326,19,0,-12]
TABLE={
'ranged_line':{
 0:READY,
 5:[-.038,.765,-.023,8,-15,-2,-.148,1.144,.307,26,-6,-18],
 9:[-.033,.759,-.007,9,-16,-4,-.147,1.193,.312,19,-4,-10],
 12:[-.014,.763,.016,10,-9,-2,-.100,1.189,.357,13,0,-1],
 14:[.001,.767,.033,11,-5,0,-.073,1.163,.415,16,0,0],
 15:[.004,.764,.03,10,-5,0,-.082,1.187,.39,18,-4,0],
 17:[.004,.762,.026,10,-6,1,-.081,1.158,.387,17,-1,0],
 21:[-.002,.770,.017,8,-8,2,-.103,1.131,.346,19,1,-3],
 29:READY},
'ranged_cone':{
 0:READY,
 5:[-.041,.759,-.019,9,-19,-1,-.159,1.156,.289,28,-5,-17],
 8:[-.044,.741,-.016,11,-23,2,-.166,1.121,.309,33,-8,-22],
 11:[-.023,.738,.008,13,-14,2,-.121,1.099,.345,28,-3,-15],
 14:[.009,.736,.031,14,4,2,-.043,1.104,.415,23,0,0],
 16:[.03,.743,.03,11,17,2,.053,1.154,.388,8,-3,16],
 19:[.032,.746,.022,10,20,1,.067,1.168,.348,3,-4,21],
 23:[.008,.761,.005,8,6,2,-.023,1.118,.351,12,-1,4],
 29:READY},
'ranged_arc':{
 0:READY,
 6:[-.032,.762,-.025,9,-12,1,-.141,1.031,.287,28,-9,-13],
 10:[-.039,.743,-.033,11,-15,2,-.13,1.017,.314,36,-11,-12],
 14:[-.03,.763,-.008,5,-13,-7,-.126,1.161,.321,35,-19,-4],
 18:[-.013,.797,.01,-1,-11,-14,-.121,1.30,.32,32,-26,0],
 19:[-.009,.798,.009,-2,-9,-15,-.116,1.321,.295,31,-30,1],
 21:[-.005,.79,.013,0,-7,-13,-.102,1.282,.321,27,-26,2],
 25:[-.003,.777,.013,5,-5,-6,-.092,1.18,.336,21,-12,0],
 33:READY},
'burst_target':{
 0:READY,
 5:[-.032,.769,-.01,7,-13,-1,-.157,1.155,.272,25,-7,-11],
 10:[-.039,.782,-.02,4,-17,-7,-.153,1.274,.251,15,-13,-7],
 13:[-.025,.791,-.004,4,-11,-5,-.112,1.293,.308,14,-8,-3],
 16:[-.005,.777,.015,8,-6,1,-.086,1.207,.369,14,0,0],
 18:[.004,.75,.035,13,-4,5,-.069,1.099,.403,12,0,0],
 19:[.008,.747,.037,14,-3,6,-.066,1.069,.395,13,2,1],
 22:[.008,.748,.033,13,-3,4,-.071,1.091,.384,15,1,1],
 27:[-.003,.769,.015,9,-5,3,-.092,1.137,.36,18,-1,-5],
 33:READY}}
# fmt: on
def axes(mode, row):
    center = row[6:9]
    rake, pitch, turn = row[9:12]
    D = rot(turn, pitch, rake)
    for _ in range(9):
        delta = np.asarray(TARGET[mode]) - center - D[:, 1] * (prop.FOCUS[1] - 0.17)
        az = np.degrees(np.arctan2(delta[0], delta[2]))
        down = np.degrees(np.arctan2(-delta[1], np.linalg.norm(delta[::2])))
        D = rot(turn + az, pitch + (0 if mode == "ranged_arc" else down), rake)
    return center - 0.17 * D[:, 1], D


def frame(config, mode, row):
    B, p, parent, roll, hands = config
    x, y, z, lean, yaw, head, tx, ty, tz, rake, pole_pitch, turn, al, pl, ar, pr = row
    pitch = lean * 0.5
    origin, standard = axes(mode, row)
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
        ankle = (
            np.array([s * 0.161, hgt, s * (0.088 if mode == "ranged_arc" else -0.071)])
            + rot(s * 22)[:, 2] * advance
        )
        pole = rot(s * 28)[:, 2]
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
        place(ft, rot(s * 22, heel))
        place(toe, D[ft])
        report[side] = {"knee": degrees(pos[up] - knee, ankle - knee)}
    for k, w in [("Spine", 0.4), ("Chest", 0.77), ("UpperChest", 1)]:
        place(
            k, rot(yaw * (0.45 + 0.55 * w), pitch + (lean - pitch) * w, yaw * 0.12 * w)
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
    return pos, q, report, origin, standard


# Independent bind-space elbow and palm controls. The first and third values
# control roll about the staff, the other values guide the left and right elbow planes.
# fmt: off
GUIDE={
'ranged_line':[[-45,1.47,37,1.15],[-52,1.62,38,.98],[-62,1.6,36,1.26],[-61,1.65,32,1.36],[-53,1.63,30,1.38],[-57,1.65,30,1.36],[-57,1.64,30,1.35],[-54,1.55,30,1.29],[-45,1.47,37,1.15]],
'ranged_cone':[[-45,1.47,37,1.15],[-55,1.64,37,1.08],[-55,1.68,37,.89],[-54,1.67,39,1.04],[-57,1.58,39,1.25],[-60,1.54,48,1.36],[-62,1.47,49,1.38],[-52,1.53,42,1.36],[-45,1.47,37,1.15]],
'ranged_arc':[[-45,1.47,37,1.15],[-42,1.27,14,.57],[-42,1.28,8,.53],[-54,1.59,12,.64],[-63,1.70,12,.75],[-66,1.72,14,.71],[-64,1.69,16,.79],[-58,1.62,25,.97],[-45,1.47,37,1.15]],
'burst_target':[[-45,1.47,37,1.15],[-64,1.68,30,1.21],[-71,1.64,31,1.35],[-66,1.62,26,1.42],[-60,1.61,25,1.43],[-54,1.55,31,1.38],[-54,1.54,31,1.38],[-57,1.55,31,1.34],[-57,1.56,34,1.33],[-45,1.47,37,1.15]]}
# fmt: on
def plan(mode, grid):
    rows = TABLE[mode]
    return PchipInterpolator(list(rows), np.c_[list(rows.values()), GUIDE[mode]])(grid)


def solve(doc, arr):
    cfg = calibration(doc, arr)
    OUT.mkdir(exist_ok=True, parents=True)
    result = {}
    events = {}
    for mode, (n, k) in CLIPS.items():
        name = "chr_atk_" + mode
        (seq,) = [s for s in doc["animations"] if s["name"] == name]
        require(
            all(
                np.allclose(arr(c["input"]).ravel(), np.arange(n) / 30)
                for c in seq["samplers"]
            ),
            "Timeline",
        )
        grid = np.arange(4 * (n - 1) + 1) / 4
        pos, q, report, o, m = zip(*(frame(cfg, mode, row) for row in plan(mode, grid)))
        o, m = np.array(o), np.array(m)
        hip = np.array([p["Hips"] for p in pos], dtype="<f4")
        time = (grid / 30).astype("<f4")
        curves = {bone: continuous([v[bone] for v in q]) for bone in q[0]}
        focus = o + m @ prop.FOCUS
        aim = m[:, :, 2]
        target = np.asarray(TARGET[mode])
        i = 4 * k
        delta = target - focus[i]
        t = np.linalg.norm(delta[::2]) / np.linalg.norm(aim[i, ::2])
        speed = 10.0
        if mode == "ranged_arc":
            speed = np.sqrt(4.905 * t * t / (t * aim[i, 1] - delta[1]))
        if mode == "burst_target":
            speed = t * 15
        v = aim[i] * speed
        dt = t / speed
        impact = focus[i] + dt * v
        if mode == "ranged_arc":
            impact[1] -= 4.905 * dt * dt
        error = np.linalg.norm(impact - target)
        require(error < 1e-5, "Target")
        shots = np.stack(
            [
                rot(angle) @ aim[i]
                for angle in ([-18, -9, 0, 9, 18] if mode == "ranged_cone" else [0])
            ]
        )
        channels = dict(
            time=time, hip=hip, origin=o, rotation=m, muzzle=focus, aim=aim, **curves
        )
        aux = dict(
            target=target,
            rays=shots,
            velocity=v,
            flight_time=dt,
            spawn_frame=k,
            hit_frame=18 if mode == "burst_target" else -1,
        )
        for step in (4, 1):
            count = len(grid[::step])
            np.savez(
                OUT / f"{name}_{count}.npz",
                **{key: value[::step] for key, value in channels.items()},
                **aux,
            )
        result[name] = time, hip, curves
        joints = {
            s: {
                field: [
                    float(min(r[s][field] for r in report)),
                    float(max(r[s][field] for r in report)),
                ]
                for field in report[0][s]
            }
            for s in h.SIDES
        }
        event = dict(ev_spawn_fx=k)
        if mode == "burst_target":
            event.update(ev_hit=18)
        events[name] = dict(
            events=event,
            target=target.tolist(),
            muzzle=focus[i].tolist(),
            flight_time=float(dt),
            miss_mm=float(error * 1000),
            joints=joints,
        )
        print(
            name,
            *[np.round(joints[s]["wrist"], 2) for s in h.SIDES],
            *[np.round(joints[s]["twist"], 2) for s in h.SIDES],
            focus[i].round(2),
        )
    (OUT / "events.json").write_text(json.dumps(events, indent=2), encoding="utf8")
    return result


if __name__ == "__main__":
    raw, doc, arr = read(SOURCE)
    require(hashlib.sha256(raw).hexdigest() == h.MODEL, "428 baseline drift")
    solve(doc, arr)
