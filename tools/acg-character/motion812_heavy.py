"""812 heavy weapon keys. Retain the mounted 811 rig, event clocks and mesh lengths."""

from motion810_grips import pose, tool
from motion809_heavy import h, arms, fit, floor, point
from motion810_travel import lower_elbows
from motion797_travel import quat, matrix, tr, mv, rot, step
from motion809_support import unit, swing
from motion797_floor import fk
from motion810_heavy import wrist
from scipy.spatial.transform import Rotation as R
from scipy.ndimage import gaussian_filter1d
import json
import numpy as np

ROOT = h.FITTING / "motion811"
OUT = h.ROOT.parent / "motion812/heavy"


def load():
    pins = json.loads((ROOT / "811.json").read_bytes())["inputs"]
    for key, sha in [("studio.js", "7d6ec5ee"), (h.m.MODEL, "1539d3a3")]:
        assert h.m.digest(ROOT / key) == pins[key] and pins[key].startswith(sha)
    js = (ROOT / "studio.js").read_text("utf8")
    _, doc, a = h.m.read(ROOT / h.m.MODEL)
    h.b = h.source.b = h.profile(doc, a)
    h.clips = {c["name"]: c for c in doc["animations"]}
    h.menu = json.JSONDecoder().raw_decode(js.split("const combat794=")[1])[0]
    h.kit = {
        tag: h.group(js, tag)[2]
        for tag in {g["camera"] for g in h.menu.values() if g["family"] == "heavy"}
    }
    legacy = {
        "chr_wpn_axe_hammer_2h_idle": (582, "axe_hammer_2h", 0),
        "chr_wpn_sword_2h_idle": (601, "sword_2h", 0),
        "chr_wpn_staff_2h_idle": (572, "staff_2h", 0),
        "chr_wpn_sword_2h_block": (499, "sword_2h", 10),
        "chr_wpn_spear_2h_block": (585, "spear_2h", 9),
        "chr_wpn_axe_hammer_2h_block": (585, "axe_2h", 10),
        "chr_atk_scythe_reap": (627, "scythe", 0),
    }
    legacy.update(
        {
            "chr_atk_staff_2h_" + kind: (572, "staff_2h", 0)
            for kind in ["arc", "cone", "line"]
        }
    )
    for k, (tag, stem, anchor) in legacy.items():
        if tag not in h.kit:
            h.kit[tag] = h.group(js, tag)[2]
        g = h.kit[tag]
        h.menu[k] = dict(
            family="heavy",
            label=g.get("labels", {}).get(k, k),
            stem=stem,
            camera=tag,
            mode="block" if anchor else "idle" if k.endswith("_idle") else None,
            adventure=False,
        )
    h.kit[582]["parts"]["hammer"] = h.kit[510]["parts"]["hammer"]
    h.kit[585]["parts"]["spear"] = h.kit[516]["parts"]["spear"]
    found = {}
    for k, g in h.menu.items():
        if g["family"] != "heavy":
            continue
        r = h.row(k)
        if k in legacy:
            r.update(event=legacy[k][2], legacy=True)
        q = pose(doc, a, h.clips[k])
        t = h.kit[g["camera"]]["tracks"][k]
        tool(q, t)
        r.update(frames=round(q["time"][-1] * 30), file=k + ".npz")
        found[k] = r, q
    return found


def chest(q):
    f = fk(q, h.b)
    return 0.4 * f["Chest"][1] + 0.6 * f["Neck"][1], f["UpperChest"][0] @ h.b[
        "UpperChest"
    ][:3, :3].T


def midpoint(v):
    return float((v[:, 1].max() + v[:, 1].min()) / 2)


def grip_targets(held, v):
    # Physical handle stations in metres. Leave the hammer ferrule,
    # flag hem and sword guard outside the gripping fingers.
    if held in ("sword", "blade"):
        return {"Left": -0.052, "Right": 0.052}
    centre = midpoint(v)
    if held == "banner":
        centre -= 0.103
    if held in ("hammer", "axe"):
        centre -= 0.040
    radius = {
        "hammer": 0.147,
        "axe": 0.147,
        "staff": 0.119,
        "spear": 0.119,
        "banner": 0.119,
        "scythe": 0.119,
    }[held]
    return {"Left": centre - radius, "Right": centre + radius}


def lean_forward(q):
    # Undo the coronal bend around the spine root. Retain sagittal lean,
    # the shoulder counterturn, both planted feet and the gaze in world space.
    p = fk(q, h.b)
    link = p["Neck"][1] - p["Spine"][1]
    target = p["Neck"][1] - q["hip"]
    target[:, 0] = 0
    u = unit(target)
    d = p["Spine"][1] - q["hip"]
    proj = (d * u).sum(1)
    goal = u * (proj + np.sqrt(proj**2 + (link**2 - d**2).sum(1)))[:, None] - d
    change = swing(link, goal)
    h.transform(q, h.b, change)
    q["Neck"] = quat(tr(change @ p["UpperChest"][0]) @ p["Neck"][0])


