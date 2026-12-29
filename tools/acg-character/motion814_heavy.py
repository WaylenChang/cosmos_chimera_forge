"""Native 813B two-hand rig and weapon paths. The carrier owns both hand frames."""

import os

os.environ["ROOM813"] = "813b"
os.environ["OPENBLAS_NUM_THREADS"] = "1"

from motion813_stage import STAGE, HOME, OUT as PRIOR, parent, read, write, digest, m
from motion812_heavy import (
    h,
    pose,
    tool,
    arms,
    fk,
    wrist,
    pressure,
    point,
    floor,
    chest,
    midpoint,
    rot,
    unit,
    swing,
    tr,
    quat,
    matrix,
    smooth,
    spin_indices,
    R,
    np,
)
from motion810_blades import align_arm, world
from motion812_heavy_revision import worst
from motion813_hammer import ease, pulse

from motion812_heavy import lean_forward
from motion810_heavy import HORSE
from motion809_heavy import set_legs

OUT = HOME.with_name("motion814") / "heavy"


def load():
    pins = read(STAGE / "813.json")["inputs"]
    for k, sig in (("studio.js", "4d2c6929"), (m.MODEL, "509e232e")):
        assert digest(STAGE / k) == pins[k] and pins[k].startswith(sig)
    js = (STAGE / "studio.js").read_text("utf8")
    _, d, a = m.read(STAGE / m.MODEL)
    h.b = h.source.b = h.profile(d, a)
    data = {}
    clips = {c["name"]: c for c in d["animations"]}
    rows = {
        r["clip"]: r
        for path in [
            parent.OUT / "trial.json",
            parent.OUT / "added.json",
            PRIOR / "trial.json",
        ]
        for r in read(path)
        if r["family"] == "heavy"
    }
    h.kit = {tag: h.group(js, tag)[2] for tag in {r["camera"] for r in rows.values()}}
    h.kit[582]["parts"]["hammer"] = h.kit[510]["parts"]["hammer"]
    h.kit[585]["parts"]["spear"] = h.kit[516]["parts"]["spear"]
    for key, r in rows.items():
        clip = clips[key]
        assert clip["extras"].get("events30", []) == r["events"]
        q = pose(d, a, clip)
        tool(q, h.kit[r["camera"]]["tracks"][key])
        assert abs(q["time"][-1] * 30 - r["frames"]) < 0.0001
        data[key] = dict(r, folder="heavy", file=key + ".npz"), q
    return data, d, a


def grips(q):
    return {
        s: (wrist(q, s), tr(q["rotation"]) @ fk(q, h.b, s)[s + "Hand"][0])
        for s in h.SIDES
    }


def ref(data):
    return {
        r["held"]: {s: (p[0], M[0]) for s, (p, M) in grips(q).items()}
        for k, (r, q) in data.items()
        if k.endswith("_walk")
    }


def level(q, active=None):
    """Build sagittal lean separately from the yaw of the shoulders."""
    before = fk(q, h.b)
    p = before["Neck"][1] - q["hip"]
    t = q["time"] * 30
    if active is None:
        w = 1 + 0 * t
        tilt = np.degrees(np.arctan2(p[:, 2], p[:, 1]))
    else:
        w = active
        tilt = 0 * t
    parent = before["Hips"][0]
    for name in ["Spine", "Chest", "UpperChest", "Neck", "Head"]:
        factor = {"Neck": 0.44, "Head": 0.21}.get(name, 1)
        target = rot("x", tilt * factor) @ h.b[name][:3, :3]
        if active is None and name == "Head":
            head = before[name][0] @ h.b[name][:3, :3].T
            target = (
                rot("y", np.degrees(np.arctan2(head[:, 0, 2], head[:, 2, 2])) * 0.36)
                @ target
            )
        M = h.slerp(before[name][0], target, w)
        q[name] = quat(tr(parent) @ M)
        parent = M
    if active is None:
        lean_forward(q)


