"""Independent 428 paired ranged casts on a staggered stance."""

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
import motion608_prop as prop

OUT = h.BASE / "motion608/body"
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


# Times are 30 Hz key numbers. Arm channels below specify muzzle yaw, elevation,
# cant, elbow opening deficit, elbow plane, inertial wrist support and thumb bias.
TYPES = {"line": (24, 11, 18), "cone": (26, 12, 20), "arc": (28, 14, 22)}
TARGET = {"line": [0, 1.28, 6.5], "cone": [0, 1.16, 4.1], "arc": [0, 1.04, 5.6]}
READY = [
    0.0,
    0.793,
    -0.009,
    6,
    2,
    3,
    6,
    -18,
    6,
    64,
    20,
    -3,
    2,
    12,
    -23,
    9,
    72,
    30,
    -4,
    1,
]
# fmt: off
TABLE={
 'line':{
 0:READY,
 4:[-.012,.779,-.024,7,12,2, 13,-8,5,77,32,-4,1, 13,-9,11,64,30,-4,2],
 7:[-.006,.774,-.01,8,2,1, 6,5,6,54,28,-3,0, 19,-6,11,69,34,-6,1],
 9:[.01,.780,.008,9,-11,0, 0,1,4,34,21,-1,1, 21,-11,15,76,38,-4,3],
 11:[.025,.779,.026,10,-18,0, 0,0,3,20,17,-1,0, 23,-14,17,84,44,-3,4],
 12:[.024,.778,.019,9,-15,-1, 1,6,6,29,22,2,1, 24,-15,16,82,43,-4,3],
 14:[.019,.778,.014,9,-13,1, 0,2,4,28,21,0,1, 20,-13,14,79,40,-4,2],
 18:[.013,.785,.005,7,-6,2, 3,-5,5,47,24,-2,2, 15,-12,11,71,36,-4,2],
 23:READY},
 'cone':{
 0:READY,
 4:[-.018,.772,-.02,10,13,4, 17,2,12,76,39,-4,4, 9,-12,11,68,29,-3,2],
 7:[-.031,.75,-.026,11,18,3, 28,10,22,74,52,-6,2, 5,-4,9,54,27,-3,3],
 10:[-.011,.737,-.004,13,1,1, 11,1,17,46,43,-2,4, 16,-9,11,73,35,-3,2],
 12:[.014,.733,.019,14,-17,0, 0,0,11,32,38,-2,1, 26,-16,20,84,46,-4,2],
 13:[.024,.732,.016,13,-22,1, -5,10,14,45,42,3,2, 28,-18,23,86,48,-5,3],
 15:[.029,.741,.015,12,-24,2, -8,5,17,43,45,0,3, 29,-19,21,85,45,-5,3],
 18:[.017,.754,.008,10,-15,2, -2,-2,11,46,36,-2,2, 23,-14,15,79,39,-4,3],
 20:[.009,.771,.001,9,-7,3, 3,-7,7,52,26,-3,2, 17,-13,13,74,34,-4,2],
 25:READY},
 'arc':{
 0:READY,
 5:[-.02,.769,-.024,8,13,1, 14,-6,11,72,33,-5,1, 9,-9,10,66,31,-4,1],
 8:[-.032,.749,-.03,6,18,-7, 20,16,12,77,43,-7,0, 8,-5,12,63,34,-3,2],
 11:[-.014,.758,-.014,1,7,-12, 10,29,8,59,34,-4,2, 16,-11,11,71,37,-3,3],
 14:[.013,.786,.012,-2,-14,-15, 0,32,4,32,22,-1,1, 23,-19,14,83,45,-5,2],
 15:[.018,.79,.008,-3,-14,-16, 1,40,8,40,27,2,3, 25,-20,16,86,47,-6,2],
 17:[.021,.785,.017,0,-15,-14, 1,32,7,36,26,0,2, 23,-19,16,84,44,-4,3],
 20:[.018,.773,.015,5,-12,-5, 4,13,9,44,30,-2,1, 21,-15,14,77,40,-3,3],
 22:[.013,.776,.008,7,-7,1, 6,0,9,52,27,-3,2, 18,-13,14,72,36,-4,1],
 27:READY}}
# fmt: on


