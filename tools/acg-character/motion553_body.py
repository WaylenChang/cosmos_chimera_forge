"""Active cover thrusts from 553 observations, fitted to the 428 rest skeleton."""

import hashlib
import json
import numpy as np
from scipy.spatial.transform import Rotation as R
from scipy.interpolate import PchipInterpolator
from motion431_legs import profile
from motion433_guard import rot, unit, bend, axis, degrees
from motion553_study import FRONT, DASH
from motion429_rig import require
from motion553_prop import h, OUT, SRC, TIP, FORWARD, spec, read


def continuous(a):
    q = np.array(a)
    sign = np.cumprod(np.r_[1, np.where((q[1:] * q[:-1]).sum(axis=1) < 0, -1, 1)])
    return (q * sign[:, None]).astype("<f4")


def evidence():
    d = json.loads((OUT / "landmarks.json").read_bytes())
    obs = {
        clip: {z["frame"]: z["points"] for z in row["samples"]}
        for clip, row in d["events"].items()
    }
    for clip, count, event, start, peak, back in [
        (FRONT, 24, 10, 239, 247, 250),
        (DASH, 26, 11, 354, 360, 366),
    ]:
        a = obs[clip]
        require(
            a[start]["right_wrist"][1] > a[peak]["right_wrist"][1] + 40
            and a[back]["right_wrist"][1] > a[peak]["right_wrist"][1],
            "Thrust and return",
        )
        require(
            all(k["shield_upper"][1] < k["head"][1] for k in a.values()),
            "Guard lowered or behind",
        )
        require(a[peak]["right_wrist"][0] > a[peak]["shield_upper"][0], "Thrust side")
        c = d["catalog"][clip]
        require(
            c["frames"] == count
            and c["events"][0]["frame"] == event
            and c["root_motion"] == (clip == DASH),
            "Action contract",
        )
    require(obs[DASH][345]["head"][1] > obs[DASH][354]["head"][1] + 24, "Closing phase")
    require(
        d["actor_sha256"] == h.MODEL and set(d["catalog"]) == {FRONT, DASH}, "Roster"
    )
    return d["catalog"]


def plan(clip, t):
    # XYZ pelvis, pelvic yaw, chest yaw/pitch/bank. Each arm uses two world
    # bearings and elevations, forearm roll, wrist pitch and lateral offset.
    # fmt: off
    ready=[.016,.788,0,-17,-26,11,-3, 24,-40,-24,12,-6,5,20, -77,-56,-13,-29,8,30,-4]
    if clip==FRONT:
     keys={
  0:ready,
  3:[.026,.772,-.009,-18,-28,13,-4, 23,-38,-25,14,-6,6,21, -87,-53,-9,-28,6,32,-4],
  6:[.028,.753,-.025,-19,-33,16,-6, 21,-39,-26,13,-8,6,21, -108,-45,3,-20,4,34,-6],
  8:[.006,.746,.004,-14,-21,16,-4, 16,-39,-21,11,-7,5,19, -78,-54,8,-27,1,35,-5],
  9:[-.004,.747,.021,-11,-10,15,-3, 11,-37,-17,10,-5,5,16, -59,-51,9,-29,0,36,-4],
  10:[-.013,.756,.043,-8,0,13,-2, 8,-36,-14,11,-4,6,13, -45,-43,9,-28,0,37,-4],
  11:[-.018,.762,.061,-6,8,12,-2, 6,-35,-11,12,-3,6,11, -39,-37,9,-27,0,38,-4],
  12:[-.019,.765,.069,-5,10,11,-2, 6,-35,-10,12,-4,6,10, -38,-34,8,-26,1,38,-3],
  14:[-.014,.766,.057,-8,1,12,-3, 12,-37,-15,11,-4,5,13, -58,-43,4,-23,5,35,-4],
  17:[.004,.758,.017,-13,-20,14,-4, 21,-39,-21,11,-6,5,19, -86,-51,-2,-24,9,32,-6],
  20:[.013,.778,-.003,-17,-27,12,-3, 25,-40,-24,12,-6,5,21, -82,-56,-11,-28,9,31,-5],
  23:ready}
    else:
     keys={
  0:ready,
  3:[.045,.766,-.008,-14,-28,14,-4, 22,-41,-29,13,-6,6,22, -79,-55,-9,-28,6,31,-5],
  5:[.057,.750,.035,-5,-24,16,-5, 15,-42,-28,15,-7,6,22, -93,-49,-3,-23,6,33,-6],
  7:[.035,.739,.100,5,-20,19,-6, 13,-44,-23,15,-8,7,20, -106,-44,6,-21,4,34,-6],
  9:[-.003,.732,.190,10,-11,19,-5, 10,-41,-18,12,-6,4,18, -72,-52,9,-27,2,34,-5],
  10:[-.028,.733,.239,12,1,18,-4, 8,-38,-13,10,-6,4,14, -51,-50,11,-27,0,35,-4],
  11:[-.047,.743,.287,13,10,16,-3, 7,-35,-10,10,-5,5,11, -36,-41,11,-26,0,36,-4],
  12:[-.060,.754,.328,12,15,14,-3, 9,-34,-8,11,-5,6,9, -29,-33,11,-25,0,37,-4],
  13:[-.066,.759,.352,11,16,13,-3, 11,-34,-9,11,-6,6,9, -28,-31,10,-24,1,37,-4],
  15:[-.058,.755,.367,6,1,15,-4, 16,-37,-14,11,-7,5,14, -53,-40,6,-25,5,34,-5],
  18:[-.039,.758,.378,-8,-22,15,-4, 22,-40,-20,12,-7,5,18, -83,-48,-1,-26,10,33,-5],
  22:[.008,.779,.401,-16,-27,12,-3, 23,-41,-22,12,-6,5,20, -80,-54,-10,-29,10,31,-4],
  25:[*ready[:2],.40,*ready[3:]]}
    # fmt: on
    curves = PchipInterpolator(list(keys), list(keys.values()))(t)
    # Displace the shield laterally by bending the elbow before the hilt passes.
    curves[:, 7] += 14
    curves[:, 9] += 11
    curves[:, 13] -= 11
    phase = np.clip(np.minimum(t / 6, (list(keys)[-1] - t) / 6), 0, 1)
    blend = phase * phase * (3 - 2 * phase)
    curves[:, 14] -= 5 * blend
    curves[:, 16] -= (6 if clip == DASH else 3) * blend
    return curves


def support(clip, t, s):
    start, end = (2, 9) if s < 0 else (13, 22)
    a = float(np.clip((t - start) / (end - start), 0, 1)) if clip == DASH else 0.0
    phase = a * a * (3 - 2 * a)
    loft = np.sin(np.pi * a) ** 2
    ankle = np.array(
        [
            s * (0.173 - 0.019 * loft),
            0.14315 + 0.067 * loft,
            0.107 * s - 0.014 + 0.40 * phase,
        ]
    )
    shoe = rot(12 if s == 1 else -22 + 11 * loft, 10 * loft * np.cos(np.pi * a))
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
        event = contract["events"][0]["frame"] * 4
        if event:
            edge = channels["origin"] + channels["rotation"] @ TIP
            static["impact"] = edge[event]
            velocity = unit(edge[event + 1] - edge[event - 1])
            normal = channels["rotation"][event] @ FORWARD
            ranges.update(
                impact=edge[event].tolist(),
                edge_speed_direction=velocity.tolist(),
                angle=degrees(velocity, normal),
            )
            for i in range(event - 8, event + 9, 4):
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