def equip(r, q, v):
    k = r["clip"]
    held = r["held"]
    moving = k.endswith(("_run", "_walk"))
    if moving:
        lean_forward(q)
    target = grip_targets(held, v)
    old = q["rotation"]
    wrist_offset = {s: wrist(q, s) for s in h.SIDES}
    slide = {s: target[s] - wrist_offset[s][:, 1] for s in h.SIDES}
    pivot = sum(arms(q)[s][-1] for s in h.SIDES) * 0.5
    lever = sum(wrist_offset.values()) * 0.5
    lever[:, 1] = sum(target.values()) * 0.5
    M = old
    if moving:
        axis = old[:, :, 1].copy()
        axis[:, 0] = 0
        M = swing(old[:, :, 1], unit(axis)) @ old
        # Trail the long shaft outside the moving thigh.
        pivot[:, 0] = q["hip"][:, 0] - (0.326 if held == "sword" else 0.245)
        pivot[:, 2] += 0.032
    if (k.endswith(("_roll", "_idle")) or k.startswith("chr_hit_")) and held in (
        "spear",
        "banner",
        "scythe",
        "staff",
    ):
        # The added shaft behind the left glove must stay in front of the torso.
        c, frame = chest(q)
        axis = unit(-frame[:, :, 0] + 0.14 * frame[:, :, 1])
        M = swing(old[:, :, 1], axis) @ old
        pivot = c + mv(frame, np.broadcast_to([0.0, -0.075, 0.252], c.shape))
        if held == "banner" and k.endswith("_roll"):
            pivot[:, 1] += 0.072 * (1 - step(pivot[:, 1], 0.32, 0.8))
    if k.endswith("_jump") and held in ("spear", "banner"):
        pivot[:, 0] = q["hip"][:, 0] - 0.25
        pivot[:, 2] += 0.173
    origin = pivot - mv(M, lever)
    info = {}
    if k.startswith("chr_def_") or k.endswith("_block"):
        t = q["time"] * 30
        e = r["event"] or r["frames"] // 2
        hold = r["mode"] == "guard"
        w = step(t, 0, 8 if hold else e - 2) * (
            1 - step(t, r["frames"] - 10 if hold else e + 4, r["frames"])
        )
        shock = step(t, e, e + 3) - step(t, e + 4, e + 10) if not hold else 0 * t
        c, frame = chest(q)
        normal = frame[:, :, 2]
        if held == "sword":
            axis = np.c_[0 * t, 1 + 0 * t, -normal[:, 1] / normal[:, 2]]
            depth = 0.300
        else:
            axis = -frame[:, :, 0] + 0.22 * frame[:, :, 1]
            depth = 0.322 if held == "hammer" else 0.286
        goal = swing(old[:, :, 1], unit(axis)) @ old
        M = h.slerp(old, goal, w)
        high = c + np.c_[0 * t, 0 * t, depth - 0.026 * shock]
        if held == "sword":
            high[:, 1] -= 0.177
        front = high - goal[:, :, 1] * (0 if held == "sword" else midpoint(v))
        origin = h.interpolate(origin, front, w)
    fit(q, M, origin, cap=0.365, slide=slide)
    floor(q, r, v)
    if moving:
        lower_elbows(q, h.b)
        lean = fk(q, h.b)["Neck"][1] - q["hip"]
        info.update(
            lateral_mm=float(1000 * abs(lean[:, 0]).max()),
            mean_pitch=float(np.degrees(np.arctan2(lean[:, 2], lean[:, 1])).mean()),
            shaft_horizontal=float(abs(q["rotation"][:, 0, 1]).max()),
        )
    if k.startswith("chr_def_") or k.endswith("_block"):
        j = e * 4
        center = q["origin"] + midpoint(v) * q["rotation"][:, :, 1] - c
        error = np.abs((normal * q["rotation"][:, :, 1]).sum(1))
        info.update(
            center_mm=(1000 * center[j]).round(2).tolist(),
            max_parallel_error=float(error[w > 0.999999].max()),
            hold_horizontal_mm=float(abs(center[w > 0.999999, 0]).max() * 1000),
        )
    info["station_mm"] = {s: target[s] * 1000 for s in h.SIDES}
    info["station_error_mm"] = float(
        max(np.max(abs(wrist(q, s)[:, 1] - target[s])) for s in h.SIDES) * 1000
    )
    assert info["station_error_mm"] < 0.002
    return info


