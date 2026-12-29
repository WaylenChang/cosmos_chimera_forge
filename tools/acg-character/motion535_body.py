"""Original shield and hatchet motions from sparse 535 phase observations and 428 bind lengths."""

import hashlib
import json
import numpy as np
from scipy.spatial.transform import Rotation as R
from scipy.interpolate import PchipInterpolator
from motion431_legs import profile
from motion433_guard import rot, unit, bend, axis, degrees
from motion465_body import continuous
from motion429_rig import require
from motion535_prop import h, OUT, SRC, EDGE, NORMAL, AXE_TURN, spec, read


FRONT = "chr_atk_axe_1h_front"
DASH = "chr_atk_axe_1h_dash"


def evidence():
    d = json.loads((OUT / "landmarks.json").read_bytes())
    obs = {
        row["phase"]: {
            z["frame"]: {k: v["xy"] for k, v in z["points"].items()}
            for z in row["observations"]
        }
        for clip in d["events"].values()
        for row in clip
    }
    a = obs["lift_cut"]
    require(
        a[256]["right_wrist"][1] > a[260]["right_wrist"][1] > a[260]["tool_end"][1]
        and a[260]["shield"][0] < a[260]["head"][0]
        and a[268]["tool_end"][0] < a[268]["grip_area"][0],
        "Shield and axe arc",
    )
    b = obs["upper_drop"]
    require(
        b[128]["right_wrist"][1] < b[128]["head"][1]
        and b[137]["upper_center"][1] < b[138]["upper_center"][1],
        "Shoulder load",
    )
    c = obs["forward_steps"]
    require(
        c[0]["right_ankle"][1] > c[0]["left_ankle"][1]
        and abs(c[12]["right_ankle"][1] - c[12]["left_ankle"][1]) < 8,
        "Foot exchange",
    )
    a = obs["axe_run"]
    require(
        a[0]["butt"][0] > a[0]["right_wrist"][0]
        and a[16]["tool_end"][1] < a[16]["right_wrist"][1],
        "Carry and lift",
    )
    p = obs["planted_load"]
    require(
        p[41]["tool_end"][0] > p[41]["right_wrist"][0]
        and p[54]["tool_end"][0] < p[54]["right_wrist"][0],
        "Arc",
    )
    require(
        d["actor_sha256"] == h.MODEL and set(d["catalog"]) == {FRONT, DASH}, "Roster"
    )
    for name, count in [(FRONT, 26), (DASH, 28)]:
        contract = d["catalog"][name]
        require(
            contract["frames"] == count
            and contract["events"][0]["frame"] == 12
            and contract["root_motion"] == (name == DASH),
            "Contract",
        )
    return d["catalog"]


