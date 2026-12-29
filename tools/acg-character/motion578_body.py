"""Fresh 428 guard solves with separate polearm and active shield contracts."""

from hashlib import sha256
import json
import numpy as np
from scipy.spatial.transform import Rotation as R
from scipy.interpolate import PchipInterpolator
from motion431_legs import profile
from motion433_guard import rot, unit, bend, axis, degrees
from motion429_rig import require
from motion543_prop import h, SRC, read
from motion578_study import P, S, OUT
from motion578_prop import shaft_frame, pole, spec
from motion570_body import continuous


def evidence():
    a = json.loads((OUT / "landmarks.json").read_bytes())
    require(a["actor_sha256"] == h.MODEL, "Body")
    r = [
        {p["frame"]: p["points"] for p in v["observations"]}
        for k in (P, S)
        for v in a["events"][k]
    ]
    require(
        r[0][28631]["near_wrist"][1] < r[0][28612]["near_wrist"][1]
        and r[1][28844]["point"][0] < r[1][28844]["butt"][0]
        and r[1][28844]["point"][1] > r[1][28844]["butt"][1],
        "Horizontal brace at shoulder",
    )
    require(
        r[2][12186]["shield_center"][1] < r[2][12186]["waist"][1]
        and r[3][12192]["blade_end"][0] < r[3][12192]["head"][0]
        and r[3][12195]["blade_end"][0] > r[3][12195]["head"][0],
        "Guard slash",
    )
    return a["catalog"]


def support(clip, t, s):
    return (
        np.array(
            [
                s * (0.168 if clip == P else 0.164),
                0.14315,
                s * (0.116 if clip == P else 0.096) - 0.012,
            ]
        ),
        rot(13 if s > 0 else -24),
        True,
    )


