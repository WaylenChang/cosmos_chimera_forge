"""Original shield and hatchet motions from sparse 514 observations and 428 bind lengths."""

import hashlib
import json
import numpy as np
from scipy.spatial.transform import Rotation as R
from scipy.interpolate import PchipInterpolator
from motion431_legs import profile
from motion433_guard import rot, unit, bend, axis, degrees
from motion465_body import continuous
from motion429_rig import require
from motion540_prop import h, OUT, SRC, spec, read, pose, CENTER
from scipy.spatial.transform import Slerp
from scipy.interpolate import CubicHermiteSpline

THROW = "chr_atk_boomerang_throw"
CATCH = "chr_atk_boomerang_catch"


def evidence():
    data = json.loads((h.BASE / "motion531/landmarks.json").read_bytes())
    require(data["actor_sha256"] == h.MODEL, "Model drift")

    def samples(k, phase):
        (seq,) = [
            r["observations"]
            for r in data["events"][k]
            if r["phase"] == phase and r["grade"] == "B"
        ]
        return {v["frame"]: {u: d["xy"] for u, d in v["points"].items()} for v in seq}

    wind = samples(THROW, "cast")
    arc = samples(THROW, "boss_cast")
    gather = samples(CATCH, "return")
    intercept = samples(CATCH, "boss_return")
    require(
        wind[92]["tool_end"][1] < wind[92]["left_wrist"][1]
        and wind[94]["left_wrist"][1] < wind[92]["left_wrist"][1]
        and wind[97]["left_wrist"][0] > wind[97]["head"][0]
        and arc[62]["left_wrist"][0] > arc[62]["head"][0],
        "Cast order",
    )
    require(
        gather[138]["projectile"][1] > gather[123]["projectile"][1]
        and gather[141]["left_wrist"][0] < gather[138]["left_wrist"][0]
        and intercept[101]["projectile"][0] > intercept[103]["projectile"][0]
        and intercept[107]["tool_end"][1] > intercept[107]["left_wrist"][1],
        "Reacquisition order",
    )
    result = {}
    for k, count, event, frame in [
        (THROW, 24, "ev_release", 10),
        (CATCH, 18, "ev_end_lock", 8),
    ]:
        e = data["catalog"][k]
        c = e["game"]
        require(
            c["hand"] == "right"
            and not c["root_motion"]
            and c["frames"] == count == e["keys"]
            and all(
                [(v["name"], v["frame"]) for v in items] == [(event, frame)]
                for items in e["modes"].values()
            ),
            "Contract drift",
        )
        result[k] = c
    return result


