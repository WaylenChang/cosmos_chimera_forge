"""Author 807 two-hand clips on the verified 806 fitted player and rig.

All times below are at 30 Hz. Output retains four keys per tick and the
existing viewer event IDs. The body, grip and tool share one action clock.
"""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"

import json
import numpy as np
from scipy.spatial.transform import Rotation as R
import motion803_heavy as source
from motion803_heavy import (
    ROOT,
    FITTING,
    m,
    group,
    profile,
    readclip,
    solve_legs,
    write,
    hull,
    fk,
    rot,
    tr,
    mv,
    quat,
    matrix,
    step,
    curve,
    retime,
    transform,
    looks,
    lean,
    place,
    BALANCE,
    REAR,
    SIDES,
    LOWER,
    summarize,
    unit,
    align,
    basis,
    lengths,
)

BASE = FITTING / "motion806"
OUT = ROOT.parent / "motion807/heavy"


def load():
    global b, menu, clips, kit
    assert m.digest(BASE / m.MODEL).startswith("b1a55f5f")
    assert m.digest(BASE / "studio.js").startswith("a546dfce")
    js = (BASE / "studio.js").read_text("utf8")
    _, source.d, source.a = m.read(BASE / m.MODEL)
    b = source.b = profile(source.d, source.a)
    clips = source.clips = {c["name"]: c for c in source.d["animations"]}
    menu = source.menu = json.JSONDecoder().raw_decode(js.split("const combat794=")[1])[
        0
    ]
    kit = source.kit = {
        tag: group(js, tag)[2]
        for tag in {v["camera"] for v in menu.values() if v["family"] == "heavy"}
    }


def row(k):
    g = menu[k]
    track = kit[g["camera"]]["tracks"][k]
    events = clips[k].get("extras", {}).get("events30", [])
    return dict(
        g,
        clip=k,
        held=track["held"],
        template=k,
        folder="heavy",
        events=events,
        event=events[-1] if events else 0,
    )


def mesh(r):
    return hull(kit[r["camera"]]["parts"][r["held"]])


def station(q):
    return mv(tr(q["rotation"]), fk(q, b, "Right")["RightHand"][1] - q["origin"])[:, 1]


def elevation(q, v):
    return q["origin"][:, 1] + (q["rotation"][:, 1] @ v.T).min(1)


def interpolate(a, z, blend):
    return a + (z - a) * blend[:, None]


def slerp(a, z, blend):
    turn = R.from_matrix(z @ tr(a)).as_rotvec()
    return R.from_rotvec(turn * blend[:, None]).as_matrix() @ a


def leg(q, side):
    A = matrix(q["Root"]) @ matrix(q["Hips"])
    pt = q["hip"]
    parent = "Hips"
    for suffix in ["UpperLeg", "LowerLeg", "Foot"]:
        joint = side + suffix
        pt = pt + A @ (b[parent][:3, :3].T @ (b[joint][:3, 3] - b[parent][:3, 3]))
        A = A @ matrix(q[joint])
        parent = joint
    return pt, A


def carry(q, r, v, weight=1):
    # Counterpitch about the shoulder girdle leaves the grip down by the hip.
    # The two hands keep their measured stations even as the sword trails.
    w = r["held"]
    drag = w in ("sword", "blade")
    run = r["mode"] == "run"
    t = q["time"] * 30
    target = (31 if run else 21) - (3 if w in ("spear", "banner") else 0)
    target += 1.6 * np.sin(4 * np.pi * t / (22 if run else 36))
    pitch = (target - lean(q)) * 1.24 * weight
    transform(q, b, rot("x", pitch))
    looks(q, b, 0 * t, -0.86 * pitch)
    if drag:
        # Tip the blade about the grip. A shoulder counter-rotation would
        # push the rear of the right upper arm into the chest in the run.
        axis = q["rotation"][:, :, 1]
        down = unit(np.c_[axis[:, 2], t * 0, -axis[:, 0]])
        target = 0.0006 + np.maximum(0, elevation(q, v) - 0.0006) * (1 - weight)
        move = (
            np.broadcast_to(np.array([-0.025, 0, 0.011]), q["origin"].shape)
            * np.broadcast_to(weight, t.shape)[:, None]
        )
        for i in range(5):
            correction = (elevation(q, v) - target) / np.sqrt(
                np.maximum(0.14, 1.038**2 - q["origin"][:, 1] ** 2)
            )
            A = R.from_rotvec(down * correction[:, None]).as_matrix()
            floor = 0.0006 - ((A @ q["rotation"])[:, 1] @ v.T).min(1)
            place(
                q,
                t * 0,
                A,
                move if i == 0 else np.zeros_like(move),
                floor,
                0.17 * weight if i == 0 else None,
            )
        return q
    counter = (
        1
        if w == "spear" or (w == "banner" and r["adventure"])
        else 0.15
        if w in ("staff", "scythe")
        else 0.36
    )
    change = rot("x", -pitch * counter)
    shoulders = sum(fk(q, b, s)[s + "UpperArm"][1] for s in SIDES) * 0.5
    offset = shoulders + mv(change, q["origin"] - shoulders) - q["origin"]
    floor = -((change @ q["rotation"])[:, 1] @ v.T).min(1)
    place(q, t * 0, change, offset, floor)
    return q