def plan(clip, t):
    # Pelvis XYZ / pelvic turn / chest turn, pitch and roll. Spear adds center,
    # horizontal aim, incline and elbow directions. Sword has two pairs of arm
    # bearings and elevations, pronation and two wrist deviations per side.
    if clip == P:
        ready = [
            -0.014,
            0.805,
            -0.009,
            -8,
            -12,
            6,
            -1,
            -0.028,
            1.12,
            0.385,
            -5,
            10,
            0.45,
            0.81,
        ]
        keys = {
            0: ready,
            3: [
                -0.016,
                0.792,
                -0.019,
                -8,
                -12,
                8,
                -1,
                -0.027,
                1.115,
                0.383,
                -5,
                9,
                0.46,
                0.81,
            ],
            6: [
                -0.006,
                0.775,
                -0.005,
                -8,
                -11,
                10,
                -2,
                -0.016,
                1.225,
                0.436,
                -5,
                2,
                0.53,
                0.78,
            ],
            9: [
                0.013,
                0.759,
                0.031,
                -6,
                -6,
                11,
                -3,
                0.008,
                1.331,
                0.476,
                -4,
                -6,
                0.66,
                0.81,
            ],
            12: [
                0.021,
                0.752,
                0.038,
                -4,
                -3,
                12,
                -3,
                0.012,
                1.345,
                0.486,
                -3,
                -8,
                0.7,
                0.84,
            ],
            19: [
                0.016,
                0.757,
                0.034,
                -5,
                -5,
                11,
                -3,
                0.009,
                1.338,
                0.48,
                -4,
                -7,
                0.68,
                0.81,
            ],
            22: [
                0.005,
                0.765,
                0.011,
                -7,
                -11,
                9,
                -2,
                0.005,
                1.29,
                0.465,
                -6,
                -4,
                0.61,
                0.72,
            ],
            26: [
                -0.011,
                0.792,
                -0.004,
                -8,
                -12,
                7,
                -1,
                -0.022,
                1.165,
                0.401,
                -6,
                6,
                0.49,
                0.76,
            ],
            29: ready,
        }
    else:
        ready = [
            0.009,
            0.778,
            0.022,
            -15,
            -31,
            12,
            -2,
            32,
            -35,
            -24,
            10,
            -6,
            6,
            18,
            -91,
            -55,
            -23,
            -19,
            15,
            23,
            -5,
        ]
        keys = {
            0: ready,
            4: [
                -0.016,
                0.758,
                -0.003,
                -22,
                -41,
                15,
                -4,
                39,
                -33,
                -17,
                10,
                -5,
                9,
                18,
                -112,
                -38,
                -36,
                4,
                22,
                26,
                -6,
            ],
            7: [
                -0.028,
                0.742,
                -0.017,
                -24,
                -46,
                16,
                -5,
                46,
                -30,
                -11,
                8,
                -3,
                11,
                17,
                -128,
                -18,
                -32,
                13,
                44,
                26,
                -5,
            ],
            9: [
                -0.022,
                0.748,
                -0.008,
                -13,
                -22,
                13,
                -4,
                42,
                -34,
                -13,
                12,
                -4,
                9,
                19,
                -104,
                16,
                -3,
                26,
                61,
                24,
                -4,
            ],
            11: [
                0.002,
                0.764,
                0.012,
                1,
                6,
                5,
                -3,
                24,
                -46,
                -23,
                3,
                -4,
                2,
                18,
                -42,
                39,
                28,
                26,
                90,
                27,
                -12,
            ],
            12: [
                0.02,
                0.765,
                0.021,
                8,
                17,
                3,
                -1,
                31,
                -47,
                -35,
                2,
                -4,
                2,
                22,
                -25,
                43,
                56,
                28,
                99,
                31,
                -18,
            ],
            14: [
                0.036,
                0.752,
                0.026,
                13,
                26,
                3,
                0,
                42,
                -47,
                -42,
                2,
                -6,
                3,
                23,
                -4,
                46,
                69,
                28,
                100,
                31,
                -13,
            ],
            15.5: [
                0.044,
                0.737,
                0.017,
                14,
                29,
                5,
                3,
                44,
                -48,
                -43,
                2,
                -6,
                3,
                24,
                0,
                47,
                70,
                29,
                98,
                31,
                -8,
            ],
            17.75: [
                0.03,
                0.738,
                0.018,
                6,
                15,
                9,
                2,
                31,
                -48,
                -37,
                1,
                -6,
                3,
                23,
                -47,
                43,
                37,
                26,
                77,
                27,
                -5,
            ],
            19.5: [
                0.019,
                0.752,
                0.021,
                -2,
                -3,
                11,
                0,
                23,
                -48,
                -29,
                2,
                -7,
                5,
                20,
                -79,
                26,
                12,
                17,
                56,
                24,
                -5,
            ],
            22: [
                0.013,
                0.761,
                0.022,
                -9,
                -22,
                13,
                -1,
                24,
                -40,
                -26,
                8,
                -6,
                6,
                18,
                -98,
                -19,
                -10,
                5,
                28,
                25,
                -4,
            ],
            25: ready,
        }
    return PchipInterpolator(list(keys), list(keys.values()))(t)