def rigid(q, M, origin, sockets, carry=False, cap=0.365):
    W = world(q, h.b)
    offsets = {s: M @ P for s, (P, H) in sockets.items()}
    for _ in range(18):
        for s in h.SIDES:
            d = origin + offsets[s] - W[s + "UpperArm"][1]
            origin -= unit(d) * np.maximum(h.lengths(d) - cap, 0)
    for s, (P, H) in sockets.items():
        goal = origin + offsets[s]
        change = (M @ H) @ tr(W[s + "Hand"][0])
        align_arm(q, W, s, goal, change)
        if carry:
            # Choose a bend plane on the anatomical elbow circle. The lead
            # elbow rides out and high while the rear elbow bears the pull.
            G = fk(q, h.b, s)
            A, E, Wrist = [G[s + b][1] for b in ("UpperArm", "LowerArm", "Hand")]
            axis = unit(Wrist - A)
            direction = (M @ H)[:, :, 1]
            lateral = np.array([0.88 if s == "Left" else -2.65, -0.26, -0.23])
            pole = lateral - 1.4 * direction
            pole = unit(pole - axis * (pole * axis).sum(1, keepdims=True))
            old = unit(E - A - axis * ((E - A) * axis).sum(1, keepdims=True))
            turn = swing(old, pole)
            U = turn @ G[s + "UpperArm"][0]
            L = turn @ G[s + "LowerArm"][0]
            q[s + "UpperArm"] = quat(tr(G[s + "Shoulder"][0]) @ U)
            q[s + "LowerArm"] = quat(tr(U) @ L)
            q[s + "Hand"] = quat(tr(L) @ M @ H)
    q.update(rotation=M, origin=origin)


def hold(q, r, v, sockets):
    key = r["clip"]
    held = r["held"]
    t = q["time"] * 30
    step_cycle = 2 * np.pi * t / r["frames"]
    level(q)
    c, F = chest(q)
    run = key.endswith("_run")
    walk = key.endswith("_walk")
    low = (0.798 - q["hip"][:, 1]) / 0.185 if key.endswith("_crouch") else 0 * t
    lift = np.sin(2 * step_cycle - 0.7) * (0.025 if run else 0.016 if walk else 0.006)
    sway = np.sin(step_cycle - 0.4) * (0.014 if run else 0.009)
    # Both wrists stay in front, with the weight trailing past the outside thigh.
    down = (
        (0.49 if held == "sword" else 0.27 if run and held == "hammer" else 0.35)
        - lift
        - 0.10 * low
    )
    axis = unit(np.c_[-0.78 + 0.35 * sway, -down, -0.32 + 0 * t])
    z = np.cross(np.tile([0.0, 1.0, 0.0], (len(t), 1)), axis)
    z = unit(z)
    x = unit(np.cross(axis, z))
    M = np.stack([x, axis, z], axis=2) @ rot("y", 11 + 0 * t)
    if held in ("spear", "banner"):
        M = M @ rot("y", -38 + 0 * t)
    handpair = (
        c
        + np.c_[
            -0.054 + 0.56 * sway,
            -0.19 + 0.4 * lift + 0.016 * low,
            0.194 + 0.008 * np.cos(step_cycle),
        ]
    )
    pivot = sum(g[0][1] for g in sockets.values()) * 0.5
    origin = handpair - M[:, :, 1] * pivot
    rigid(q, M, origin, sockets, True)
    floor(q, r, v)


def guard_window(r, t):
    e = r["event"] or r["frames"] // 2
    wait = r["mode"] == "guard"
    return ease(t, 0, 8 if wait else e - 1) * (
        1 - ease(t, r["frames"] - 10 if wait else e + 3, r["frames"])
    )


