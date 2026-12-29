"""Independent sword state changes on the bind skeleton."""

from hashlib import sha256
import json
import numpy as np
from scipy.spatial.transform import Rotation as R
from scipy.interpolate import PchipInterpolator
from motion431_legs import profile
from motion433_guard import rot, unit, bend, axis, degrees
from motion429_rig import require
from motion616_study import OUT, SRC, h, read, DRAW, STOW
from motion616_prop import spec, right, DRAW_DISTANCE
from motion590_prop import shape
from motion570_body import continuous


def evidence():
    data = json.loads((OUT / "landmarks.json").read_bytes())
    require(data["actor"] == h.MODEL, "428")
    poses = {
        k: {p["frame"]: p["points"] for p in v["observations"]}
        for k, v in data["events"].items()
    }

    def spread(k, t):
        a = poses[k][t]
        return np.linalg.norm(np.subtract(a["footA"], a["footB"]))

    require(
        spread(DRAW, 10) > spread(DRAW, 0) and spread(STOW, 40) > spread(STOW, 66),
        "Foot spread",
    )
    return data["catalog"]


def ease(t, a, b):
    u = np.clip((t - a) / (b - a), 0, 1)
    return u * u * (3 - 2 * u)


def support(clip, t, s):
    u = ease(t, 4, 13) if s > 0 else 0
    return (
        np.array(
            [s * 0.125 + 0.054 * u, 0.14315 + 0.038 * np.sin(u * np.pi) ** 2, 0.126 * u]
        ),
        rot(15 * s),
        True,
    )


def plan(clip, t):
    # Hips, pelvis yaw, chest yaw / pitch / bank, off-arm beams, roll and wrist.
    keys = {
        0: [0, 0.825, 0.00, 0, 1, 3, 0, 82, -72, 24, -52, 3, 3, 2],
        3: [-0.005, 0.808, 0.012, 1, 10, 7, -3, 89, -64, 33, -37, -5, 6, 0],
        6: [-0.021, 0.785, 0.023, 3, 8, 6, 3, 95, -56, 38, -34, -15, 8, -3],
        9: [-0.019, 0.777, 0.037, 1, 12, 10, 2, 108, -48, 44, -32, -21, 10, -2],
        11: [0.007, 0.773, 0.052, -2, 10, 13, 2, 110, -42, 48, -31, -12, 12, -3],
        14: [0.029, 0.774, 0.061, -8, -11, 9, 4, 90, -51, 23, -18, -8, 6, -2],
        17: [0.018, 0.793, 0.044, -7, -13, 7, 2, 67, -56, 10, -21, -10, 4, -2],
    }
    return PchipInterpolator(list(keys), list(keys.values()))(t)


def tool_path(t, pos, D, center):
    axis = unit(np.array([0.60, -0.29, -0.76]))
    z = unit(np.array([0.76, 0, 0.60]))
    base = D["Hips"] @ np.column_stack([np.cross(axis, z), axis, z]) @ rot(12)
    o = pos["Hips"] + D["Hips"] @ np.array([0.024, 0.145, 0.24])
    u = 1 - ease(t, 3.75, 6)
    away = 1 - ease(t, 2.8, 5.65)
    lift = DRAW_DISTANCE * ease(t, 6, 11)
    held = o - base[:, 1] * lift
    wrist = held + base @ (center - [0.069 * away, 0, 0])
    tool = base
    pole = np.array([-1, -0.72, 0.2]) + np.array([0, 0.82, -0.02]) * ease(t, 0, 3) * (
        1 - ease(t, 6, 10)
    )
    if t < 3.8:
        w = ease(t, 0, 3.8)
        tool = (
            R.from_rotvec(
                R.from_matrix(rot(20, 42, -43) @ base.T).as_rotvec() * (1 - w)
            ).as_matrix()
            @ base
        )
        wrist = (
            w * wrist
            + (1 - w) * np.array([-0.188, 0.978, 0.149])
            + np.array([-0.014, 0.051, 0.009]) * np.sin(np.pi * w)
        )
        pole += (1 - w) * np.array([0.1, 0, -0.35])
    if t > 11:
        w = ease(t, 11, 17)
        tool = (
            R.from_rotvec(
                R.from_matrix(rot(3, 40, 7) @ base.T).as_rotvec() * w
            ).as_matrix()
            @ base
        )
        wrist = (
            w * np.array([-0.251, 0.989, 0.265])
            + (1 - w) * wrist
            + np.array([-0.044, 0.061, 0.051]) * np.sin(np.pi * w)
        )
        pole += w * np.array([0.3, 0, -0.68])
    props = dict(
        left_origin=o,
        left_rotation=base,
        origin=held if t <= 11 else wrist - tool @ center,
        rotation=base if t <= 11 else tool,
        closed=float(t >= 6),
    )
    return tool, wrist, pole, u, props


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
            ("Right", -1, "", row[7:14]),
        ]:
            sh, up, lo, hand = [
                side + k for k in ("Shoulder", "UpperArm", "LowerArm", "Hand")
            ]
            bearing, el, az, alt, roll, push, yaw = config
            lift = np.clip((el + 64) * 0.20, 0, 8)
            lead = np.clip(9 + (turn - bearing) * s * 0.08, 1, 15)
            place(sh, D["UpperChest"] @ rot(-s * lead, 0, s * (lift - 3)))
            palm, center, _, _ = hands[side]
            if s < 0:
                D[sh] = D["UpperChest"] @ rot(11, 0, -2)
                place(up, np.eye(3))
                tool, wrist, pole, curl, props = tool_path(t, pos, D, center)
                elbow, _ = bend(
                    pos[up],
                    wrist,
                    np.linalg.norm(p[lo] - p[up]),
                    np.linalg.norm(p[hand] - p[lo]),
                    pole,
                )
                u = unit(elbow - pos[up])
                f = unit(wrist - elbow)
            else:
                f = rot(az, -alt)[:, 2]
                u = rot(bearing, -el)[:, 2]
                tool = rot(az, -alt, roll) @ rot(0, push) @ rot(yaw)
            X = u * s
            Y = unit(np.cross(f, X))
            place(up, np.column_stack([X, Y, np.cross(X, Y)]))
            palm = tool @ palm
            v = palm @ unit(p[hand] - p[lo])
            bent = R.from_quat(np.r_[np.cross(v, f), 1 + v @ f])
            place(lo, bent.as_matrix() @ palm)
            place(hand, palm)
            if s < 0:
                require(np.linalg.norm(pos[hand] - wrist) < 1e-6, "IK")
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
        q.update(right(inv, curl))
        q.update(shape(inv, 0.55 + 0.25 * ease(t, 4, 15)))
        require(set(q) == set(rig["core"]), "Incomplete rig")
        return pos["Hips"], q, report, props

    grid = np.arange(4 * (evidence()[clip]["frames"] - 1) + 1) / 4
    phase = (
        grid
        if clip == DRAW
        else PchipInterpolator([0, 5, 11, 14, 17], [17, 11, 6, 3, 0])(grid)
    )
    hip, q, report, props = zip(
        *(frame(row, t, clip) for t, row in zip(phase, plan(clip, phase)))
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
        static["impact"] = channels["origin"][i]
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
