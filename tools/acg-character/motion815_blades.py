"""One-hit arcs on the 814D hand sockets. World +X is the actor's left."""

import json
import os

os.environ["ROOM814"] = "814d"
os.environ["OPENBLAS_NUM_THREADS"] = "1"

from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.spatial.transform import Rotation as R
import motion814_stage as source
from motion812_blades import (
    HANDS,
    Weapons,
    base,
    ease,
    h,
    m,
    matrix,
    mix,
    mount,
    np,
    pose,
    quat,
    read,
    rot,
    solve_legs,
    tr,
    unit,
    unpack,
    world,
    write,
)
from motion809_support import aim_arm, swing
from motion810_grips import inspect

OUT = source.HOME.with_name("motion815") / "blades"
TRUNK = ("Spine", "Chest", "UpperChest", "Neck", "Head")
LIMB = ("Shoulder", "UpperArm", "LowerArm", "Hand")


class Rig(Weapons):
    def __init__(self):
        s = source.STAGE
        pins = read(source.META)["inputs"]
        for f, expected in ((m.MODEL, "4651bef7"), ("studio.js", "98b97dc0")):
            assert pins[f].startswith(expected) and m.digest(s / f) == pins[f]
        self.js = (s / "studio.js").read_text("utf8")
        self.dual = base.catalog(self.js, "paired794")[2]
        self.single = json.JSONDecoder().raw_decode(self.js.split("shield794=", 1)[1])[
            0
        ]
        self.menu = base.catalog(self.js, "combat794")[2]
        _, self.doc, self.a = m.read(s / m.MODEL)
        self.clips = {c["name"]: c for c in self.doc["animations"]}
        self.b = h.b = base.profile(self.doc, self.a)
        self.nodes = {n["name"]: n for n in self.doc["nodes"] if "name" in n}

    def load(self, key):
        c = self.clips[key]
        assert len(c["channels"]) == 54
        q = pose(self.doc, self.a, c)
        r = dict(self.menu[key], template=key, held="unarmed")
        if r["camera"]:
            track = self.kit(r["camera"])["tracks"][key]
            r["held"] = track["held"]
            for side, p in HANDS:
                if p + "mount" in track:
                    q[p + "mount"] = np.array(track[p + "mount"]).reshape(4, 4).T
        return q, r


def stretch(q, t, src):
    out = {"time": t / 30}
    for k, v in q.items():
        if k.endswith("mount"):
            out[k] = v.copy()
        elif k != "time":
            values = v if k == "hip" else quat(matrix(v))
            a = CubicSpline(q["time"] * 30, values, axis=0)(src)
            out[k] = a if k == "hip" else quat(matrix(a))
    return out


def yaw(q, b, twist, pitch):
    W = world(q, b)
    parent = W["Hips"][0]
    for name, f in zip(TRUNK, (0.38, 0.74, 1, 0.51, 0.18)):
        target = rot("y", twist * f) @ rot("x", pitch * f) @ W[name][0]
        q[name] = quat(tr(parent) @ target)
        parent = target


def plant(q, b, goals):
    c = dict(time=q["time"], hip=q["hip"], roll=q["time"] * 0)
    for (s, p), sign in zip(HANDS, (-1, 1)):
        c[str(sign)], c["foot" + str(sign)] = goals[s]
    q["Hips"] = quat(tr(matrix(q["Root"])) @ b["Hips"][:3, :3])
    q.update(solve_legs(c, b))