def plan(clip, t):
    # Root, trunk, left and right humerus angles, forearm angles, axial roll,
    # wrist pitch and yaw. Last scalar opens the right hand about the handle.
    hold = [
        0,
        0.825,
        0,
        -9,
        -18,
        5,
        -1,
        68,
        -64,
        0,
        -21,
        14,
        -5,
        5,
        -72,
        -62,
        -18,
        -14,
        35,
        3,
        -10,
        0,
    ]
    wait = [
        0.016,
        0.809,
        0.012,
        4,
        7,
        7,
        2,
        96,
        -55,
        38,
        -29,
        17,
        -2,
        -3,
        -46,
        -50,
        -7,
        -5,
        23,
        2,
        3,
        0.81,
    ]
    if clip == THROW:
        keys = {
            0: hold,
            3: [
                -0.011,
                0.807,
                -0.011,
                -16,
                -30,
                5,
                -3,
                48,
                -54,
                -10,
                -9,
                14,
                -5,
                6,
                -91,
                -43,
                -45,
                10,
                38,
                3,
                -8,
                0,
            ],
            6: [
                -0.035,
                0.787,
                -0.029,
                -24,
                -50,
                3,
                -7,
                21,
                -33,
                -27,
                6,
                4,
                -3,
                8,
                -114,
                -20,
                -89,
                39,
                29,
                0,
                -4,
                0,
            ],
            7: [
                -0.032,
                0.787,
                -0.021,
                -18,
                -44,
                4,
                -7,
                28,
                -38,
                -22,
                3,
                4,
                -4,
                7,
                -112,
                -17,
                -74,
                40,
                28,
                0,
                -7,
                0,
            ],
            8: [
                -0.021,
                0.788,
                -0.012,
                -12,
                -34,
                6,
                -5,
                56,
                -42,
                -8,
                -5,
                7,
                -3,
                3,
                -105,
                -19,
                -64,
                31,
                21,
                1,
                -11,
                0.09,
            ],
            9: [
                -0.003,
                0.792,
                0.003,
                -5,
                -20,
                8,
                -2,
                82,
                -45,
                12,
                -8,
                9,
                -3,
                -1,
                -94,
                -17,
                -48,
                22,
                14,
                2,
                -13,
                0.33,
            ],
            10: [
                0.013,
                0.795,
                0.025,
                4,
                -1,
                11,
                0,
                103,
                -43,
                32,
                -12,
                11,
                -3,
                -4,
                -74,
                -11,
                -25,
                18,
                10,
                3,
                -16,
                0.70,
            ],
            11: [
                0.024,
                0.799,
                0.037,
                12,
                19,
                13,
                3,
                124,
                -44,
                56,
                -16,
                16,
                -3,
                -4,
                -45,
                -9,
                -1,
                12,
                9,
                3,
                -9,
                0.95,
            ],
            12: [
                0.03,
                0.796,
                0.042,
                17,
                30,
                14,
                5,
                139,
                -43,
                67,
                -17,
                19,
                -3,
                -4,
                -17,
                -11,
                19,
                6,
                7,
                1,
                -3,
                1,
            ],
            14: [
                0.035,
                0.786,
                0.045,
                21,
                42,
                15,
                6,
                151,
                -43,
                88,
                -18,
                22,
                -4,
                -3,
                16,
                -20,
                50,
                -4,
                17,
                3,
                7,
                1,
            ],
            16: [
                0.036,
                0.780,
                0.042,
                20,
                40,
                14,
                5,
                143,
                -48,
                84,
                -21,
                21,
                -2,
                -3,
                16,
                -31,
                57,
                -9,
                28,
                5,
                9,
                0.97,
            ],
            19: [
                0.026,
                0.798,
                0.023,
                12,
                22,
                10,
                3,
                122,
                -55,
                61,
                -33,
                18,
                -2,
                -4,
                -18,
                -54,
                24,
                -11,
                30,
                4,
                8,
                0.78,
            ],
            23: wait,
        }
    else:
        keys = {
            0: wait,
            3: [
                0.008,
                0.810,
                0.015,
                2,
                4,
                7,
                1,
                101,
                -53,
                44,
                -28,
                17,
                -3,
                -4,
                -47,
                -36,
                -8,
                8,
                17,
                0,
                -6,
                0.98,
            ],
            5: [
                -0.004,
                0.806,
                0.023,
                -3,
                -3,
                9,
                -1,
                83,
                -52,
                26,
                -21,
                14,
                -3,
                -4,
                -43,
                -21,
                -6,
                16,
                12,
                0,
                -12,
                1,
            ],
            6: [
                -0.011,
                0.801,
                0.025,
                -6,
                -8,
                10,
                -2,
                74,
                -50,
                19,
                -19,
                13,
                -2,
                -2,
                -47,
                -19,
                -6,
                17,
                12,
                0,
                -13,
                0.83,
            ],
            7: [
                -0.019,
                0.791,
                0.010,
                -9,
                -14,
                9,
                -3,
                59,
                -46,
                5,
                -13,
                11,
                -4,
                0,
                -57,
                -22,
                -9,
                15,
                15,
                1,
                -10,
                0.4,
            ],
            8: [
                -0.025,
                0.784,
                -0.003,
                -14,
                -21,
                8,
                -4,
                45,
                -47,
                -8,
                -11,
                12,
                -5,
                5,
                -68,
                -30,
                -16,
                9,
                18,
                3,
                -9,
                0.08,
            ],
            9: [
                -0.029,
                0.780,
                -0.013,
                -17,
                -28,
                8,
                -5,
                42,
                -48,
                -11,
                -12,
                11,
                -5,
                6,
                -76,
                -41,
                -23,
                2,
                23,
                3,
                -9,
                0,
            ],
            12: [
                -0.018,
                0.796,
                -0.012,
                -16,
                -29,
                7,
                -3,
                48,
                -55,
                -4,
                -18,
                14,
                -5,
                7,
                -82,
                -60,
                -28,
                -21,
                34,
                5,
                -11,
                0,
            ],
            17: hold,
        }
    return PchipInterpolator(list(keys), list(keys.values()))(t)