def plan(mode, side, grid):
    rows = TABLE[mode]
    _, fire, lock = TYPES[mode]
    result = PchipInterpolator(list(rows), list(rows.values()))(grid)
    if side == "Left":
        # The supporting right hand stays lower through the left-hand casts.
        k = (
            np.ones_like(grid)
            if len(grid) == 1
            else np.sin(np.pi * grid / (TYPES[mode][0] - 1)) ** 2
        )
        result[:, 14] -= k * 4
        result[:, 16] += k * 3
        result[:, 10] += k * 4
        result[:, 1] -= 0.006 * k
    return result


def frame(config, row, mode, fire_side, key):
    B, p, parent, roll, hands = config
    x, y, z, lean, yaw, head = row[:6]
    stance = 1 if fire_side == "Right" else -1
    x *= stance
    yaw *= stance
    transforms = {}
    pitch = lean * 0.5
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
            np.array([s * 0.155, hgt, s * 0.103 * stance]) + rot(s * 21)[:, 2] * advance
        )
        pole = rot(s * 26)[:, 2]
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
        place(ft, rot(s * 21, heel))
        place(toe, D[ft])
        report[side] = {"knee": degrees(pos[up] - knee, ankle - knee)}
    for k, w in [("Spine", 0.4), ("Chest", 0.77), ("UpperChest", 1)]:
        place(
            k, rot(yaw * (0.45 + 0.55 * w), pitch + (lean - pitch) * w, yaw * 0.11 * w)
        )
    place("Neck", rot(yaw * 0.75, (head + lean) * 0.5))
    place("Head", rot(yaw * 0.45, head))
    q = {}
    for side, s in [("Left", 1), ("Right", -1)]:
        shoulder, up, lo, hand = [
            side + n for n in ["Shoulder", "UpperArm", "LowerArm", "Hand"]
        ]
        active = side == fire_side
        yaw0, elev, cant, elbow, wing, wrist_yaw, wrist_pitch = (
            row[6:13] if active else row[13:20]
        )
        place(
            shoulder,
            D["UpperChest"]
            @ rot(-s * (10 if active else 3), 0, s * np.clip(5 + 0.24 * elev, 2, 15)),
        )
        place(up, np.eye(3))

        r, offset, hold = hands[side]
        y_axis = np.radians(wing)
        guide = np.array([s * np.sin(y_axis), -np.cos(y_axis), -0.22])
        az = s * yaw0
        alt = elev
        for _ in range(6 if active else 1):
            tool = rot(az, -alt, -s * cant)
            fore = tool @ rot(s * wrist_yaw, -wrist_pitch) @ r
            f = fore @ unit(p[hand] - p[lo])
            tangent = unit(guide - f * (f @ guide))
            u = np.cos(np.radians(elbow)) * f + np.sin(np.radians(elbow)) * tangent
            X = u * s
            Y = unit(np.cross(f, X))
            D[up] = np.column_stack([X, Y, np.cross(X, Y)])
            place(lo, fore)
            place(hand, tool @ r)
            origin = pos[hand] - tool @ offset
            muzzle = origin + tool @ prop.MUZZLE
            if active:
                delta = np.asarray(TARGET[mode]) - muzzle
                az = s * yaw0 + np.degrees(np.arctan2(delta[0], delta[2]))
                if mode != "arc":
                    alt = elev + np.degrees(
                        np.arctan2(delta[1], np.linalg.norm(delta[::2]))
                    )
        world = np.eye(4)
        world[:3, :3] = tool
        world[:3, 3] = origin
        transforms[side] = world
        q.update(hold)
        if active:
            # Grip sensor under the index. Retain palm, thumb and power curl.
            height = np.clip(abs(key - TYPES[mode][1]) / 3, 0, 1)
            shape = {
                d: ([34.4 if s > 0 else 34.1, 51, 47.5] if d == "Index" else [0, 0, 0])
                for d in h.DIGITS[1:]
            }
            shape["Index"] = np.array(shape["Index"]) - np.array([3.1, 4.0, 2.5]) * (
                height**2 * (3 - 2 * height)
            )
            pinch = hand_pose(
                side, {k: np.linalg.inv(v) for k, v in B.items()}, shape, THUMB
            )
            q.update({k: v for k, v in pinch.items() if k.startswith(side + "Index")})
        twist = np.degrees(
            np.arctan2(D[lo][:, 2] @ Y, D[lo][:, 2] @ np.cross(f, Y) * s)
        )
        report[side].update(
            wrist=degrees(f, D[hand] @ unit(p[hand] - p[lo])),
            elbow=degrees(-u, f),
            twist=twist,
        )
    for k, d in D.items():
        par = parent[k]
        r = D[par] @ B[par][:3, :3] if par else np.eye(3)
        q[k] = R.from_matrix(r.T @ d @ B[k][:3, :3]).as_quat()
    return pos, q, report, transforms