def arc(q0, r, b, e, n):
    """Retain the palm and elbow relationship of the original loaded cut."""
    t = np.arange(4 * n + 1) / 4
    dual = r["family"] == "dual"
    a = r["template_event"]
    last = q0["time"][-1] * 30
    back = r["mode"] == "sweep_r" and not dual
    # Keep the plant, lunge and return moving forward through the cut even
    # for a backhand. The chest turns independently over the planted foot.
    if dual:
        # Release before loading the opposite strike in the three-hit take.
        clock = PchipInterpolator(
            [0, e - 6, e, e + 3, e + 7, n], [0, a - 6, a, a + 3, a + 5, a + 5]
        )(t)
        q = stretch(q0, t, clock)
        release = ease(t, e + 3, n - 1)
        for k, v in q.items():
            if k == "hip":
                q[k] = v + release[:, None] * (v[0] - v)
            elif k not in ("time", "mount", "left_mount"):
                v = matrix(v)
                q[k] = quat(mix(v[0] @ tr(v), release) @ v)
        goals = {
            s: tuple(np.broadcast_to(v[0], v.shape) for v in h.leg(q, s))
            for s, p in HANDS
        }
        plant(q, b, goals)
    else:
        q = stretch(q0, t, PchipInterpolator([0, e, n], [0, a, last])(t))
        if back:
            u = PchipInterpolator([0, e - 5, e, e + 6, n], [last, a + 5, a, a - 6, 0])(
                t
            )
            opposite = stretch(q0, t, u)
            for k in (*TRUNK, *(s + j for s, p in HANDS for j in LIMB)):
                q[k] = opposite[k]
            # Compensate for the different hip winding under a backhand.
            q["Spine"] = quat(
                tr(matrix(q["Hips"]))
                @ matrix(opposite["Hips"])
                @ matrix(opposite["Spine"])
            )
    side = 1 if r["mode"] == "sweep_l" else -1
    wind = ease(t, 0, e - 6) - ease(t, e - 6, e + 1)
    follow = ease(t, e - 5, e + 4) - ease(t, e + 5, n)
    yaw(q, b, side * (-5 * wind + 6 * follow), -4 * wind - 3 * follow)
    return q


def rise(q0, r, b, e, n):
    t = np.arange(4 * n + 1) / 4
    fist = r["family"] == "unarmed"
    dual = r["family"] == "dual"
    short = r.get("variant") == "short" or r["held"] == "dagger"
    # Start on the actual low hold. The thrust leads the arc by three ticks.
    clock = 0 * t if fist else 34 + 38 * ease(t, e - 9, e + 9)
    q = stretch(q0, t, clock)
    goals = {
        s: tuple(np.broadcast_to(v[0], v.shape) for v in h.leg(q, s)) for s, p in HANDS
    }
    load = ease(t, 0, e - 8) - ease(t, e - 8, e + 1)
    push = ease(t, e - 10, e + 3) - ease(t, e + 6, n - 3)
    settle = ease(t, e + 6, n - 2)
    reach = ease(t, 0, e - 7) * (1 - settle)
    q["hip"] += load[:, None] * [-0.052, -0.068, -0.03] + push[:, None] * [
        0.043,
        0.027,
        0.111,
    ]
    if fist:
        q["hip"][:, 1] -= 0.17 * (1 - ease(t, e - 9, e + 1))
    plant(q, b, goals)
    yaw(q, b, -19 * load + 18 * push, 9 * load - 13 * push)
    W = world(q, b)
    for side, p in HANDS:
        active = side == "Right" or dual
        if not active:
            continue
        sign = -1 if side == "Right" else 1
        # On the paired cut, lift the left weapon a little later and wider.
        offset = 0 if sign == -1 else 3
        u = ease(t, e - 7 + offset, e + 7 + offset)
        drive = ease(t, e - 9 + offset, e + 2 + offset)
        follow = ease(t, e + 2 + offset, e + 9 + offset)
        base_angle = -64 if fist else -57
        top_angle = 40 if fist else 24 if short else 34
        angle = np.radians(base_angle + (top_angle - base_angle) * u)
        out = 0.49 - (0.25 if dual else 0.67) * drive + 0.08 * follow
        ray = unit(np.c_[sign * out, np.sin(angle), np.cos(angle)])
        length = (
            (0.232 if fist else 0.264)
            + (0.077 if fist else 0.096) * drive
            - 0.054 * follow
        )
        wrist = W[side + "Hand"][1]
        shoulder = W[side + "UpperArm"][1]
        goal = shoulder + ray * length[:, None]
        goal = wrist + reach[:, None] * (goal - wrist)
        # Construct the hand frame around the longitudinal handle axis.
        # The hilt stays rigid. The blade clears the floor on the low draw.
        pitch = np.radians((-34 if short else -21) + (114 if short else 105) * u)
        blade = unit(np.c_[sign * (0.44 - 0.27 * drive), np.sin(pitch), np.cos(pitch)])
        X = sign * blade
        Y = unit(np.c_[sign * (0.6 - 0.33 * drive), -np.cos(pitch), np.sin(pitch)])
        Z = unit(np.cross(X, Y))
        desired = np.stack([X, np.cross(Z, X), Z], axis=2)
        ref = W[side + "Hand"][0]
        aim_arm(q, W, side, goal, mix(desired @ tr(ref), reach), reach)
        if fist:
            q[side + "Hand"] = quat(
                mix(tr(matrix(q[side + "Hand"])), reach) @ matrix(q[side + "Hand"])
            )
    return q