def stance(q, horse, chop):
    # A real step rather than skating the ankles apart during impact.
    # First open the back foot, then drive the lead foot out and plant it.
    t = q["time"] * 30
    z = np.zeros_like(t)
    load = step(t, 12, 31) - step(t, 44, 60)
    hip = q["hip"].copy()
    hip[:, 0] += 0.029 * (step(t, 1, 6) - step(t, 9, 17))
    if horse:
        hip[:, 0] *= 1 - 0.86 * load
        hip[:, 2] *= 1 - 0.63 * load
    else:
        hip[:, 2] += (0.112 if chop else 0.13) * load
        hip[:, 0] += 0.041 * load
    if not chop:
        hip[:, 1] -= 0.115 * load + 0.022 * (step(t, 31, 36) - step(t, 37, 44))
    c = dict(hip=hip, time=q["time"], roll=z)
    for sign, side in [(1, "Left"), (-1, "Right")]:
        t0, t1, t2, t3 = (15, 27, 46, 54) if sign > 0 else (4, 14, 54, 63)
        moved = step(t, t0, t1) - step(t, t2, t3)
        ankle, axis = leg(q, side)
        x, forward = (0.36, 0.012) if horse else (0.164, 0.337)
        dst = np.c_[z + sign * x, z + 0.145, z + sign * forward]
        pos = interpolate(ankle, dst, moved)
        pos[:, 1] += (0.085 if sign == 1 else 0.052) * 4 * moved * (1 - moved)
        c[str(sign)] = pos
        toe = sign * (31 if horse else 9 if sign > 0 else 35)
        c["foot" + str(sign)] = slerp(
            axis @ b[side + "Foot"][:3, :3].T, rot("y", z + toe), moved
        )
    lower = solve_legs(c, b)
    lower.update(
        hip=hip,
        Hips=quat(np.broadcast_to(b["Hips"][:3, :3], (len(t), 3, 3))),
        Root=quat(rot("x", z)),
    )
    transform(q, b, rot("x", z), lower)
    return q


def impact_clock(q, e, sweep):
    # The reference sweep stalls momentarily but carries across the target.
    # A downward blow has a longer compression before taking the load again.
    t = q["time"] * 30
    f = t - e
    advance = (
        {
            -16: -16,
            -9: -10,
            -5: -6.3,
            -2: -2.7,
            -0.25: -0.30,
            0: 0,
            1: 0.20,
            1.75: 0.50,
            4: 3.85,
            9: 9,
            15: 15,
        }
        if sweep
        else {
            -16: -16,
            -9: -10,
            -5: -6.0,
            -2: -2.6,
            -0.25: -0.30,
            0: 0,
            1: 0.22,
            2.5: 1.25,
            5: 4,
            10: 10,
            15: 15,
        }
    )
    u = np.where((f >= -16) & (f <= 15), e + curve(f, advance), t)
    assert np.min(np.diff(u)) > 0
    return retime(q, u, t)


def slide_grip(q, r, v):
    # The rear wrist stays fixed. Delay the front wrist until acceleration,
    # then use the fitted recovery slide after contact.
    w = r["held"]
    if w not in BALANCE:
        return q
    f = q["time"] * 30 - r["event"]
    load = 1 - step(f, -10, -0.7)
    delta = (REAR + (BALANCE[w] - REAR) * load - station(q)) * (1 - step(f, 0, 1))
    axis = q["rotation"][:, :, 1]
    floor = -(q["rotation"][:, 1] @ v.T).min(1)
    follow = (
        (step(f, 0, 4) - step(f, 12, 19)) if not r["clip"].endswith("_sweep") else 0 * f
    )
    offset = -0.38 * delta[:, None] * axis + follow[:, None] * [0.0, 0.01, 0.075]
    place(q, delta, rot("x", 0 * f), offset, floor)
    return q


