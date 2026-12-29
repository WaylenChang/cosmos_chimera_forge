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
from motion525_prop import h, OUT, SRC, EDGE, NORMAL, AXE_TURN, spec, read

IDLE = "chr_wpn_axe_1h_idle"
BLOCK = "chr_wpn_axe_1h_block"
SWEEP = "chr_atk_axe_1h_sweep"


def evidence():
    data = json.loads((h.BASE / "motion514/landmarks.json").read_bytes())

    def get(k, phase):
        (row,) = [
            r
            for r in data["events"][k]
            if r["phase"] == phase
            and r["mode"] == "one_hand_shield"
            and r["gear"] == "axe"
            and r["grade"] == "B"
        ]
        return {
            p["frame"]: {k: v["xy"] for k, v in p["points"].items()}
            for p in row["observations"]
        }

    a = get(IDLE, "low_axe_idle")
    b = get(BLOCK, "shield_ready")
    c = get(SWEEP, "right_to_left_cut")
    require(
        all(
            a[f]["right_wrist"][1] > a[f]["upper_center"][1]
            and a[f]["tool_end"][0] > a[f]["right_wrist"][0]
            for f in [67, 80, 88]
        ),
        "Low outward carry",
    )
    require(
        all(
            b[f]["target"][0]
            < b[f]["shield"][0]
            < b[f]["upper_center"][0]
            < b[f]["right_wrist"][0]
            for f in [0, 28, 42, 101, 115, 133, 159]
        ),
        "Shield relative to opponent",
    )
    require(
        c[75]["tool_end"][0] > c[75]["right_wrist"][0] > c[75]["head"][0]
        and c[75]["tool_end"][1] < c[75]["right_wrist"][1]
        and c[79]["flash"][0] < c[75]["right_wrist"][0]
        and c[87]["tool_end"][0] < c[87]["grip_area"][0] < c[87]["head"][0]
        and c[87]["tool_end"][1] > c[87]["grip_area"][1],
        "Descending crosscut",
    )
    contracts = {
        k: data["catalog"][k]["game"]["one_hand_shield"] for k in [IDLE, BLOCK, SWEEP]
    }
    require(
        [c["frames"] for c in contracts.values()] == [60, 28, 30]
        and contracts[SWEEP]["events"][0]["frame"] == 14,
        "Timing drift",
    )
    return contracts


def plan(clip, t):
    # Pelvic shift, yaw, thoracic yaw/pitch/roll. Left and right upper and lower
    # bearing/elevation followed by hand roll, wrist pitch and radial correction.
    # fmt: off
    base=[0,.820,0,-9,-15,5,0, 82,-74,18,-7,3,-5,19, -67,-68,-12,-29,48,23,-12]
    guard=[.016,.778,.023,-16,-30,10,-2, 29,-34,-22,16,-5,11,22, -86,-60,-16,-24,46,24,-10]
    if clip==IDLE:
     phase=2*np.pi*t/t[-1]
     d=np.array([.004,.005,-.002,1.4,2.5,-1,.5, 2,-1,1,1,1,0,0, -2,1,-2,3,2,-2,0])
     z=np.array([.002,0,0,0,.8,0,0, -1,1,-2,1,0,0,1, 1,-1,1,0,1,0,0])
     return np.array(base)+(.5-.5*np.cos(phase[:,None]))*d+np.sin(phase[:,None])*z
    if clip==BLOCK:
     keys={0:base,3:[-.008,.807,-.008,-10,-20,6,-1, 60,-58,-5,10,-1,7,19, -71,-65,-14,-26,49,23,-10],
     7:[.009,.783,.013,-16,-28,9,-2, 32,-35,-20,20,-7,12,22, -80,-62,-14,-25,47,24,-10],
     10:guard,14:[.019,.772,.028,-17,-32,11,-2, 26,-30,-21,13,-7,9,20, -87,-58,-17,-24,48,24,-10],
     19:guard,23:[.005,.798,.008,-13,-23,8,-1, 52,-54,-10,11,-2,8,19, -77,-62,-14,-25,47,24,-10],
     27:base}
    else:
     keys={0:base,3:[-.004,.803,.004,-11,-22,8,-1, 43,-49,-14,17,-3,10,20, -72,-63,-12,-15,38,20,-10],
   6:[-.024,.770,-.020,-17,-34,11,-3, 22,-43,-20,11,-4,7,20, -104,-45,-35,2,31,16,-7],
   9:[-.043,.792,-.041,-24,-45,6,-6, 21,-51,-18,10,-3,7,22, -107,-31,-56,20,31,10,-5],
   10:[-.038,.795,-.031,-21,-42,5,-6, 30,-56,-8,6,1,5,23, -99,-28,-55,22,35,11,-6],
   12:[-.009,.789,.002,-6,-18,8,-3, 99,-52,32,-5,8,1,21, -48,-37,-21,19,60,21,-16],
   14:[.026,.764,.041,10,19,13,3, 154,-32,77,-15,7,2,16, 10,-51,40,13,76,29,-25],
   16:[.046,.738,.056,23,50,18,7, 179,-33,106,-20,11,4,17, 39,-41,78,-1,85,29,-26],
   18:[.045,.739,.052,24,54,19,6, 181,-35,107,-20,12,3,16, 42,-45,83,-4,87,27,-26],
   20:[.033,.752,.042,19,42,16,4, 166,-36,95,-18,10,4,14, 31,-47,69,-1,81,25,-24],
   23:[.018,.783,.029,5,10,13,2, 120,-50,52,0,7,5,16, -8,-55,35,-4,66,23,-16],
   26:[.004,.809,.013,-5,-10,7,1, 66,-56,1,12,3,6,19, -45,-62,5,-17,51,22,-10],
   29:base}
    # fmt: on
    return PchipInterpolator(list(keys), list(keys.values()))(t)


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
            ankle = np.array([s * 0.159, 0.14315, 0.106 * s - 0.023])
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
        place("Head", rot(turn * 0.13, 6 + pitch * 0.15, tilt * 0.21))
        props = {}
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
            tool = neutral @ rot(0, push) @ rot(yaw - (AXE_TURN if s == -1 else 0))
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
        for side in h.SIDES:
            q.update(hands[side][2])
        require(set(q) == set(rig["core"]), "Incomplete rig")
        return pos["Hips"], q, report, props

    out = OUT / "body"
    out.mkdir(parents=True, exist_ok=True)
    result = {}
    details = {}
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
        static = dict(mount=hands["Right"][-1], left_mount=hands["Left"][-1])
        ranges = {
            k: [
                round(min(a[k] for a in report), 2),
                round(max(a[k] for a in report), 2),
            ]
            for k in report[0]
        }
        if clip == SWEEP:
            edge = channels["origin"] + channels["rotation"] @ EDGE
            static["impact"] = edge[56]
            velocity = unit(edge[57] - edge[55])
            normal = channels["rotation"][56] @ NORMAL
            ranges.update(
                impact=edge[56].tolist(),
                edge_speed_direction=velocity.tolist(),
                angle=degrees(velocity, normal),
            )

        print(clip, ranges)
        details[clip] = ranges
        for n, step in [(count, 4), (len(times), 1)]:
            np.savez(
                out / (clip + f"_{n}.npz"),
                **{k: v[::step] for k, v in channels.items()},
                **static,
            )
    (out / "events.json").write_text(json.dumps(details, indent=2), encoding="utf8")
    return result


if __name__ == "__main__":
    raw, doc, arr = read(SRC)
    require(hashlib.sha256(raw).hexdigest() == h.MODEL, "Wrong bind")
    solve(doc, arr)