def hook(q0, r, b, e, n):
    t = np.arange(4 * n + 1) / 4
    q = stretch(q0, t, t * 0)
    left = r["mode"] == "sweep_l"
    side = "Right" if left else "Left"
    sign = 1 if left else -1
    goals = {
        s: tuple(np.broadcast_to(v[0], v.shape) for v in h.leg(q, s)) for s, p in HANDS
    }
    wind = ease(t, 0, e - 6) - ease(t, e - 6, e)
    shift = ease(t, e - 7, e + 2) - ease(t, e + 4, n)
    q["hip"] += np.c_[
        sign * (-0.055 * wind + 0.025 * shift),
        -0.088 * wind - 0.044 * shift,
        -0.012 * wind + 0.093 * shift,
    ]
    plant(q, b, goals)
    yaw(q, b, sign * (-30 * wind + 32 * shift), 3 * wind - 5 * shift)
    W = world(q, b)
    w = ease(t, 0, e - 6) * (1 - ease(t, e + 4, n))
    swing = ease(t, e - 6, e + 5)
    angle = np.radians(-52 + 105 * swing)
    goal = (
        W[side + "UpperArm"][1]
        + np.c_[
            sign * 0.308 * np.sin(angle), -0.014 - 0.022 * swing, 0.308 * np.cos(angle)
        ]
    )
    wrist = W[side + "Hand"][1]
    aim_arm(q, W, side, wrist + w[:, None] * (goal - wrist), rot("x", 0 * t), w)
    A = matrix(q[side + "Hand"])
    q[side + "Hand"] = quat(mix(tr(A), w) @ A)
    return q


def articulate(q, b):
    # Retain the palm socket and whole blade together. As extension runs
    # out, transfer the remaining turn into the blade's follow through.
    W = world(q, b)
    for s, p in HANDS:
        A, elbow = W[s + "LowerArm"]
        B, wrist = W[s + "Hand"]
        fore = unit(wrist - elbow)
        turn = swing(B[:, :, 1], fore)
        angle = np.degrees(R.from_matrix(turn).magnitude())
        extra = np.maximum(angle - 42, 0)
        lower = (extra - 28 * np.tanh(extra / 28)) / np.maximum(angle, 1e-6)
        q[s + "Hand"] = quat(tr(A) @ mix(turn, lower) @ B)