def locomotion(q, r, v, sockets):
    key = r["clip"]
    if key.startswith("chr_adv_") and key.endswith(
        ("_walk", "_run", "_idle", "_crouch")
    ):
        hold(q, r, v, sockets)
        return
    M = q["rotation"]
    t = q["time"] * 30
    offset = []
    for s, (P, H) in sockets.items():
        D = tr(M) @ fk(q, h.b, s)[s + "Hand"][0] @ H.T
        offset.append(np.arctan2(D[:, 0, 2], D[:, 2, 2]))
    roll = np.degrees(np.unwrap(np.angle(np.exp(1j * np.array(offset)).mean(0))))
    if key == "chr_wpn_staff_2h_idle":
        roll = np.degrees(np.unwrap(offset[0]))
    if key == "chr_adv_banner_2h_roll":
        roll = roll * (1 - ease(t, 8, 12) * (1 - ease(t, 18, 23)))
    M = M @ rot("y", roll)
    origin = q["origin"].copy()
    if key == "chr_adv_banner_2h_roll":
        origin += pulse(t, 17.5, 5)[:, None] * [0, 0.018, 0.039]
    if key.startswith("chr_def_") or key.endswith("_block"):
        w = guard_window(r, t)
        if r["held"] == "sword":
            # Do not slide across the guard onto the blade. Keep the true
            # hilt wrap and put the hands as low as the two reach spheres allow.
            # The rear hand is 725 mm behind the true midpoint. The hilt
            # and the two reach spheres limit centering in the chest plane.
            # Retain the original brace instead of leaning into a thrust.
            drop = 0.289
            c, F = chest(q)
            normal = F[:, :, 2]
            axis = unit(np.c_[0 * t, normal[:, 2], -normal[:, 1]])
            M = h.slerp(M, swing(M[:, :, 1], axis) @ M, w)
            origin = h.interpolate(origin, c + [0, -drop, 0.162], w)
        else:
            level(q, w)
            c, F = chest(q)
            axis = unit(
                np.c_[
                    -1 + 0 * t,
                    (
                        0.95
                        if r["held"] in ("hammer", "axe")
                        else 0.52
                        if r["mode"] == "parry"
                        else 0.14
                    )
                    + 0 * t,
                    0 * t,
                ]
            )
            goal = swing(M[:, :, 1], axis) @ M
            if r["held"] in ("axe", "hammer"):
                z = unit(np.cross(np.tile([0.0, 1.0, 0.0], (len(t), 1)), axis))
                goal = np.stack([np.cross(axis, z), axis, z], axis=2) @ rot(
                    "y", 40 + 0 * t
                )
            M = h.slerp(M, goal, w)
            e = r["event"] or r["frames"] // 2
            recoil = 0 * t if r["mode"] == "guard" else 0.025 * pulse(t, e + 2, 4)
            depth = 0.289 if key == "chr_def_axe_2h_parry" else 0.249
            center = c + np.c_[0 * t, 0 * t, depth - recoil]
            origin = h.interpolate(origin, center - M[:, :, 1] * midpoint(v), w)
    rigid(q, M, origin, sockets)
    floor(q, r, v)


