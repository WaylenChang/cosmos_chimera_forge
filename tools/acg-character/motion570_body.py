"""Four independent 428 guard curves. Only the left shield is required."""

import hashlib
import json
import numpy as np
from scipy.spatial.transform import Rotation as R
from scipy.interpolate import PchipInterpolator
from motion431_legs import profile
from motion433_guard import rot, unit, bend, axis, degrees
from motion561_study import B, H, C, G, S
from motion429_rig import require
from motion570_prop import h, OUT, SRC, spec, read, relaxed


def continuous(a):
    q = np.array(a)
    sign = np.cumprod(np.r_[1, np.where((q[1:] * q[:-1]).sum(axis=1) < 0, -1, 1)])
    return (q * sign[:, None]).astype("<f4")


def evidence():
    d = json.loads((OUT.parent / "motion561/landmarks.json").read_bytes())
    require(d["actor_sha256"] == h.MODEL, "Wrong skeleton")
    result = {}
    for clip in (B, H, C, G):
        r = d["events"][clip][S]
        c = r["contract"]
        require(
            c["hand"] == "off_shield"
            and set(c["active_sockets"])
            == {"Socket_HandL_Prop", "Socket_HandR_Prop", "Socket_Hands_Armor"},
            "Grip",
        )
        require(
            c["events"]
            == (
                [{"name": "ev_spawn_fx", "frame": 2, "time_ms": 67}]
                if clip == H
                else []
            ),
            "FX",
        )
        a = {p["frame"]: p for p in r["observations"]}
        if clip == B:
            require(
                a[23]["points"]["shield_center"][1] < a[23]["points"]["right_wrist"][1]
                and a[85]["phase"] == "rest",
                "Front raise and release",
            )
        if clip == C:
            k = a[14]["points"]
            require(
                k["shield_center"][1]
                < k["waist"][1]
                < k["near_knee"][1]
                < k["near_ankle"][1]
                and k["far_ankle"][1] < k["near_ankle"][1],
                "Staggered low stance",
            )
        if clip == H:
            require(
                a[220]["phase"] == "impact" and a[221]["phase"] == "recoil",
                "Absorb impact",
            )
        if clip == G:
            require(
                a[6603]["phase"] == "brace"
                and a[6607]["phase"] == "contact"
                and a[6623]["phase"] == "open"
                and a[6623]["points"]["left_shield"][0]
                > a[6623]["points"]["chest_lock"][0] + 20,
                "Retained open shield",
            )
        result[clip] = c
    return result


