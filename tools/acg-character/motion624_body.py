"""Two-turn sling cast on the 428 bind and action clock."""

from hashlib import sha256
import json
import numpy as np
from scipy.spatial.transform import Rotation as R
from scipy.interpolate import PchipInterpolator
from motion431_legs import profile
from motion433_guard import rot, unit, bend, axis, degrees
from motion429_rig import require
from motion624_study import OUT, SRC, h, read, CLIP
from motion624_prop import spec, right
from motion590_prop import shape
from motion570_body import continuous


def evidence():
    data = json.loads((OUT / "landmarks.json").read_bytes())
    require(
        data["actor"] == h.MODEL and len(data["whirl_531"]["observations"]) == 8,
        "Source",
    )
    p = {r["frame"]: r["points"] for r in data["release"]["observations"]}
    require(
        p[3908]["right_wrist"][1] < p[3908]["head"][1]
        and p[3900]["right_wrist"][1] > p[3900]["head"][1],
        "Overhead",
    )
    return {CLIP: data["catalog"]["dual_wield"]}


def support(clip, t, s):
    return np.array([s * 0.15, 0.14315, s * 0.119]), rot(s * 16), True


def ease(t, a, b):
    u = np.clip((t - a) / (b - a), 0, 1)
    return u * u * (3 - 2 * u)


def plan(clip, t):
    # Hips, chest turn / pitch, off arm and right retention arm.
    # fmt: off
    keys={
     0:[-.026,.786,-.038,-15,-32,7, 6, 33,-35,-6,4,-12,5,1, -92,47,-3,62,0,26,2,.53],
     6:[-.038,.771,-.046,-19,-37,8, 8, 21,-27,-12,5,-17,4,0, -87,50,-6,61,1,28,2,.51],
    11:[-.024,.785,-.033,-16,-30,6, 7, 28,-29,-8,7,-11,4,1, -83,53,4,59,0,28,1,.48],
    16:[-.039,.772,-.051,-20,-39,10,9, 19,-21,-10,8,-13,7,1,-94,52,-8,64,2,27,1,.45],
    19:[-.018,.781,-.02,-9,-25,10,10, 28,-22,-4,5,-19,7,2,-103,56,-7,62,2,25,1,.46],
    21:[.001,.793,.012,2,-4,12,9,51,-32,0,-6,-22,5,0,-87,53,1,56,9,24,3,.56],
    22:[.017,.786,.043,11,17,15,7,72,-39,10,-13,-22,2,-2,-59,46,9,47,15,22,2,.62],
    24:[.042,.756,.099,23,45,22,1,106,-52,32,-17,-8,3,-4,-9,6,34,22,26,19,-1,.73],
    26:[.05,.745,.108,27,52,23,-5,115,-58,38,-19,-4,8,-3,33,-29,63,-6,35,15,0,.77],
    29:[.026,.778,.048,12,27,14,-3,92,-60,22,-21,-3,8,1,4,-53,41,-14,26,9,1,.67]}
    # fmt: on
    values = PchipInterpolator(list(keys), list(keys.values()))(t)
    phase = t * 4 * np.pi / 22
    values[:, 14:19] += (1 - ease(t, 18, 21))[:, None] * np.array(
        [
            4 * np.sin(phase),
            3 * np.sin(phase),
            6 * np.cos(phase),
            5 * np.cos(phase),
            5 * np.sin(phase),
        ]
    ).T
    values[:, 18] -= 42 * (1 - ease(t, 21, 27))
    values[:, 6] += 3 * (1 - ease(t, 20, 23))
    return values


def mechanics(channels, grid):
    # Two full turns at the hook, then the free tail separates and the retained end decelerates.
    handle = channels["origin"] + 0.088 * channels["rotation"][:, :, 1]
    elapsed = np.maximum(0, (grid - 22) / 30)
    turn = 4 * np.pi * np.minimum(grid, 22) / 22 - 0.364
    turn += np.deg2rad(125) * (1 - np.exp(-elapsed * 7.85))
    pitch = np.deg2rad(4 + 5 * np.sin(2 * turn + 0.668)) - elapsed**2 * 7.2
    radial = np.array(
        [-np.cos(turn) * np.cos(pitch), np.sin(pitch), np.sin(turn) * np.cos(pitch)]
    ).T
    tang = np.array([np.sin(turn), np.zeros_like(turn), np.cos(turn)]).T
    up = np.cross(radial, tang)
    pouch = handle + 0.398 * radial
    frame = np.stack([tang, up, radial], axis=2)
    frame = (
        frame
        @ R.from_euler(
            "Y", -87 * ease(grid, 21.05, 22.46)[:, None], degrees=True
        ).as_matrix()
    )

    a = pouch - 0.028 * up
    b = pouch + 0.028 * up
    release = 88
    vel = (handle[89] - handle[87]) * 60 + 0.398 * 4 * np.pi * 30 / 22 * (
        tang[88] * np.cos(pitch[88]) + up[88] * np.deg2rad(10)
    )
    stone = pouch.copy()
    stone[release:] = (
        pouch[88]
        + elapsed[release:, None] * vel
        + np.array([0, -4.905, 0]) * elapsed[release:, None] ** 2
    )
    u = np.linspace(0, 1, 9)[None, :, None]
    cord_a = handle[:, None, :] * (1 - u) + a[:, None, :] * u
    # Release end of B starts at the catch. A progressive hinge motion unfurls the free tip.
    free = np.empty_like(cord_a)
    free[:, 8] = b
    L = np.sqrt(0.398**2 + 0.028**2)
    for i in range(7, -1, -1):
        alpha = 3.47 * (1 - np.exp(-elapsed * 6.5)) * (1.07 - 0.022 * i) - np.arctan2(
            0.028, 0.398
        )
        free[:, i] = free[:, i + 1] + L / 8 * (
            -radial * np.cos(alpha[:, None]) + up * np.sin(alpha[:, None])
        )
    require(np.max(abs(free[:89, 0] - handle[:89])) < 1e-7, "Release cord")
    channels.update(
        cord_a=cord_a,
        cord_b=free,
        pouch_origin=pouch,
        pouch_rotation=frame,
        left_origin=stone,
        left_rotation=np.tile(np.eye(3), (len(grid), 1, 1)),
    )
    dt = (vel[1] + np.sqrt(vel[1] ** 2 + 2 * 9.81 * (stone[88, 1] - 0.20))) / 9.81
    target = stone[88] + dt * vel + np.array([0, -4.905, 0]) * dt**2
    print("Launch", stone[88], vel, target)
    return dict(impact=stone[release], velocity=vel, target=target)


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
            lift = np.clip((el + 64) * 0.20, 0, 26)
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
        q.update(right(inv, ease(t, 20.75, 22.5)))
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
    static.update(mechanics(channels, grid))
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
