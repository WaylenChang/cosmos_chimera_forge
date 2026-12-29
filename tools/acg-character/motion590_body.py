"""Independent full-body right-hand small weapon solve from the 428 rest skeleton."""

from hashlib import sha256
import json
import numpy as np
from scipy.spatial.transform import Rotation as R
from scipy.interpolate import PchipInterpolator
from motion431_legs import profile
from motion433_guard import rot, unit, bend, axis, degrees
from motion429_rig import require
from motion590_study import IDLE, B, F, S, W
from motion590_prop import h, OUT, SRC, read, spec, geometry, shape
from motion570_body import continuous


def evidence():
    data = json.loads((OUT / "landmarks.json").read_bytes())
    require(data["actor_sha256"] == h.MODEL, "Rest")
    obs = {
        k: {p["frame"]: p["points"] for row in rows for p in row["observations"]}
        for k, rows in data["events"].items()
    }
    require(
        obs[IDLE][30]["right_wrist"][1] > obs[IDLE][30]["belt"][1]
        and obs[B][15480]["grip"][1] < obs[B][15480]["belt"][1],
        "Grip height",
    )
    require(
        obs[S][3306]["tip"][0] < obs[S][3306]["head"][0]
        and obs[S][3310]["tip"][0] > obs[S][3310]["head"][0],
        "Turn",
    )
    require(
        obs[F][802]["right_wrist"][0] > obs[F][802]["head"][0]
        and obs[F][816]["right_wrist"][1] < obs[F][802]["right_wrist"][1]
        and 10627 in obs[F],
        "Two extensions and the response",
    )
    require(
        obs[W][28]["rod_head"][0] > obs[W][28]["right_wrist"][0]
        and obs[W][40]["right_wrist"][0] < obs[W][40]["head"][0],
        "Rod across front",
    )
    return {k: r["dual_wield"] for k, r in data["catalog"].items() if obs[k]}


def support(clip, t, s):
    return np.array([s * 0.145, 0.14315, -s * 0.093]), rot(20 if s > 0 else -13), True