def connect(a, z, blend, v):
    # Solve two wrist frames in shaft coordinates. Directly mixing joint
    # angles would detach both hands during the change from drag to sweep.
    q = {k: val for k, val in a.items() if k in LOWER or k == "time"}
    for k, val in a.items():
        if k[0].isupper() and k not in q:
            q[k] = quat(slerp(matrix(val), matrix(z[k]), blend))
    M = q["rotation"] = slerp(a["rotation"], z["rotation"], blend)
    origin = q["origin"] = interpolate(a["origin"], z["origin"], blend)
    floor = 0.0005 - (M[:, 1] @ v.T).min(1)
    arms = {}
    for side in SIDES:
        frames, axial, axis, radii = [], [], [], []
        for src in (a, z):
            H, W = fk(src, b, side)[side + "Hand"]
            local = mv(tr(src["rotation"]), W - src["origin"])
            axial.append(local[:, 1].copy())
            local[:, 1] = 0
            radii.append(lengths(local))
            axis.append(unit(local))
            frames.append(tr(src["rotation"]) @ H)
        rad = unit(interpolate(*axis, blend)) * interpolate(*radii, blend)
        rad[:, 1] = axial[0] + blend * (axial[1] - axial[0])
        ref = fk(q, b, side)
        (C, _), (U, A), (F, E), (_, W) = [
            ref[side + k] for k in ("Shoulder", "UpperArm", "LowerArm", "Hand")
        ]
        arms[side] = (C, U, F, A, E, W, mv(M, rad), M @ slerp(*frames, blend))
    for _ in range(24):
        for C, U, F, A, E, W, offset, H in arms.values():
            ray = origin + offset - A
            cap = np.maximum(0.349, lengths(W - A))
            origin -= unit(ray) * np.maximum(lengths(ray) - cap, 0)
        origin[:, 1] = np.maximum(origin[:, 1], floor)
    for side, (C, U, F, A, E, W, offset, H) in arms.items():
        goal = origin + offset
        D = goal - A
        L, u, j = lengths(D), lengths(E - A), lengths(W - E)
        assert np.min(u + j - L) > 0
        pole = mv(align(W - A, D), E - A)
        pole = unit(pole - unit(D) * (pole * unit(D)).sum(1, keepdims=True))
        reach = (u * u + L * L - j * j) / (2 * L)
        elbow = A + reach * unit(D) + np.sqrt(u * u - reach * reach) * pole
        turn = basis(elbow - A, goal - elbow) @ tr(basis(E - A, W - E))
        fore = align(mv(turn, W - E), goal - elbow) @ turn @ F
        q[side + "UpperArm"] = quat(tr(C) @ turn @ U)
        q[side + "LowerArm"] = quat(tr(turn @ U) @ fore)
        q[side + "Hand"] = quat(tr(fore) @ H)
        assert np.max(lengths(fk(q, b, side)[side + "Hand"][1] - goal)) < 1e-6
    return q


def dash(q, r, v):
    t = q["time"] * 30
    if r["held"] == "spear":
        # Preserve the spear's thrust and accelerate its drive onto the plant.
        carry(q, r, v, 1 - step(t, 14, 25))
        u = curve(
            t, {0: 0, 19: 19, 26: 25, 30: 29.3, 32: 32, 33.5: 32.5, 42: 42, 66: 66}
        )
        return retime(q, u, t)
    stem = "axe_hammer_2h" if r["held"] == "hammer" else r["stem"]
    name = "chr_atk_" + stem + "_sweep"
    sweep = impact_clock(readclip(name), 35, True)
    sweep = slide_grip(sweep, row(name), v)
    u = curve(t, {0: 0, 12: 11, 21: 23, 28: 31, 32: 35, 43: 46, 66: 64})
    sweep = retime(sweep, u, t)
    transform(sweep, b, rot("x", 0 * t), q)
    if r["held"] == "banner":
        # Use a rear grip throughout the rush. The old thrust used a
        # reversed grip that would swap hand order during a sweep.
        q = readclip("chr_atk_staff_2h_dash")
        q["origin"] += q["rotation"][:, :, 1] * 0.125
    carry(q, r, v, 1 - step(t, 14, 23))
    out = connect(q, sweep, step(t, 12, 25), v)
    if r["held"] == "hammer":
        # Clear the broad hammer face through follow-through.
        w = step(t, 36, 38) - step(t, 39.5, 43)
        place(out, 0 * t, rot("x", 0 * t), w[:, None] * [0.0, 0.035, 0.024])
    if r["held"] == "blade":
        # The grip lifts outside the leg before the forward reversal.
        lift = step(t, 10, 16) - step(t, 17, 24)
        place(
            out,
            0 * t,
            rot("x", 0 * t),
            lift[:, None] * [-0.076, 0.04, 0.08],
            -((out["rotation"])[:, 1] @ v.T).min(1),
        )
    return out