def plan(clip, t):
    # XYZ pelvis, pelvic yaw, chest yaw/pitch/bank. Each arm uses two world
    # bearings and elevations, forearm roll, wrist pitch and lateral offset.
    # fmt: off
    neutral=[-.007,.820,-.008,-11,-16,6,1, 78,-68,17,-23,9,-8,16, -85,-65,-17,-32,14,28,-3]
    cover=[.014,.780,.019,-15,-30,12,-3, 30,-34,-23,12,-6,6,19, -98,-61,-19,-32,14,28,-4]
    if clip==B:
        keys={
            0:neutral,
            3:[-.017,.802,-.022,-10,-14,8,0, 74,-62,11,-12,7,-5,14, -85,-62,-15,-31,12,28,-2],
            6:[.002,.781,-.006,-14,-24,11,-2, 46,-46,-12,7,-3,2,17, -94,-60,-17,-31,12,29,-4],
            9:[.018,.774,.021,-16,-32,13,-4, 28,-32,-25,14,-8,6,20, -102,-60,-22,-33,16,28,-5],
            12:cover,
            17:[.017,.783,.017,-16,-31,11,-3, 31,-35,-24,12,-6,6,20, -99,-60,-18,-31,13,27,-4],
            20:cover,
            23:[.008,.789,.009,-14,-24,9,-2, 44,-48,-10,8,-1,3,16, -92,-62,-17,-30,13,28,-4],
            26:[-.004,.811,-.004,-12,-18,7,1, 67,-64,10,-15,8,-6,15, -86,-65,-17,-31,14,28,-3],
            29:neutral}
    elif clip==H:
        keys={
            0:cover,
            2:[.024,.772,.032,-17,-34,15,-5, 26,-31,-24,11,-7,5,20, -102,-59,-22,-33,16,29,-4],
            4:[-.011,.738,-.031,-12,-22,10,-1, 48,-41,-27,18,-10,5,20, -90,-54,-20,-28,12,28,-4],
            6:[-.026,.729,-.051,-10,-19,8,1, 55,-45,-29,19,-12,6,22, -84,-50,-18,-23,10,28,-3],
            9:[-.016,.746,-.033,-11,-22,10,0, 48,-41,-27,16,-10,6,21, -88,-54,-18,-25,13,27,-4],
            12:[.006,.771,.010,-14,-28,12,-2, 33,-36,-23,13,-7,6,19, -96,-59,-19,-31,14,28,-4],
            15:cover}
    elif clip==C:
        low=[.020,.681,-.041,-19,-23,20,-4, 61,-53,-14,-2,3,-5,15, -87,-49,-28,-15,12,25,-4]
        keys={
            0:low,
            3:[.025,.654,-.050,-20,-28,22,-5, 49,-43,-23,9,-4,1,20, -92,-43,-24,-9,9,24,-5],
            7:[.051,.613,-.031,-24,-38,24,-8, 26,-25,-27,17,-10,7,21, -102,-33,-11,0,4,25,-8],
            11:[.055,.604,-.024,-24,-40,25,-8, 24,-24,-28,18,-10,8,22, -99,-32,-7,1,2,25,-8],
            16:[.047,.613,-.031,-23,-37,23,-7, 27,-25,-26,17,-9,7,21, -101,-34,-10,1,3,25,-8],
            20:[.042,.618,-.035,-22,-36,23,-7, 29,-26,-26,16,-9,7,21, -97,-35,-12,-1,4,25,-8],
            23:[.029,.643,-.048,-20,-30,22,-6, 43,-38,-22,11,-6,3,18, -93,-42,-21,-8,8,25,-6],
            27:low}
    elif clip==G:
        keys={
            0:cover,
            4:[.016,.773,.024,-16,-33,14,-4, 26,-32,-24,11,-8,6,20, -101,-59,-22,-31,15,29,-5],
            6:[.021,.762,.036,-17,-34,15,-5, 24,-30,-25,10,-8,6,20, -103,-57,-26,-29,17,28,-4],
            8:[-.015,.750,-.034,-11,-20,4,0, 46,-34,-12,16,-4,5,20, -99,-48,-34,-15,13,24,-5],
            11:[-.037,.772,-.095,-4,-4,-12,5, 73,-15,24,19,-7,4,19, -99,-17,-44,16,3,16,-4],
            14:[-.046,.764,-.163,4,9,-16,8, 94,-6,52,16,-9,1,17, -96,3,-50,30,-8,12,-4],
            17:[-.064,.741,-.184,7,16,-11,7, 102,-12,59,6,-6,-4,17, -90,-3,-53,24,-6,14,-4],
            20:[-.066,.712,-.173,6,14,-1,4, 102,-28,56,-8,4,-8,16, -84,-18,-50,9,0,18,-4],
            24:[-.056,.686,-.142,3,6,16,0, 96,-52,47,-24,9,-7,14, -82,-40,-39,-17,10,24,-3],
            27:[-.035,.685,-.109,-2,-1,20,-2, 88,-61,39,-31,12,-8,15, -80,-55,-31,-29,14,29,-3],
            31:[.008,.714,-.064,-7,-10,18,-3, 71,-57,21,-19,9,-6,18, -83,-60,-21,-30,16,29,-4],
            35:[.038,.740,-.038,-12,-21,15,-5, 48,-47,-7,1,-1,1,18, -90,-58,-18,-29,15,27,-4],
            39:[.024,.767,.008,-14,-28,13,-4, 33,-37,-20,10,-6,5,19, -96,-60,-19,-31,14,28,-4],
            44:cover}
    else:
        raise ValueError(clip)
    # fmt: on
    return PchipInterpolator(list(keys), list(keys.values()))(t)


def support(clip, t, s):
    ankle = np.array([s * 0.165, 0.14315, 0.104 * s - 0.019])
    shoe = rot(9 if s > 0 else -21)
    plant = True
    if clip == C:
        ankle = np.array([s * 0.186, 0.14315, 0.166 * s - 0.035])
        shoe = rot(17 if s > 0 else -34)
    if clip == G and s < 0:
        a = np.clip((t - 7) / 7, 0, 1)
        b = np.clip((t - 29) / 9, 0, 1)
        shift = a * a * (3 - 2 * a) - b * b * (3 - 2 * b)
        rise = np.sin(np.pi * (a + b)) ** 2
        ankle += np.array([-0.024 * shift, 0.061 * rise, -0.218 * shift])
        shoe = rot(-21 - 9 * shift, 9 * rise * np.cos(np.pi * (a + b)))
        plant = bool(t <= 7 or 14 <= t <= 29 or t >= 38)
    return ankle, shoe, plant


def solve(doc, arr, shield_only=False):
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
    if shield_only:
        frame0, ctr, _, mount = hands["Right"]
        hands["Right"] = (frame0, ctr, relaxed(inv), mount)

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
            if shield_only and s < 0:
                push, yaw = push * 0.19, yaw * 0.5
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

    out = OUT / ("shield_only" if shield_only else "body")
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
        if shield_only:
            del channels["origin"], channels["rotation"], static["mount"]
        if clip == H:
            idx = contract["events"][0]["frame"] * 4
            static["impact"] = channels["left_origin"][idx] + channels["left_rotation"][
                idx
            ] @ np.array([0.0, 0.0, 0.175])
            ranges.update(
                event="ev_spawn_fx", frame=idx / 4, impact=static["impact"].tolist()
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
    solve(doc, arr, True)
