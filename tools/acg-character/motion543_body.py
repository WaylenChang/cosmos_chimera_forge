"""Sword lunge, guard and measured breathing stance. Fresh full-body curves on bind geometry."""

import hashlib
import json
import numpy as np
from scipy.spatial.transform import Rotation as R
from scipy.interpolate import PchipInterpolator
from motion431_legs import profile
from motion433_guard import rot, unit, bend, axis, degrees
from motion543_study import IDLE, DASH, BLOCK
from motion429_rig import require
from motion543_prop import h, OUT, SRC, TIP, FORWARD, spec, read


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
    a = obs[IDLE]
    require(
        a[153]["sword_end"][1] < a[153]["shield"][1]
        and a[153]["left_ankle"][0] < a[153]["right_ankle"][0],
        "Idle stance",
    )
    a = obs[DASH]
    require(
        a[164]["target"][0] > a[164]["head"][0]
        and a[191]["target"][0] < a[191]["head"][0]
        and a[191]["shield"][1] > a[185]["shield"][1] + 30,
        "Camera swing and shield drop",
    )
    a = obs[BLOCK]
    require(
        a[19]["sword_end"][1] < a[19]["right_wrist"][1]
        and a[27]["sword_end"][1] > a[27]["right_wrist"][1] > a[27]["shield"][1]
        and a[29]["target"][1] < a[23]["target"][1],
        "Deflection",
    )
    require(
        d["actor_sha256"] == h.MODEL and set(d["catalog"]) == {IDLE, DASH, BLOCK},
        "Roster",
    )
    for name, count in [(IDLE, 60), (DASH, 26), (BLOCK, 28)]:
        c = d["catalog"][name]
        require(
            c["frames"] == count
            and ([e["frame"] for e in c["events"]] == ([11] if name == DASH else []))
            and c["root_motion"] == (name == DASH),
            "Action contract",
        )
    return d["catalog"]


def plan(clip, t):
    # XYZ pelvis, pelvic yaw, chest yaw/pitch/bank; per arm, upper and lower
    # world bearing/elevation, forearm roll, wrist pitch and lateral offset.
    # fmt: off
    ready=[.011,.818,.0,-12,-21,7,2,68,-64,8,-6,3,-5,18, -61,-62,-8,-14,4,30,-4]
    if clip==IDLE:
     a=2*np.pi*t[:,None]/59
     return ready+(1-np.cos(a))*np.array([.003,.003,-.001,.5,.9,-.7,-.4,-1,.6,-1,.9,-.7,.2,.2, -1.2,.6,.9,.9,.6,-.45,.1])+np.sin(a)*np.array([.003,0,.003,.3,.25,.25,.3,-1,-.5,-.4,-.5,.25,-.5,-.15, 1,.2,.65,.3,.8,-.3,-.25])
    if clip==BLOCK:
     keys={
  0:ready,
  4:[-.011,.800,-.018,-14,-12,9,0, 63,-59,0,9,-9,0,16, -54,-55,-6,-6,3,27,-2],
  8:[.016,.769,-.006,-18,-25,12,0, 43,-44,-22,12,-4,3,16, -73,-55,-18,-22,24,27,-8],
  11:[.032,.767,.017,-20,-37,12,-3, 21,-31,-23,10,-6,3,19, -102,-67,-36,-56,24,35,-7],
  14:[.020,.754,-.002,-17,-30,14,-4, 32,-36,-24,13,-9,4,20, -101,-71,-36,-60,24,35,-5],
  18:[.011,.770,.002,-16,-29,14,-3, 34,-36,-22,13,-7,6,20, -98,-70,-34,-59,23,35,-5],
  22:[.004,.799,-.005,-14,-24,10,0, 55,-49,-12,6,-3,1,18, -78,-61,-17,-33,24,30,-6],
  27:ready}
    if clip==DASH:
     keys={
  0:ready,
  3:[.035,.789,-.014,-12,-26,10,1, 54,-54,-7,2,2,4,17, -86,-52,-9,-14,11,30,-4],
  6:[.039,.752,.060,4,-24,16,-2, 32,-45,-17,8,-3,4,17, -111,-41,3,-7,12,32,-7],
  8:[.018,.749,.139,11,-9,18,-5, 53,-43,-6,3,1,3,19, -82,-53,5,-17,8,33,-6],
  9:[-.004,.750,.190,15,6,17,-6, 77,-47,15,-3,6,-1,17, -55,-54,5,-24,2,34,-5],
  10:[-.023,.754,.240,16,19,16,-6, 101,-50,34,-11,8,-6,19, -33,-48,4,-25,0,35,-4],
  11:[-.039,.764,.290,16,31,14,-5, 127,-54,54,-16,5,-6,20, -19,-40,4,-24,0,36,-3],
  12:[-.052,.776,.332,16,36,12,-4, 140,-54,61,-18,5,-6,20, -14,-34,4,-23,0,37,-3],
  14:[-.063,.777,.365,13,31,12,-4, 146,-58,68,-21,9,-7,19, -22,-30,3,-17,3,34,-5],
  17:[-.054,.777,.399,0,8,12,-1, 125,-61,46,-18,10,-8,18, -64,-45,-4,-10,9,29,-6],
  21:[-.008,.794,.430,-10,-15,9,1, 82,-66,17,-12,4,-6,17, -70,-60,-10,-17,8,31,-4],
  25:[*ready[:2],.44,*ready[3:]]}
    # fmt: on
    return PchipInterpolator(list(keys), list(keys.values()))(t)


def support(clip, t, s):
    start, end = (2, 9) if s < 0 else (13, 22)
    a = float(np.clip((t - start) / (end - start), 0, 1)) if clip == DASH else 0.0
    phase = a * a * (3 - 2 * a)
    loft = np.sin(np.pi * a) ** 2
    ankle = np.array(
        [
            s * (0.157 - 0.013 * loft),
            0.14315 + 0.071 * loft,
            0.096 * s - 0.020 + 0.44 * phase,
        ]
    )
    shoe = rot(10 if s == 1 else -19 + 10 * loft, 12 * loft * np.cos(np.pi * a))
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
        if clip == DASH:
            edge = channels["origin"] + channels["rotation"] @ TIP
            static["impact"] = edge[44]
            velocity = unit(edge[45] - edge[43])
            normal = channels["rotation"][44] @ FORWARD
            ranges.update(
                impact=edge[44].tolist(),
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