def flight(streams):
    # Actor-coordinate orbit. Start and end of detached path coincide with
    # the actual moving palm mounts. Spin is decoupled from plane alignment.
    cast = streams[THROW]
    catch = streams[CATCH]
    start = 40
    end = 24
    n = len(cast["time"]) - 1 - start
    m = n + end
    u = np.arange(m + 1) / 120
    palm0 = cast["rotation"][start]
    palm1 = catch["rotation"][end]
    p0 = cast["origin"][start] + palm0 @ CENTER
    p1 = catch["origin"][end] + palm1 @ CENTER
    velocity0 = np.array([5.4, -0.65, 8.72])
    velocity1 = np.array([-0.65, -0.32, -4.8])
    target = np.array([0.118, 1.282, 2.098])
    center = CubicHermiteSpline(
        [0, 0.205, 0.325, 0.485, u[-1]],
        [p0, target, [0.51, 1.37, 2.39], [0.289, 1.387, 1.667], p1],
        [velocity0, [2.8, 0.29, 5.3], [2.0, 0.30, 0], [-3.4, -0.46, -7.5], velocity1],
    )(u)
    base = Slerp(
        [0, 0.17, 0.40, u[-1]],
        R.from_matrix([palm0, rot(8, 1, 18), rot(0, -4, 36), palm1]),
    )(u).as_matrix()
    spin = CubicHermiteSpline(
        [0, 0.15, 0.50, u[-1]], [0, 225, 917, 1080], [0, 1880, 1780, 0]
    )(u)
    orient = base @ R.from_euler("x", spin[:, None], degrees=True).as_matrix()
    origin = center - orient @ CENTER
    for q, a, b in [
        (cast, slice(start, None), slice(0, n + 1)),
        (catch, slice(None, end + 1), slice(n, None)),
    ]:
        q["rotation"][a] = orient[b]
        q["origin"][a] = origin[b]
        q["held"][a] = False
    cast["held"][start] = True
    catch["held"][end] = True
    return dict(
        aim_m=target.tolist(),
        spin_deg=float(spin[-1]),
        release_key=10,
        recapture_key=6,
        end_lock=8,
        target_after_release_s=0.205,
        center_release_m=p0.tolist(),
        center_catch_m=p1.tolist(),
        projected_start_velocity_m_s=velocity0.tolist(),
        projected_arrival_velocity_m_s=velocity1.tolist(),
    )