def plant(q, r):
    from motion809_heavy import set_legs

    k = r["clip"]
    t = q["time"] * 30
    if r["event"] == 35 and (k.endswith("_sweep") or k == "chr_atk_sword_2h_front"):
        # One actual lunge. Keep rear foot rooted from loading to return,
        # let the pelvis move over the base just before committing the lead.
        hip = q["hip"].copy()
        hip[:, 0] += 0.034 * (step(t, 3, 12) - step(t, 13, 24))
        hip[:, 2] += 0.025 * (step(t, 19, 33) - step(t, 42, 53))
        c = dict(time=q["time"], hip=hip, roll=t * 0)
        for s, name in ((1, "Left"), (-1, "Right")):
            p, M = h.leg(q, name)
            if s < 0:
                p[:] = p[0]
                M[:] = M[0]
            c[str(s)] = p
            c["foot" + str(s)] = M @ h.b[name + "Foot"][:3, :3].T
        set_legs(q, c, step(t, 0, 3) - step(t, 63, 64))
    if k == "chr_atk_spear_2h_dash":
        # The spear's point hand is left. Mirror the entire run and plant
        # in the bind frame so the right leg brakes as that hand extends.
        reflection = np.diag([-1.0, 1.0, 1.0])
        lower = {"hip": q["hip"] @ reflection}
        for side, other in [("Left", "Right"), ("Right", "Left")]:
            for parent, child in [
                ("Root", "Hips"),
                ("Hips", "UpperLeg"),
                ("UpperLeg", "LowerLeg"),
                ("LowerLeg", "Foot"),
                ("Foot", "Toes"),
            ]:

                def key(s, b):
                    return b if b in ("Hips", "Root") else s + b

                def rest(s, b):
                    return np.eye(3) if b == "Root" else h.b[key(s, b)][:3, :3]

                local = (
                    rest(other, parent)
                    @ matrix(q[key(other, child)])
                    @ rest(other, child).T
                )
                lower[key(side, child)] = quat(
                    rest(side, parent).T
                    @ reflection
                    @ local
                    @ reflection
                    @ rest(side, child)
                )
        lower["Root"] = quat(reflection @ matrix(q["Root"]) @ reflection)
        h.transform(q, h.b, rot("x", 0 * t), lower)


def smooth(a, sigma=4.1):
    return gaussian_filter1d(a, sigma, axis=0, mode="nearest")