def spin(q, spear):
    t = q["time"] * 30
    if spear:
        # Keep the thrust series separate. Repeat sections must join exactly.
        u = t.copy()
        for e in [*range(16, 73, 8), 82]:
            f = t - e
            local = curve(
                f, {-4: -4, -2: -2.25, -0.25: -0.36, 0: 0, 1: 0.51, 3: 3, 4: 4}
            )
            u = np.where(abs(f) <= 4, e + local, u)
        return retime(q, u, t)
    # Relative to each crossing, draw in under load and cast the edge
    # out through contact. The foot on the turn axis remains planted.
    u = t.copy()
    reach = np.zeros_like(t)
    for e, window in [(54, 9), (81, 9), (108, 9), (128, 9)]:
        f = t - e
        u += (
            step(f, -window, -4) * -0.9
            + step(f, -4, 0) * 0.9
            - step(f, 0, 2) * 0.70
            + step(f, 2, window) * 0.70
        )
        reach += (
            step(f, -window, -6) * -1 + step(f, -6, 0) * 2.2 - step(f, 0, window) * 1.2
        )
    assert np.min(np.diff(u)) > 0
    out = retime(q, u, t)
    axis = out["rotation"][:, :, 1]
    tangent = unit(np.c_[axis[:, 2], 0 * t, -axis[:, 0]])
    A = R.from_rotvec(tangent * np.radians(5.5 * reach)[:, None]).as_matrix()
    transform(out, b, A)
    looks(out, b, 0 * t, -3.3 * reach)
    return out


def land(q, r):
    # During flight or roll exit open both knees, then land astride the
    # impact line. Keep the upper chain in world space and let the body
    # recovery return to the authored stance.
    t = q["time"] * 30
    e = r["event"]
    f = t - e
    z = 0 * t
    hip = q["hip"].copy()
    home = hip[e * 4, 2]
    roll = r["mode"] == "roll"
    load = step(f, -8 if roll else -10, -0.75) - step(f, 7, 19)
    c = dict(hip=hip, time=q["time"], roll=z)
    for sign, side in [(1, "Left"), (-1, "Right")]:
        prev = leg(q, side)[0]
        pos = np.c_[z + sign * 0.346, z + 0.145, z + home + sign * 0.009]
        # Follow the airborne centre until the feet are ready to plant.
        pos[:, 1] += np.maximum(0, hip[:, 1] - (0.655 if roll else 0.459))
        pos[:, 2] += (hip[:, 2] - home) * (1 - step(f, -6, 0) + step(f, 8, 17))
        pos[:, 1] = np.maximum(pos[:, 1], prev[:, 1] * (1 - step(f, -5, 0)))
        c[str(sign)] = interpolate(hip + [sign * 0.155, -0.54, 0], pos, load)
        c["foot" + str(sign)] = rot("y", z + sign * 32)
    lower = solve_legs(c, b)
    lower["Hips"] = quat(np.broadcast_to(b["Hips"][:3, :3], (len(t), 3, 3)))
    for key in lower:
        lower[key] = quat(slerp(matrix(q[key]), matrix(lower[key]), load))
    lower.update(Root=q["Root"], hip=interpolate(q["hip"], hip, load))
    # Keep the grip and working end at their original world height.
    old = fk(q, b)["Spine"][1]
    transform(q, b, rot("x", z), lower)
    delta = old - fk(q, b)["Spine"][1]
    q["hip"] += delta
    q["origin"] += delta
    return q


def defend(q, r):
    t = q["time"] * 30
    mode = r["mode"]
    if mode == "guard":
        u = curve(t, {0: 0, 3: 2, 8: 9, 12: 12, 33: 34, 44: 43, 48: 48})
        force = step(t, 0, 9) - step(t, 34, 48)
        pitch, yaw = 4, -4
    elif mode == "block":
        u = curve(t, {0: 0, 10: 10, 12: 12, 13.5: 14.6, 16: 15.2, 26: 24, 38: 38})
        force = step(t, 11.5, 14) - step(t, 16, 30)
        pitch, yaw = -3.5, 4
    else:
        u = curve(t, {0: 0, 8: 8, 10: 10, 11.75: 13, 15: 14.5, 29: 26, 45: 45})
        force = step(t, 9.5, 12) - step(t, 14, 36)
        pitch, yaw = -5.0, 8
    out = retime(q, u, t)
    factor = {
        "axe": 1.12,
        "hammer": 1.2,
        "spear": 0.8,
        "banner": 0.91,
        "staff": 0.78,
        "scythe": 1.03,
        "sword": 1.0,
    }[r["held"]]
    transform(out, b, rot("y", yaw * factor * force) @ rot("x", pitch * factor * force))
    looks(out, b, -0.35 * yaw * force, -0.45 * pitch * force)
    return out