def plan(clip, t):
    # Hips XYZ, pelvis yaw, chest yaw/pitch/bank. Two sets of upper arm and
    # forearm bearings, roll, wrist elevation and deviation, left-hand curl.
    rest = [
        0.002,
        0.824,
        -0.007,
        9,
        16,
        4,
        1,
        108,
        -70,
        39,
        -53,
        5,
        3,
        2,
        -79,
        -68,
        -11,
        -58,
        7,
        25,
        -4,
        0.91,
    ]
    if clip == IDLE:
        a = np.tile(rest, (len(t), 1))
        x = 2 * np.pi * t / 59
        a += (1 - np.cos(x))[:, None] * np.array(
            [
                0.003,
                0.003,
                0.002,
                -0.3,
                0.7,
                -0.75,
                -0.2,
                1,
                0.2,
                -1,
                1,
                0.3,
                0.2,
                0,
                1,
                0.3,
                0.5,
                1,
                1,
                -0.4,
                0.4,
                -0.05,
            ]
        )
        return a
    if clip == B:
        high = [
            -0.015,
            0.765,
            0.044,
            8,
            -15.25,
            13,
            3,
            10,
            -39,
            -70,
            7,
            -13,
            3,
            -6,
            -50,
            -9,
            36,
            13,
            -50,
            31,
            -5,
            0.72,
        ]
        keys = {
            0: rest,
            3: [
                0.003,
                0.803,
                0.003,
                10,
                14,
                6,
                -1,
                74,
                -63,
                -7,
                -34,
                -18,
                3,
                3,
                -83,
                -53,
                -4,
                -22,
                -7,
                19,
                -3,
                0.76,
            ],
            6: [
                -0.006,
                0.763,
                0.027,
                9,
                -2,
                12,
                1,
                44,
                -46,
                -38,
                3,
                -18,
                2,
                3,
                -77,
                -12,
                26,
                3,
                -36,
                12,
                -4,
                0.71,
            ],
            9: high,
            16: high,
            19: [
                -0.008,
                0.761,
                0.025,
                9,
                -1,
                11,
                1,
                49,
                -47,
                -35,
                3,
                -19,
                2,
                3,
                -74,
                -19,
                22,
                -4,
                -34,
                13,
                -5,
                0.74,
            ],
            22: [
                0.002,
                0.806,
                0.003,
                10,
                15,
                7,
                0,
                82,
                -62,
                3,
                -36,
                -13,
                3,
                3,
                -86,
                -55,
                -6,
                -27,
                -9,
                21,
                -4,
                0.8,
            ],
            25: rest,
        }
    elif clip == S:
        keys = {
            0: rest,
            3: [
                0.029,
                0.792,
                -0.041,
                -6,
                -14,
                9,
                0,
                77,
                -57,
                5,
                -16,
                0,
                8,
                4,
                -92,
                -44,
                -49,
                -22,
                19,
                27,
                -3,
                0.82,
            ],
            6: [
                0.05,
                0.741,
                -0.067,
                -16,
                -35,
                17,
                -5,
                45,
                -42,
                -17,
                12,
                -8,
                10,
                7,
                -112,
                -41,
                -85,
                3,
                23,
                25,
                -3,
                0.68,
            ],
            8: [
                0.012,
                0.723,
                0.014,
                -3,
                -7,
                19,
                -7,
                70,
                -37,
                -8,
                -3,
                5,
                6,
                5,
                -66,
                -43,
                -22,
                11,
                34,
                32,
                -3,
                0.55,
            ],
            10: [
                -0.043,
                0.718,
                0.118,
                19,
                38,
                19,
                -3,
                133,
                -45,
                39,
                -21,
                12,
                5,
                4,
                -11,
                -55,
                39,
                -8,
                55,
                35,
                -3,
                0.54,
            ],
            12: [
                -0.068,
                0.716,
                0.145,
                32,
                65,
                21,
                2,
                160,
                -44,
                64,
                -20,
                20,
                4,
                5,
                32,
                -48,
                69,
                -27,
                49,
                30,
                -6,
                0.73,
            ],
            14: [
                -0.064,
                0.731,
                0.126,
                34,
                68,
                15,
                3,
                161,
                -45,
                79,
                -26,
                21,
                4,
                6,
                39,
                -47,
                79,
                -28,
                40,
                29,
                -8,
                0.72,
            ],
            17: [
                -0.04,
                0.756,
                0.064,
                21,
                43,
                11,
                2,
                138,
                -58,
                57,
                -41,
                18,
                5,
                5,
                11,
                -56,
                54,
                -24,
                40,
                26,
                -4,
                0.75,
            ],
            20: [
                -0.008,
                0.8,
                0.017,
                12,
                22,
                7,
                1,
                117,
                -65,
                47,
                -52,
                10,
                4,
                3,
                -51,
                -67,
                8,
                -41,
                23,
                25,
                -3,
                0.87,
            ],
            23: rest,
        }
    elif clip == W:
        keys = {
            0: rest,
            4: [
                0.021,
                0.804,
                -0.022,
                -3,
                -11,
                4,
                -2,
                65,
                -61,
                3,
                -23,
                9,
                5,
                5,
                -84,
                -29,
                -19,
                18,
                -3,
                15,
                -2,
                0.76,
            ],
            7: [
                0.03,
                0.767,
                -0.026,
                -14,
                -29,
                13,
                -6,
                38,
                -54,
                -14,
                4,
                9,
                4,
                6,
                -119,
                -39,
                -80,
                -11,
                28,
                21,
                -4,
                0.62,
            ],
            9: [
                0.006,
                0.757,
                0.015,
                0,
                2,
                15,
                -5,
                62,
                -48,
                6,
                -4,
                10,
                8,
                6,
                -87,
                -55,
                -13,
                -8,
                42,
                28,
                -4,
                0.56,
            ],
            11: [
                -0.03,
                0.76,
                0.068,
                15,
                32,
                15,
                -3,
                119,
                -49,
                31,
                -18,
                16,
                7,
                5,
                -43,
                -65,
                45,
                -17,
                61,
                37,
                -4,
                0.55,
            ],
            13: [
                -0.049,
                0.752,
                0.084,
                25,
                54,
                16,
                1,
                151,
                -45,
                56,
                -23,
                14,
                8,
                5,
                14,
                -54,
                76,
                -16,
                51,
                32,
                -4,
                0.76,
            ],
            16: [
                -0.041,
                0.761,
                0.062,
                26,
                51,
                14,
                2,
                149,
                -49,
                67,
                -25,
                16,
                7,
                3,
                23,
                -46,
                79,
                -25,
                39,
                27,
                -5,
                0.79,
            ],
            20: [
                -0.016,
                0.791,
                0.011,
                14,
                23,
                8,
                1,
                123,
                -62,
                47,
                -43,
                9,
                4,
                4,
                -45,
                -58,
                26,
                -49,
                23,
                24,
                -4,
                0.87,
            ],
            23: rest,
        }
    elif clip == F:
        keys = {
            0: rest,
            3: [
                0.024,
                0.792,
                -0.03,
                0,
                -3,
                8,
                -1,
                75,
                -56,
                10,
                -23,
                6,
                6,
                5,
                -103,
                -58,
                4,
                -31,
                27,
                31,
                -5,
                0.83,
            ],
            5: [
                0.01,
                0.765,
                -0.021,
                4,
                9,
                12,
                -3,
                84,
                -53,
                8,
                -16,
                7,
                4,
                4,
                -105,
                -63,
                24,
                -18,
                44,
                36,
                -5,
                0.75,
            ],
            7: [
                -0.027,
                0.754,
                0.055,
                13,
                28,
                17,
                -4,
                112,
                -47,
                27,
                -18,
                12,
                4,
                6,
                -82,
                -66,
                46,
                -21,
                60,
                37,
                -4,
                0.59,
            ],
            8: [
                -0.047,
                0.752,
                0.113,
                18,
                37,
                19,
                -4,
                134,
                -44,
                47,
                -23,
                16,
                6,
                4,
                -55,
                -67,
                45,
                -17,
                62,
                37,
                -5,
                0.57,
            ],
            9: [
                -0.05,
                0.747,
                0.13,
                20,
                40,
                20,
                -3,
                136,
                -43,
                48,
                -20,
                17,
                5,
                3,
                -44,
                -65,
                44,
                -16,
                61,
                37,
                -5,
                0.58,
            ],
            11: [
                -0.011,
                0.765,
                0.016,
                7,
                14,
                11,
                -2,
                96,
                -51,
                14,
                -21,
                8,
                5,
                5,
                -107,
                -62,
                38,
                -21,
                54,
                34,
                -4,
                0.74,
            ],
            13: [
                -0.042,
                0.761,
                0.091,
                16,
                34,
                17,
                -3,
                119,
                -47,
                37,
                -15,
                13,
                6,
                4,
                -63,
                -69,
                46,
                -14,
                63,
                36,
                -5,
                0.61,
            ],
            14: [
                -0.054,
                0.755,
                0.132,
                20,
                42,
                19,
                -3,
                135,
                -44,
                44,
                -16,
                16,
                5,
                3,
                -44,
                -68,
                45,
                -8,
                64,
                36,
                -4,
                0.6,
            ],
            16: [
                -0.024,
                0.78,
                0.06,
                14,
                27,
                12,
                -2,
                122,
                -55,
                45,
                -31,
                12,
                5,
                4,
                -74,
                -62,
                22,
                -29,
                39,
                33,
                -5,
                0.78,
            ],
            19: rest,
        }
    else:
        raise ValueError(clip)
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
    hands = {k: spec(k, inv) for k in h.SIDES}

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
        for k, weight in [("Spine", 0.30), ("Chest", 0.70), ("UpperChest", 1)]:
            place(
                k,
                rot(
                    yaw + (turn - yaw) * weight,
                    pitch * (0.52 + 0.48 * weight),
                    tilt * (0.28 + 0.72 * weight),
                ),
            )
        place("Neck", rot(turn * 0.51, pitch * 0.68, tilt * 0.48))
        place("Head", rot(turn * 0.13, 6 + pitch * 0.15, tilt * 0.21))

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
            palm, center, _, _ = hands[side]
            neutral = rot(az, -alt, roll)
            tool = neutral @ rot(0, push) @ rot(yaw)
            palm = tool @ palm
            v = palm @ unit(p[hand] - p[lo])
            bent = R.from_quat(np.r_[np.cross(v, f), 1 + v @ f])
            place(lo, bent.as_matrix() @ palm)
            place(hand, palm)
            if s < 0:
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
        q.update(hands["Right"][2])
        q.update(shape(inv, row[-1]))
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
    static = dict(mount=hands["Right"][-1])
    if evidence()[clip]["events"]:
        i = evidence()[clip]["events"][0]["frame"] * 4
        end = geometry()["wand" if clip == W else "dagger"][0][:, 1].max()
        static["impact"] = channels["origin"][i] + channels["rotation"][i, :, 1] * end
    out = OUT / "body"
    ranges = {
        k: [round(min(a[k] for a in report), 4), round(max(a[k] for a in report), 4)]
        for k in report[0]
    }
    print(clip, ranges, static.get("impact", ""))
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
    return times, hip, curves


if __name__ == "__main__":
    import sys

    raw, doc, arr = read(SRC)
    require(sha256(raw).hexdigest() == h.MODEL, "428")
    for clip in evidence():
        if len(sys.argv) < 2 or clip.split("_")[-1] in sys.argv:
            solve(doc, arr, clip)