def strike(q, r, v):
    from motion810_heavy import HORSE, attach

    k = r["clip"]
    t = q["time"] * 30
    plant(q, r)
    src = {key: a.copy() for key, a in q.items()}
    strength = step(t, 0, 3) * (1 - step(t, t[-1] - 3, t[-1]))
    # Keep the released palm/thigh contact and grounded hammer face.
    if k in HORSE:
        strength *= step(t, 25, 29) * (1 - step(t, 38, 41)) + step(t, 43, 48)
    # Work in rigid tool space. Blurring hand joints individually would
    # separate the grasp, particularly at the fast load / release transition.
    M = q["rotation"]
    origin = q["origin"]
    pivot = sum(arms(q)[s][2] for s in h.SIDES) * 0.5
    turn = quat(M)
    filtered = matrix(smooth(turn))
    target = h.slerp(M, filtered, strength)
    goal = h.interpolate(pivot, smooth(pivot), strength)
    # Preserve the authored strike and release keys. Distribute the missing
    # rotation and translation through both sides of each impact instead
    # of clamping one key and reintroducing an acceleration discontinuity.
    for event in r["events"]:
        j = 4 * event
        u = np.clip((t - event) / (3.85 if len(r["events"]) > 4 else 5.25), -1, 1)
        pulse = (1 - u * u) ** 3
        rv = R.from_matrix(M[j] @ target[j].T).as_rotvec()
        target = R.from_rotvec(pulse[:, None] * rv).as_matrix() @ target
        goal += pulse[:, None] * (pivot[j] - goal[j])
    offset = goal + mv(target @ tr(M), origin - pivot)
    for bone in (
        "Spine",
        "Chest",
        "UpperChest",
        "Neck",
        "Head",
        "LeftUpperArm",
        "RightUpperArm",
        "LeftLowerArm",
        "RightLowerArm",
    ):
        pose = matrix(q[bone])
        q[bone] = quat(h.slerp(pose, matrix(smooth(quat(pose), 3.6)), strength))
    if r["events"] and not (
        r["held"] in ("spear", "banner")
        and (len(r["events"]) > 4 or k.endswith("_dash"))
    ):
        # Drive through the marker. The smooth time dilation is zero at
        # contact and at the ends, with a peak rate just before contact.
        from scipy.interpolate import CubicSpline

        clock = t.copy()
        for e in r["events"]:
            f = t - e
            clock += 0.36 * f * np.exp(-(((f + 0.35) / 1.68) ** 2))
        clock = np.clip(clock, t[0], t[-1])
        assert np.min(np.diff(clock)) > 0
        target = matrix(CubicSpline(t, quat(target))(clock))
        offset = CubicSpline(t, offset)(clock)
    attach(q, src, target, offset)
    floor(q, r, v)
    if k in HORSE:
        exact = (t <= 25) | ((t >= 41) & (t <= 43))
        for name in q:
            q[name][exact] = src[name][exact]
    if k.endswith("_whirlwind"):
        # The full take contains two copies of the loop. Use the interior
        # join so the loop, entry and exit share one steady velocity.
        i, j, n = spin_indices(r)
        for name, value in q.items():
            if name == "time":
                continue
            window = value[(i + j) // 2 : (j + n) // 2].copy()
            loop = np.roll(window, -(j - i) // 2, axis=0)
            if name[0].isupper():
                loop = quat(matrix(loop))
            value[i:n] = np.concatenate([loop, loop])
            for direction, anchor in [(-1, i), (1, n)]:
                distance = np.arange(16)
                f = anchor + direction * distance
                dest = loop[(direction * distance) % len(loop)]
                w = (1 - (distance / 16) ** 2) ** 3
                if name[0].isupper():
                    value[f] = quat(h.slerp(matrix(value[f]), matrix(dest), w))
                elif name == "rotation":
                    value[f] = h.slerp(value[f], dest, w)
                else:
                    value[f] = h.interpolate(value[f], dest, w)
            if name[0].isupper():
                q[name] = quat(matrix(value))


def spin_indices(r):
    period = (28, 52, 76) if r["held"] in ("spear", "banner") else (54, 81, 108)
    return tuple(t * 4 for t in period)


def pressure(r, q, v):
    p = q["origin"] + q["rotation"] @ point(r, v)
    velocity = np.diff(p, axis=0) * 120
    acceleration = np.diff(velocity, axis=0) * 120
    jerk = np.linalg.norm(np.diff(acceleration, axis=0) * 120, axis=1)
    speeds = np.linalg.norm(velocity, axis=1).reshape(-1, 4).mean(1)
    return dict(
        jerk_peak=float(jerk.max()),
        jerk_rms=float(np.sqrt(np.mean(jerk**2))),
        events={
            e: speeds[max(e - 4, 0) : e + 4].round(3).tolist() for e in r["events"]
        },
    )


def build():
    OUT.mkdir(exist_ok=True, parents=True)
    data = load()
    checks = {}
    rows = []
    for k, (r, src) in data.items():
        q = {name: x.copy() for name, x in src.items()}
        v = h.mesh(r)
        if k.startswith("chr_atk_"):
            if "_whirlwind_" in k:
                master, kind = k.rsplit("_", 1)
                start, _, finish = spin_indices(r)
                i = {"start": 0, "loop": start, "finish": finish}[kind]
                with np.load(OUT / (master + ".npz")) as full:
                    for key in q:
                        if key != "time":
                            q[key] = full[key][i : i + len(q["time"])].copy()
            else:
                strike(q, r, v)
            info = dict(before=pressure(r, src, v), after=pressure(r, q, v))
            if k.endswith("_dash"):
                i = r["event"] * 4
                values = arms(q)
                hand, leg = [
                    float(a[i, 2] - b[i, 2])
                    for a, b in [
                        (values["Left"][2], values["Right"][2]),
                        (h.leg(q, "Left")[0], h.leg(q, "Right")[0]),
                    ]
                ]
                assert hand * leg < 0, (k, hand, leg)
                info["left_minus_right_mm"] = [hand * 1000, leg * 1000]
        else:
            info = equip(r, q, v)
        if len(q["time"]) == 8 * r["frames"] + 1:
            r.update(native_240=True, grip_parent="809c")
        else:
            assert len(q["time"]) == 4 * r["frames"] + 1
        assert np.array_equal(q["time"], src["time"])
        assert all(np.isfinite(a).all() for a in q.values())
        low = float(h.elevation(q, v).min() * 1000)
        info.update(floor_mm=low, keys=len(q["time"]))
        if low < 0:
            print(k, low, flush=True)
        path = OUT / r["file"]
        np.savez(path, **q)
        rows.append(dict(r, source=h.m.digest(path)))
        checks[k] = info
    assert len(checks) == 142
    h.write(OUT / "audit.json", checks)
    h.write(OUT / "trial.json", rows)
    print(len(rows), "clips", sum(record["keys"] for record in checks.values()), "keys")


if __name__ == "__main__":
    build()