def check(q, r, v, sockets):
    c, F = chest(q)
    marks = {}
    for s, (P, H) in grips(q).items():
        refP, refH = sockets[s]
        A, E, W = arms(q)[s]
        fore = unit(W - E)
        hand = fk(q, h.b, s)[s + "Hand"][0][:, :, 1]
        angle = np.degrees(np.arccos(np.clip((fore * hand).sum(1), -1, 1)))
        marks[s] = dict(
            drift_mm=float(np.linalg.norm(P - refP, axis=1).max() * 1000),
            drift_deg=float(np.degrees(R.from_matrix(H @ refH.T).magnitude()).max()),
            wrist_deg=float(angle.max()),
        )
    info = dict(
        grips=marks, worst=worst(q), floor_mm=float(h.elevation(q, v).min() * 1000)
    )
    if r["clip"].startswith("chr_def") or r["clip"].endswith("_block"):
        i = (r["event"] or r["frames"] // 2) * 4
        axis = q["rotation"][:, :, 1]
        diff = q["origin"] + axis * midpoint(v) - c
        info.update(
            front_mm=(1000 * diff[i]).tolist(),
            local_mm=(1000 * F[i].T @ diff[i]).tolist(),
            axis_dot=float(axis[i] @ F[i, :, 2]),
        )
    if r["clip"].endswith(("_walk", "_run")):
        v = fk(q, h.b)["Neck"][1] - q["hip"]
        info.update(
            lean_x_mm=float(abs(v[:, 0]).max() * 1000),
            lean_deg=float(np.degrees(np.arctan2(v[:, 2], v[:, 1])).mean()),
            chest_yaw_deg=float(
                np.abs(np.degrees(np.arctan2(F[:, 0, 2], F[:, 2, 2]))).max()
            ),
        )
    return info


def horse(q):
    # Keep the heel pair planted through the windup, compression and rise.
    # Loading the right hip first permits the weapon to use the return drive.
    t = q["time"] * 30
    hip = q["hip"].copy()
    hip[:, 0] += -0.034 * pulse(t, 14, 13) + 0.022 * pulse(t, 29, 6)
    hip[:, 2] += -0.038 * pulse(t, 14, 14) + 0.018 * pulse(t, 29, 6)
    c = dict(hip=hip, time=q["time"], roll=t * 0)
    for sign in [1, -1]:
        c[str(sign)] = np.tile([sign * 0.258, 0.145, sign * 0.071], (len(t), 1))
        c["foot" + str(sign)] = rot("y", sign * 21 + 0 * t)
    set_legs(q, c, 1 + 0 * t)


def clone(q):
    return {k: v.copy() for k, v in q.items()}


def soften(r, q, v, sigma=2.1):
    # A rigid, continuously filtered contact arc. Spread the missing pose
    # across the stroke with zero first and second derivatives at both tails.
    t = np.arange(len(q["time"])) / 4
    e = r["events"][-1]
    half = 5.5 if len(r["events"]) < 6 else 4
    w = ease(t, e - half - 2, e - half) * (1 - ease(t, e + half, e + half + 2))
    old = q["rotation"]
    M = h.slerp(old, matrix(smooth(quat(old), sigma)), w)

    j = 4 * e
    blend = pulse(t, e, half)
    M = (
        R.from_rotvec(
            blend[:, None] * R.from_matrix(old[j] @ M[j].T).as_rotvec()
        ).as_matrix()
        @ M
    )
    out = clone(q)
    A = M @ tr(old)
    if r["held"] in ("spear", "banner") and r["clip"].endswith(("_dash", "_whirlwind")):
        # A thrust has little change of shaft orientation. Use the tip path
        # about the spine to resolve its transverse acceleration instead.
        p = q["origin"] + old @ point(r, v)
        root = fk(q, h.b)["Spine"][1]
        aim = h.interpolate(p, smooth(p, sigma), w)
        aim += blend[:, None] * (p[j] - aim[j])
        A = swing(p - root, aim - root)
    head = fk(q, h.b)["Neck"][0]
    h.transform(out, h.b, A)
    out["Neck"] = quat(tr(fk(out, h.b)["UpperChest"][0]) @ head)
    for key in q:
        out[key][w == 0] = q[key][w == 0]
    return out


def revise_strike(r, q, v):
    k = r["clip"]
    if k in HORSE:
        horse(q)
    before = pressure(r, q, v)
    if not r["events"] or before["jerk_peak"] < 26000:
        return q
    # Keep the original event and speed progression if the smoothing
    # changes the impact geometry or increases acceleration transients.
    take = soften(r, q, v, 1.4 if k.endswith("_whirlwind") else 2.1)
    info = pressure(r, take, v)
    j = r["events"][-1] * 4
    if (
        info["jerk_peak"] < before["jerk_peak"]
        and info["jerk_rms"] < before["jerk_rms"]
        and abs(take["rotation"][j] - q["rotation"][j]).max() < 0.00001
        and abs(take["origin"][j] - q["origin"][j]).max() < 0.00001
        and h.elevation(take, v).min() >= -0.0001
        and worst(take)[1] < worst(q)[1] + 0.15
    ):
        return take
    return q


def strike_check(r, src, q, v):
    k = r["clip"]
    info = dict(
        before=pressure(r, src, v),
        after=pressure(r, q, v),
        floor_mm=float(h.elevation(q, v).min() * 1000),
    )
    if k.endswith("_dash"):
        i = r["event"] * 4
        W = arms(q)
        lead = [
            float(1000 * (a[i, 2] - b[i, 2]))
            for a, b in [
                (W["Left"][2], W["Right"][2]),
                (h.leg(q, "Left")[0], h.leg(q, "Right")[0]),
            ]
        ]
        assert lead[0] * lead[1] < 0
        info["left_minus_right_mm"] = lead
    if k in HORSE:
        info["ankle_travel_mm"] = {
            name: [
                float(
                    np.linalg.norm(np.diff(h.leg(take, name)[0], axis=0), axis=1).sum()
                    * 1000
                )
                for take in (src, q)
            ]
            for name in h.SIDES
        }
        assert all(travel[1] < 0.01 for travel in info["ankle_travel_mm"].values())
    return info


def build(dest=OUT):
    data, d, a = load()
    assert len(data) == 156
    dest.mkdir(exist_ok=True, parents=True)
    assert not (dest / "trial.json").exists()
    rows = []
    audit = {}
    sockets = ref(data)
    sockets["blade"] = sockets["sword"]
    masters = {}
    for k, (r, src) in data.items():
        q = clone(src)
        v = h.mesh(r)
        if k.startswith("chr_atk_"):
            if "_whirlwind_" in k:
                base, phase = k.rsplit("_", 1)
                if phase == "finish" and base in masters:
                    first = spin_indices(r)[-1]
                    full = masters[base]
                    for name in q:
                        if name != "time":
                            q[name] = full[name][first : first + len(q["time"])]
            else:
                q = revise_strike(r, q, v)
                if k.endswith("_whirlwind") and not np.array_equal(
                    q["rotation"], src["rotation"]
                ):
                    masters[k] = q
            info = strike_check(r, src, q, v)
        else:
            ss = sockets[r["held"]]
            locomotion(q, r, v, ss)
            info = check(q, r, v, ss)
            if (
                max(max(x["drift_mm"], x["drift_deg"]) for x in info["grips"].values())
                > 0.001
            ):
                raise RuntimeError((k, info["grips"]))
            if "front_mm" in info:
                assert (
                    abs(info["front_mm"][0]) < 0.001 and abs(info["axis_dot"]) < 1e-6
                ), (k, info)
            if "lean_x_mm" in info:
                assert info["lean_x_mm"] < 0.001 and info["chest_yaw_deg"] < 0.001
        assert np.array_equal(q["time"], src["time"]) and all(
            np.isfinite(x).all() for x in q.values()
        )
        if info["floor_mm"] < -0.001:
            print("ground", k, info["floor_mm"], flush=True)
        changed = any(not np.array_equal(q[name], src[name]) for name in q)
        info.update(changed=changed, keys=len(q["time"]))
        audit[k] = info
        if changed:
            p = dest / r["file"]
            np.savez(p, **q)
            rows.append(dict(r, source=digest(p)))
    write(dest / "audit.json", audit)
    assert min(x["floor_mm"] for x in audit.values()) >= -0.001
    write(dest / "trial.json", rows)
    print(
        "checked",
        len(data),
        "changed",
        len(rows),
        "keys",
        sum(audit[r["clip"]]["keys"] for r in rows),
        flush=True,
    )


if __name__ == "__main__":
    build()