def solve(doc, arr):
    bind = profile(doc, arr)
    p = {k: v[:3, 3] for k, v in bind.items()}
    rig = json.loads((h.BASE / "motion429/rig.json").read_bytes())
    parents = {k: v["parent"] for k, v in rig["bones"].items()}
    for key in rig["core"]:
        require(
            np.linalg.norm(p[key] - rig["bones"][key]["origin_m"]) < 1e-6,
            "Bind changed",
        )
    inv = {k: np.linalg.inv(v) for k, v in bind.items()}
    hands = {k: spec(k, inv) for k in h.SIDES}

    def frame(row):
        x, y, z, yaw, turn, pitch, tilt = row[:7]
        pos = {"Root": np.zeros(3), "Hips": np.array([x, y, z])}
        D = {"Root": np.eye(3), "Hips": rot(yaw, pitch * 0.52, tilt * 0.28)}
        report = {}

        def place(k, r):
            par = parents[k]
            pos[k] = pos[par] + D[par] @ (p[k] - p[par])
            D[k] = r

        for side, s in [("Left", 1), ("Right", -1)]:
            a, b, ft, toe = [side + k for k in ("UpperLeg", "LowerLeg", "Foot", "Toes")]
            place(a, np.eye(3))
            ankle = np.array([s * 0.155, 0.1448, 0.098 * s])
            shoe = rot(8 if s == 1 else -27)
            pole = rot((14 if s == 1 else -23) + 0.33 * yaw)[:, 2]
            knee, n = bend(
                pos[a],
                ankle,
                np.linalg.norm(p[b] - p[a]),
                np.linalg.norm(p[ft] - p[b]),
                pole,
            )
            ray = unit(p[ft] - p[a])
            v = p[b] - p[a]
            v -= ray * (v @ ray)
            D[a] = axis(knee - pos[a], n) @ axis(p[b] - p[a], v).T
            place(b, axis(ankle - knee, n) @ axis(p[ft] - p[b], v).T)
            place(ft, shoe)
            place(toe, shoe)
            require(np.linalg.norm(pos[ft] - ankle) < 1e-6, "Foot drift")
            report[side + "_knee"] = degrees(pos[a] - knee, ankle - knee)
        for k, t in [("Spine", 0.30), ("Chest", 0.70), ("UpperChest", 1)]:
            place(
                k,
                rot(
                    yaw + (turn - yaw) * t,
                    pitch * (0.52 + 0.48 * t),
                    tilt * (0.28 + 0.72 * t),
                ),
            )
        place("Neck", rot(turn * 0.51, pitch * 0.68, tilt * 0.48))
        place("Head", rot(turn * 0.08, 3 + pitch * 0.15, tilt * 0.21))
        props = {}
        for side, s, prefix, config in [
            ("Left", 1, "left_", row[7:14]),
            ("Right", -1, "", row[14:21]),
        ]:
            sh, up, lo, hand = [
                side + k for k in ("Shoulder", "UpperArm", "LowerArm", "Hand")
            ]
            bearing, el, az, alt, roll, push, yaw = config
            lift = np.clip((el + 64) * 0.20, 0, 8)
            lead = np.clip(9 + (turn - bearing) * s * 0.08, 1, 15)
            place(sh, D["UpperChest"] @ rot(-s * lead, 0, s * (lift - 3)))
            f = rot(az, -alt)[:, 2]
            u = rot(bearing, -el)[:, 2]
            X = u * s
            Y = unit(np.cross(f, X))
            place(up, np.column_stack([X, Y, np.cross(X, Y)]))
            palm, center, _ = hands[side]
            neutral = rot(az, -alt, roll)
            tool = neutral @ rot(0, push) @ rot(yaw)
            palm = tool @ palm
            v = palm @ unit(p[hand] - p[lo])
            bent = R.from_quat(np.r_[np.cross(v, f), 1 + v @ f])
            place(lo, bent.as_matrix() @ palm)
            place(hand, palm)
            if s == -1:
                props["rotation"] = tool
                props["origin"] = pos[hand] - tool @ center
            report[side + "_elbow"] = degrees(-u, f)
            report[side + "_wrist"] = np.degrees(bent.magnitude())
            report[side + "_twist"] = np.degrees(
                np.arctan2(D[lo][:, 2] @ Y, D[lo][:, 2] @ np.cross(f, Y) * s)
            )
        q = {}
        for k, d in D.items():
            par = parents[k]
            r = D[par] @ bind[par][:3, :3] if par else np.eye(3)
            q[k] = R.from_matrix(r.T @ d @ bind[k][:3, :3]).as_quat()
        for side in h.SIDES:
            q.update(pose(side, inv, row[-1] if side == "Right" else 0.98))
        require(set(q) == set(rig["core"]), "Incomplete rig")
        return pos["Hips"], q, report, props

    out = OUT / "body"
    out.mkdir(parents=True, exist_ok=True)
    result = {}
    details = {}
    streams = {}
    for clip, contract in evidence().items():
        count = contract["frames"]
        grid = np.arange((count - 1) * 4 + 1) / 4
        hip, q, report, props = zip(*(frame(row) for row in plan(clip, grid)))
        curves = {k: continuous([a[k] for a in q]) for k in q[0]}
        times = (grid / 30).astype("<f4")
        hip = np.array(hip, dtype="<f4")
        result[clip] = (times, hip, curves)
        channels = dict(
            time=times,
            hip=hip,
            **curves,
            **{k: np.array([a[k] for a in props]) for k in props[0]},
        )
        channels["visible"] = np.ones(len(grid), dtype=bool)
        channels["held"] = np.ones(len(grid), dtype=bool)
        streams[clip] = channels
        details[clip] = {
            k: [
                round(min(a[k] for a in report), 2),
                round(max(a[k] for a in report), 2),
            ]
            for k in report[0]
        }
        print(clip, details[clip], flush=True)
    details["flight"] = flight(streams)
    print(details["flight"])
    for clip, channels in streams.items():
        count = len(channels["time"])
        for n, step in [(count, 1), ((count - 1) // 4 + 1, 4)]:
            np.savez(
                out / (clip + f"_{n}.npz"),
                **{k: v[::step] for k, v in channels.items()},
                mount=hands["Right"][-1],
            )
    (out / "events.json").write_text(json.dumps(details, indent=2), encoding="utf8")
    return result


if __name__ == "__main__":
    raw, doc, arr = read(SRC)
    require(hashlib.sha256(raw).hexdigest() == h.MODEL, "Model")
    solve(doc, arr)