def plan(clip, t):
    # Shared 525 handoff only at entry and exit. New transfer and upper-body controls throughout.
    # fmt: off
    hold=[0,.820,0,-9,-15,5,0, 82,-74,18,-7,3,-5,19, -67,-68,-12,-29,48,23,-12]
    if clip==FRONT:
     keys={0:hold,
   3:[-.016,.794,-.013,-13,-22,9,0,42,-54,-8,12,0,6,17, -78,-53,-19,-6,34,18,-9],
   6:[-.037,.802,-.037,-18,-33,3,-4,34,-48,-10,12,2,7,16, -61,-12,-17,51,18,12,-8],
   8:[-.030,.818,-.037,-15,-29,-4,-5,48,-49,-2,12,2,8,16, -54,18,-17,80,11,6,-7],
   9:[-.016,.814,-.023,-9,-20,-2,-4,61,-49,6,9,2,7,16, -45,23,-14,81,10,8,-9],
   10:[-.006,.800,-.003,-3,-9,3,-3,78,-48,14,7,4,6,16, -34,14,-6,64,12,15,-9],
   12:[.025,.756,.043,9,16,18,3,113,-45,39,-4,7,2,15, -24,-35,9,-8,16,31,-9],
   14:[.039,.730,.056,15,27,25,6,129,-41,57,-8,10,2,16, -16,-61,25,-44,17,31,-10],
   16:[.040,.733,.055,15,27,24,6,127,-42,54,-9,10,2,16, -13,-63,30,-45,20,30,-10],
   19:[.025,.764,.036,7,13,17,3,114,-45,39,-6,7,1,17, -32,-59,21,-31,23,26,-10],
   22:[.005,.801,.011,-5,-9,9,1,90,-61,20,-5,4,-3,17, -54,-64,-4,-19,36,22,-11],
   25:hold}
    else:
     keys={0:hold,
   2:[.025,.792,-.006,-10,-18,14,1,65,-63,6,3,2,2,20, -91,-59,-28,-14,43,21,-11],
   5:[.059,.769,.058,0,-23,21,0,37,-41,-7,8,0,4,20, -112,-44,-33,6,39,18,-9],
   7:[.020,.783,.159,9,-26,15,-3,43,-46,-6,9,0,5,20, -99,-24,-38,30,31,12,-7],
   9:[-.034,.756,.255,12,-20,10,-5,66,-54,10,4,3,4,20, -75,-7,-30,52,32,10,-8],
   10:[-.055,.742,.300,14,-9,11,-4,85,-54,19,0,4,2,17, -64,-6,-26,50,37,13,-9],
   12:[-.077,.714,.381,18,24,21,5,128,-43,56,-7,9,3,16, -18,-32,22,-3,46,28,-14],
   14:[-.086,.713,.413,16,36,25,7,147,-41,71,-10,11,3,17, 20,-47,59,-30,59,29,-16],
   16:[-.086,.743,.434,8,33,21,6,147,-44,68,-9,10,3,17, 22,-51,63,-31,61,28,-16],
   19:[-.064,.773,.464,-3,16,15,3,117,-50,40,-7,7,1,17, -5,-55,41,-22,52,24,-13],
   22:[-.018,.787,.488,-10,-7,11,1,94,-62,24,-6,5,-3,18, -41,-60,7,-15,44,22,-10],
   27:[*hold[:2],.5,*hold[3:]]}
    # fmt: on
    return PchipInterpolator(list(keys), list(keys.values()))(t)


def support(clip, t, s):
    start, end = (2, 9) if s < 0 else (14, 22)
    a = float(np.clip((t - start) / (end - start), 0, 1)) if clip == DASH else 0.0
    phase = a * a * (3 - 2 * a)
    loft = np.sin(np.pi * a) ** 2
    offset = 0.50 * phase
    ankle = np.array(
        [s * (0.159 - 0.018 * loft), 0.14315 + 0.084 * loft, 0.106 * s - 0.023 + offset]
    )
    shoe = rot(8 if s == 1 else -27 + 16 * loft, 13 * loft * np.cos(np.pi * a))
    return ankle, shoe, a in (0.0, 1.0)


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
        hip, q, report, props = zip(
            *(frame(row, t, clip) for t, row in zip(grid, plan(clip, grid)))
        )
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
        np.savez(
            out / (clip + "_support.npz"),
            time=times,
            hip_delta=hip - hip[0],
            **{
                side + "_ankle": np.array([support(clip, t, s)[0] for t in grid])
                for side, s in [("Left", 1), ("Right", -1)]
            },
            **{
                side + "_plant": np.array([support(clip, t, s)[2] for t in grid])
                for side, s in [("Left", 1), ("Right", -1)]
            },
        )
        if clip in (FRONT, DASH):
            edge = channels["origin"] + channels["rotation"] @ EDGE
            static["impact"] = edge[48]
            velocity = unit(edge[49] - edge[47])
            normal = channels["rotation"][48] @ NORMAL
            ranges.update(
                impact=edge[48].tolist(),
                edge_speed_direction=velocity.tolist(),
                angle=degrees(velocity, normal),
            )
            for i in range(24, 72, 4):
                print(
                    i // 4,
                    np.round(edge[i], 2),
                    np.round(channels["origin"][i], 2),
                    np.round(channels["left_origin"][i], 2),
                    round(report[i]["Right_twist"], 1),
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