def build(mode, side, cfg):
    n, shot, lock = TYPES[mode]
    grid = np.arange(4 * (n - 1) + 1) / 4
    frames = [
        frame(cfg, row, mode, side, k) for k, row in zip(grid, plan(mode, side, grid))
    ]
    pos, q, report, tf = zip(*frames)
    ab = {s: np.array([t[s] for t in tf]) for s in h.SIDES}
    hip = np.array([p["Hips"] for p in pos], dtype="<f4")
    time = (grid / 30).astype("<f4")
    curves = {k: continuous([v[k] for v in q]) for k in q[0]}
    data = dict(time=time, hip=hip, **curves)
    aux = {}
    B, p, parent, roll, hands = cfg
    for hand, prefix in [("Right", ""), ("Left", "left_")]:
        world = ab[hand]
        data[prefix + "origin"] = world[:, :3, 3]
        data[prefix + "rotation"] = world[:, :3, :3]
        r, offset, _ = hands[hand]
        local = np.eye(4)
        local[:3, :3] = r @ B[hand + "Hand"][:3, :3]
        local[:3, 3] = offset
        aux[prefix + "mount"] = np.linalg.inv(local)
    data["aim"] = ab[side][:, :3, 2]
    data["muzzle"] = ab[side][:, :3, 3] + ab[side][:, :3, :3] @ prop.MUZZLE
    emit = shot * 4
    source = data["muzzle"][emit]
    aim = data["aim"][emit]
    target = np.array(TARGET[mode])
    horizontal = np.linalg.norm((target - source)[::2])
    horiz = np.linalg.norm(aim[::2])
    if mode == "arc":
        speed = np.sqrt(
            4.905
            * (horizontal / horiz) ** 2
            / (horizontal / horiz * aim[1] - (target - source)[1])
        )
    else:
        speed = 10.0
    velocity = aim * speed
    dt = horizontal / (speed * horiz)
    final = source + velocity * dt
    if mode == "arc":
        final[1] -= 4.905 * dt**2
    error = float(np.linalg.norm(final - target))
    require(error < 0.0001, f"Miss {error}")
    rays = np.stack(
        [rot(angle) @ aim for angle in ([-16, -8, 0, 8, 16] if mode == "cone" else [0])]
    )
    aux.update(
        target=target,
        velocity=velocity,
        rays=rays,
        spawn_frame=shot,
        end_lock=lock,
        flight_time=dt,
    )
    ranges = {
        s: {
            k: [
                float(min(r[s][k] for r in report)),
                float(max(r[s][k] for r in report)),
            ]
            for k in report[0][s]
        }
        for s in h.SIDES
    }
    return (
        data,
        aux,
        curves,
        dict(
            side=side,
            ev_spawn_fx=shot,
            ev_end_lock=lock,
            joints=ranges,
            target_error_mm=1000 * error,
            muzzle=source.tolist(),
            velocity=velocity.tolist(),
        ),
    )


def solve(doc, arr):
    cfg = calibration(doc, arr)
    OUT.mkdir(parents=True, exist_ok=True)
    results = {}
    events = {}
    for mode, (n, shot, lock) in TYPES.items():
        for side in ("Right", "Left"):
            name = "chr_atk_ranged_" + mode + "_" + side[0].lower()
            (seq,) = [a for a in doc["animations"] if a["name"] == name]
            require(
                all(
                    np.allclose(arr(s["input"]).ravel(), np.arange(n) / 30)
                    for s in seq["samplers"]
                ),
                "Timing",
            )
            data, aux, curves, stats = build(mode, side, cfg)
            for step in (1, 4):
                count = len(data["time"][::step])
                np.savez(
                    OUT / f"{name}_{count}.npz",
                    **{k: v[::step] for k, v in data.items()},
                    **aux,
                )
            results[name] = data["time"], data["hip"], curves
            events[name] = stats
            print(
                name,
                np.round(stats["joints"][side]["twist"], 1),
                np.round(stats["joints"][side]["elbow"], 1),
            )
    (OUT / "events.json").write_text(json.dumps(events, indent=2), encoding="utf8")
    return results


if __name__ == "__main__":
    raw, doc, arr = read(SOURCE)
    require(hashlib.sha256(raw).hexdigest() == h.MODEL, "Control")
    solve(doc, arr)