def solve(doc, arr, clip):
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
    hands = (
        {k: spec(k, inv) for k in h.SIDES}
        if clip == S
        else {k: (None, None, pole.shape(inv, k), None) for k in h.SIDES}
    )

    def frame(row, t, clip):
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
            ankle, shoe, _ = support(clip, t, s)
            knee_dir = rot((14 if s == 1 else -23) + 0.33 * yaw)[:, 2]
            knee, n = bend(
                pos[a],
                ankle,
                np.linalg.norm(p[b] - p[a]),
                np.linalg.norm(p[ft] - p[b]),
                knee_dir,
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
        place("Head", rot(turn * 0.13, 6 + pitch * 0.15, tilt * 0.21))

        props = {}
        if clip == P:
            center = row[7:10]
            M = rot(row[10], 0, row[11] - 90)
            props = dict(origin=center, rotation=M)
            heading = M[:, 1]
            for side, s, y, el in [
                ("Left", 1, 0.16, row[12]),
                ("Right", -1, -0.16, row[13]),
            ]:
                sh, up, lo, hand = [
                    side + k for k in ("Shoulder", "UpperArm", "LowerArm", "Hand")
                ]
                place(sh, D["UpperChest"] @ rot(-s * 17, 0, s * 5))
                A = pos[sh] + D[sh] @ (p[up] - p[sh])
                f = unit(center + y * heading - A)
                for i in range(10):
                    tool = shaft_frame(heading, f, s)
                    off, palm = pole.palm(s)
                    W = center + y * heading + tool @ np.array([off[0], 0, off[2]])
                    wrist = tool @ palm
                    l1, l2 = (
                        np.linalg.norm(p[lo] - p[up]),
                        np.linalg.norm(p[hand] - p[lo]),
                    )
                    E, n = bend(A, W, l1, l2, np.array([s * el, -0.78, -0.07]))
                    f = unit(W - E)
                u = unit(E - A)
                X = s * u
                Y = unit(np.cross(f, X))
                place(up, np.column_stack([X, Y, np.cross(X, Y)]))
                v = wrist @ unit(p[hand] - p[lo])
                bent = R.from_quat(np.r_[np.cross(v, f), 1 + v @ f])
                place(lo, bent.as_matrix() @ wrist)
                place(hand, wrist)
                report[side + "_reach"] = 1000 * np.linalg.norm(pos[hand] - W)
                report[side + "_elbow"] = degrees(-u, f)
                report[side + "_wrist"] = np.degrees(bent.magnitude())
                report[side + "_twist"] = degrees(Y, wrist[:, 2])
        else:
            for side, s, prefix, config in [
                ("Left", 1, "left_", row[7:14]),
                ("Right", -1, "", row[14:]),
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
                palm, center, _, _ = hands[side]
                neutral = rot(az, -alt, roll)
                tool = neutral @ rot(0, push) @ rot(yaw)
                palm = tool @ palm
                v = palm @ unit(p[hand] - p[lo])
                bent = R.from_quat(np.r_[np.cross(v, f), 1 + v @ f])
                place(lo, bent.as_matrix() @ palm)
                place(hand, palm)
                props[prefix + "rotation"] = tool
                props[prefix + "origin"] = pos[hand] - tool @ center
                report[side + "_elbow"] = degrees(-u, f)
                report[side + "_wrist"] = np.degrees(bent.magnitude())
                report[side + "_twist"] = degrees(Y, palm[:, 2])
        q = {}
        for k, d in D.items():
            par = parents[k]
            r = D[par] @ bind[par][:3, :3] if par else np.eye(3)
            q[k] = R.from_matrix(r.T @ d @ bind[k][:3, :3]).as_quat()
        for side in h.SIDES:
            q.update(hands[side][2])
        require(set(q) == set(rig["core"]), "Incomplete rig")
        return pos["Hips"], q, report, props

    grid = np.arange(4 * (evidence()[clip]["frames"] - 1) + 1) / 4
    hip, q, report, props = zip(
        *(frame(row, t, clip) for t, row in zip(grid, plan(clip, grid)))
    )
    curves = {k: continuous([a[k] for a in q]) for k in q[0]}
    times = (grid / 30).astype("<f4")
    hip = np.array(hip, dtype="<f4")
    channels = dict(
        time=times,
        hip=hip,
        **curves,
        **{k: np.array([a[k] for a in props]) for k in props[0]},
    )
    static = {}
    if clip == S:
        static = dict(
            mount=hands["Right"][-1],
            left_mount=hands["Left"][-1],
            impact=channels["origin"][48] + channels["rotation"][48, :, 1] * 0.862,
        )
    out = OUT / "body"
    out.mkdir(parents=True, exist_ok=True)
    ranges = {
        k: [round(min(a[k] for a in report), 4), round(max(a[k] for a in report), 4)]
        for k in report[0]
    }
    print(clip, ranges)
    (out / (clip + "_ranges.json")).write_text(
        json.dumps(ranges, indent=2), encoding="utf8"
    )
    for step in [1, 4]:
        samples = len(times[::step])
        np.savez(
            out / (clip + f"_{samples}.npz"),
            **{k: v[::step] for k, v in channels.items()},
            **static,
        )
    if clip == P:
        np.savez(out / (clip + ".npz"), **{k: v[::4] for k, v in channels.items()})
        np.savez(
            out / (clip + "_prop.npz"),
            **{k: channels[k] for k in ["time", "origin", "rotation"]},
        )
    return times, hip, curves


if __name__ == "__main__":
    raw, doc, arr = read(SRC)
    require(sha256(raw).hexdigest() == h.MODEL, "Wrong bind")
    import sys

    for clip in [S] if "--sword" in sys.argv else [P, S]:
        solve(doc, arr, clip)