def build():
    load()
    OUT.mkdir(parents=True, exist_ok=True)
    rows, audit = [], []
    for k, g in menu.items():
        if g["family"] != "heavy":
            continue
        r = row(k)
        v = mesh(r)
        w = r["held"]
        if k.startswith("chr_adv_"):
            if r["mode"] not in ("run", "walk"):
                continue
            q = carry(readclip(k), r, v)
        elif k.startswith(("chr_def_", "chr_hit_")):
            q = defend(readclip(k), r)
        elif k.endswith("_dash"):
            q = dash(readclip(k), r, v)
        elif k.endswith(("_sweep", "_front", "_burst")) and r["event"] == 35:
            chop = not k.endswith("_sweep")
            q = impact_clock(readclip(k), r["event"], not chop)
            q = stance(q, chop and w in BALANCE, chop)
            q = slide_grip(q, r, v)
        elif k.endswith(("_jump", "_roll")) and k.startswith("chr_atk_"):
            q = readclip(k)
            # Preserve takeoff, flight and roll timing. The strike starts
            # near landing. Release quickly, then absorb through the knees.
            t = q["time"] * 30
            f = t - r["event"]
            delta = -0.31 * (step(f, -5, -1.5) - step(f, -1.5, 0))
            delta -= 0.42 * (step(f, 0, 1.75) - step(f, 1.75, 6))
            q = retime(q, t + delta, t)
            if w in BALANCE:
                q = land(q, r)
            if w == "banner":
                # Index the pennant upward on the round shaft for the full
                # descending take. Palm, shaft axis and spear tip stay put.
                q["rotation"] = (
                    q["rotation"] @ R.from_euler("y", 180, degrees=True).as_matrix()
                )
            q = slide_grip(q, r, v)
        elif "whirlwind" in k:
            base, _, part = k.partition("whirlwind")
            spear = w in ("spear", "banner")
            master = spin(readclip(base + "whirlwind"), spear)
            bounds = [0, 28, 52, 76, 98] if spear else [0, 54, 81, 108, 160]
            start, end = {
                "": (0, 4),
                "_start": (0, 1),
                "_loop": (1, 2),
                "_finish": (3, 4),
            }[part]
            q = {
                key: arr[4 * bounds[start] : 4 * bounds[end] + 1].copy()
                for key, arr in master.items()
            }
            q["time"] -= bounds[start] / 30
        else:
            continue
        assert all(np.isfinite(a).all() for a in q.values())
        assert len(clips[k]["channels"]) == 54
        assert np.allclose(q["time"], np.arange(len(q["time"])) / 120)
        p = OUT / (k + ".npz")
        np.savez(p, **q)
        r.update(file=p.name, source=m.digest(p), frames=(len(q["time"]) - 1) // 4)
        audit_row = summarize(
            q, b, dict(r, events=[]) if r["event"] == r["frames"] else r, v
        )
        L = lean(q)
        hand = station(q)
        i = 4 * r["event"]
        feet = leg(q, "Left")[0] - leg(q, "Right")[0]
        audit_row.update(
            lean_range_deg=[L.min(), L.max()],
            front_hand_m=[hand[0], hand[i], hand[-1]],
            stance_m=feet[i].tolist(),
            hip_at_event_m=q["hip"][i].tolist(),
            floor_max_m=elevation(q, v).max(),
        )
        audit.append(audit_row)
        rows.append(r)
        print(
            k,
            np.round(
                [
                    audit_row["floor_min_m"],
                    audit_row["floor_max_m"],
                    L.min(),
                    L.max(),
                    hand[i],
                ],
                4,
            ),
            audit_row["largest_quarter_step"][0],
            round(audit_row["largest_quarter_step"][1], 1),
            flush=True,
        )
    assert len(rows) == len({r["clip"] for r in rows})
    write(OUT / "audit.json", audit)
    write(OUT / "trial.json", rows)


if __name__ == "__main__":
    build()
