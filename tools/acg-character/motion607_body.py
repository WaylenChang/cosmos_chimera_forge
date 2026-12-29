"""Fresh paired cuts and stepping thrusts on the 428 bind. No legacy pose tracks."""

from hashlib import sha256
import json
import numpy as np
from scipy.spatial.transform import Rotation as R
from scipy.interpolate import PchipInterpolator
from motion431_legs import profile
from motion433_guard import rot, unit, bend, axis, degrees
from motion429_rig import require
from motion607_study import OUT, SRC, h, read
from motion607_prop import spec, geometry
from motion570_body import continuous


def evidence():
    doc = json.loads((OUT / "landmarks.json").read_bytes())
    require(doc["actor"] == h.MODEL, "428")
    for clip, windows in doc["events"].items():
        for src, start, stop in windows:
            p = {
                v["frame"]: v["points"]
                for v in doc["sources"][src]["observations"]
                if start <= v["frame"] <= stop
            }
            require(
                len(p) >= 3 and any("gripA" in r or "gripB" in r for r in p.values()),
                "Missing landmarks",
            )
        if "dash" in clip:
            low = {r["frame"]: r["points"] for r in doc["sources"][0]["observations"]}
            require(
                low[111]["head"][1] > low[99]["head"][1]
                and low[111]["gripB"][0] > low[111]["head"][0],
                "Lunge",
            )
    return doc["catalog"]


def support(clip, t, s):
    sign = 1 if clip.endswith("_l") else -1
    lead = s == sign
    z = 0.0
    y = 0.0
    if "dash" in clip:
        a, b = (2.0, 9.0) if lead else (10.0, 18.0)
        u = np.clip((t - a) / (b - a), 0.0, 1.0)
        z = 0.435 * u * u * (3 - 2 * u)
        y = (0.062 if lead else 0.047) * np.sin(u * np.pi) ** 2
    return np.array([s * 0.145, 0.14315 + y, z]), rot(13 * s), y < 1e-6


def plan(clip, t):
    # Canonical active right. Both absolute arm beams are mapped anatomically,
    # retaining each side's own bind frame, finger fit and inverse mount.
    # Hips XYZ, pelvis yaw, chest yaw / pitch / bank, active + passive
    # arm az/el, forearm az/el, roll, wrist push and lateral deviation.
    # fmt: off
    start=[0,.81,0,0,0,7,0, -69,-61,8,-26,13,22,1, 69,-61,-8,-26,-13,22,-1]
    if "front" in clip:
        keys={
        0:start,
        4:[.027,.784,-.04,-14,-29,9,-4,-90,-37,-29,14,10,12,2, 34,-53,-4,-16,-30,25,-3],
        6:[.011,.782,-.01,-10,-21,10,-5,-80,-19,-10,21,23,14,7, 50,-48,-4,-23,-27,22,-3],
        9:[-.027,.764,.073,10,16,13,-2,-11,-36,24,-10,15,31,22, 86,-46,35,-36,-4,23,-4],
        12:[-.04,.755,.107,20,39,15,3,28,-43,58,-35,10,35,1, 116,-52,55,-35,-8,17,-4],
        16:[-.026,.775,.04,10,22,11,4,2,-60,36,-30,3,21,0, 89,-53,20,-34,-9,17,-6],
        21:start}
    elif "sweep" in clip:
        keys={
        0:start,
        5:[.029,.779,-.068,-23,-43,8,-6,-118,-32,-43,-5,18,19,4, 20,-47,-5,-9,-30,19,-2],
        8:[.016,.758,-.018,-16,-29,14,-5,-89,-29,-9,1,26,24,7, 45,-51,11,-23,-29,25,-6],
        11:[-.021,.75,.073,14,25,15,0,-4,-36,33,-4,31,30,23, 101,-47,42,-34,-13,24,-1],
        14:[-.039,.738,.103,27,55,17,4,51,-36,84,-13,29,33,3, 128,-50,71,-35,-13,22,-3],
        16:[-.04,.746,.091,26,54,16,4,54,-41,84,-21,22,32,2, 132,-55,75,-37,-15,21,-2],
        20:[-.015,.785,.037,11,26,10,2,-4,-54,43,-29,20,23,2, 97,-58,30,-27,-9,22,-3],
        24:start}
    else:
        keys={
        0:start,
        3:[.045,.761,-.051,-10,-22,15,-6,-98,-49,-18,-12,16,19,5, 34,-42,-4,-3,-22,26,-3],
        6:[.028,.733,.07,6,-11,19,-7,-86,-41,-4,-17,27,25,4, 60,-43,5,-25,-15,24,-2],
        8:[-.009,.721,.165,13,10,20,-4,-42,-50,13,-38,10,33,4, 97,-48,40,-28,-14,20,-3],
        10:[-.041,.716,.245,18,30,22,-2,-15,-50,12,-33,5,37,4, 129,-47,56,-35,-9,20,-3],
        12:[-.064,.722,.313,21,40,21,3,-7,-48,12,-28,5,37,2, 141,-51,71,-34,-8,19,-2],
        15:[-.062,.747,.389,17,27,16,3,-24,-48,21,-15,18,29,2, 111,-47,43,-31,-12,20,-2],
        18:[-.018,.782,.432,5,9,12,1,-61,-48,13,-16,13,20,2, 81,-56,10,-28,-12,20,-1],
        23:[*start[:2],.435,*start[3:]]}
    # fmt: on
    out = PchipInterpolator(list(keys), list(keys.values()))(t)
    if clip.endswith("_l"):
        out[:, [0, 3, 4, 6, 7, 9, 11, 13, 14, 16, 18, 20]] *= -1
    else:
        out[:, 7:21] = np.c_[out[:, 14:21], out[:, 7:14]]
    return out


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
            props[prefix + "rotation"] = tool
            props[prefix + "origin"] = pos[hand] - tool @ center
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
        q.update(hands["Left"][2])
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
    static = dict(mount=hands["Right"][-1], left_mount=hands["Left"][-1])
    if evidence()[clip]["events"]:
        i = evidence()[clip]["events"][0]["frame"] * 4
        pre = "left_" if clip.endswith("_l") else ""
        end = geometry()["right"][0][:, 1].max()
        static["impact"] = (
            channels[pre + "origin"][i] + channels[pre + "rotation"][i, :, 1] * end
        )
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
        if len(sys.argv) < 2 or any(p in clip for p in sys.argv[1:]):
            solve(doc, arr, clip)