def measure(g, q, r):
    W = world(q, g.b)
    out = {}
    for side, p in HANDS:
        v = W[side + "Hand"][1]
        rec = out[side] = {}
        if p + "mount" in q:
            mount(q, g.b, side, p)
        if r["camera"] and (not p or r["family"] == "dual"):
            a = q[p + "rotation"]
            o = q[p + "origin"]
            V = unpack(g.part(r, side)["position"])
            v = o + a[:, :, 1] * V[:, 1].max()
            rec["floor_mm"] = float(1000 * (o[:, 1] + (a[:, 1] @ V.T).min(1)).min())
            rec["grip"] = inspect(
                q, g.b, g.nodes, side, a[:, :, 1], np.ones(len(v), bool)
            )
        j = 4 * (
            r["event"]
            + (
                3
                if side == "Left" and r["family"] == "dual" and r["mode"] == "rise"
                else 0
            )
        )
        delta = v[j + 8] - v[j - 8]
        rec["swing_m"] = delta.round(5).tolist()
        rec["peak_mps"] = float(
            np.linalg.norm(np.diff(v[::4], axis=0), axis=1).max() * 30
        )
        rec["height_m"] = v[[j - 16, j, j + 16], 1].round(3).tolist()
        rec["active"] = side in r["sides"]
        rec["wrist_deg"] = float(
            np.degrees(
                np.arccos(
                    np.clip(
                        (
                            W[side + "Hand"][0][:, :, 1]
                            * unit(W[side + "Hand"][1] - W[side + "LowerArm"][1])
                        ).sum(1),
                        -1,
                        1,
                    )
                )
            ).max()
        )
        if rec["active"]:
            assert (
                delta[1]
                if r["mode"] == "rise"
                else delta[0] * (1 if r["mode"] == "sweep_l" else -1)
            ) > 0.08, (r, delta)
    return out


def build():
    if (OUT / "trial.json").exists():
        raise FileExistsError(
            "The 815 blade delivery already exists. Reopen it with motion815_blades_selectors.py."
        )
    g = Rig()
    OUT.mkdir(parents=True, exist_ok=True)
    report = {}
    rows = []
    for k, v in g.menu.items():
        dual = v["family"] == "dual"
        fist = v["family"] == "unarmed"
        if not (
            (dual and k.startswith("chr_atk_melee_sweep_r"))
            or (v["family"] == "shield" and "_sweep" in k)
            or k == "chr_atk_unarmed_jump"
        ):
            continue
        for mode in ("sweep_l", "sweep_r", "rise"):
            key = k.replace("sweep_r", "sweep_l") if dual and mode == "sweep_r" else k
            q0, r = g.load(key)
            suffix = "_short" if v.get("variant") == "short" else ""
            clip = "chr_atk_" + r["stem"] + "_" + mode + suffix
            r.update(
                mode=mode,
                folder="blades",
                file=clip + ".npz",
                clip=clip,
                template_event=g.clips[key]["extras"]["events30"][0],
            )
            side = "Left" if (fist or dual) and mode == "sweep_r" else "Right"
            if mode == "rise":
                e = (
                    18
                    if fist
                    else 20
                    if suffix or r["held"] == "dagger"
                    else 23
                    if r["held"] == "axe"
                    else 22
                )
                n = e + 25
                if not fist:
                    low, _ = g.load("chr_adv_" + r["stem"] + "_crouch" + suffix)
                    for name in q0:
                        if name.endswith("mount"):
                            assert np.max(abs(q0[name] - low[name])) < 1e-6
                    q0 = low
                q = rise(q0, r, g.b, e, n)
            elif fist:
                e, n = 13, 30
                q = hook(q0, r, g.b, e, n)
            else:
                e, n = (
                    (16, 39)
                    if dual
                    else (r["template_event"], round(q0["time"][-1] * 30))
                )
                q = arc(q0, r, g.b, e, n)
            r.update(
                frames=n,
                event=e,
                events=[e],
                sides=[side],
                shield=r["stem"] in ("axe_1h", "sword_shield_guard"),
            )
            if mode == "rise" and dual:
                r.update(events=[e, e + 3], sides=["Right", "Left"])
            articulate(q, g.b)
            checks = report[clip] = measure(g, q, r)
            assert all(np.isfinite(v).all() for v in q.values())
            for hand, o in checks.items():
                if o["active"]:
                    print(
                        clip,
                        hand,
                        round(o.get("floor_mm", 0)),
                        round(o["wrist_deg"]),
                        o["swing_m"],
                        o["height_m"],
                    )
            path = OUT / r["file"]
            np.savez(path, **q)
            rows.append(dict(r, source=m.digest(path)))
    assert len(rows) == len(report) == 27
    write(OUT / "measure.json", report)
    write(OUT / "trial.json", rows)


if __name__ == "__main__":
    build()
