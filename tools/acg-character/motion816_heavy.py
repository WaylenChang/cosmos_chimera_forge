"""Restore 815F carrier continuity and moving hand stations on the two-hand rig."""

from motion815_heavy import (
    saved,
    h,
    grips,
    np,
    tr,
    mv,
    fk,
    matrix,
    quat,
    ease,
    world,
    align_arm,
    pulse,
)
from motion814_heavy import arms, chest, unit, R, smooth
from motion815_heavy_roll import geometry
from motion815_travel import phase

BONES = tuple(s + part for s in h.SIDES for part in ("UpperArm", "LowerArm", "Hand"))
AXES = ("axe_hammer_2h", "axe_2h")
RODS = ("banner_2h", "staff_2h", "spear_2h", "scythe")


def solve(q, M, center, sockets, mask, v, cap=0.368):
    """Project a single moving handle into both reach spheres and above ground."""
    W = world(q, h.b)
    arms = {s: W[s + "UpperArm"][1] for s in h.SIDES}
    off = {s: mv(M, p) for s, (p, _) in sockets.items()}
    o = center - 0.5 * sum(off.values())
    floor = 0.013 - (M[:, 1] @ v.T).min(1)
    from scipy.ndimage import maximum_filter1d

    lift = np.maximum(floor - o[:, 1], 0)
    o[:, 1] += smooth(maximum_filter1d(lift, 9), 3)
    for _ in range(20):
        o[:, 1] = np.maximum(o[:, 1], floor)
        for s in h.SIDES:
            d = o + off[s] - arms[s]
            o -= unit(d) * np.maximum(h.lengths(d) - cap, 0)
    result = dict(q, rotation=M, origin=o)
    for s, (p, F) in sockets.items():
        align_arm(result, W, s, o + off[s], M @ F @ tr(W[s + "Hand"][0]))
    for k in (*BONES, "origin", "rotation"):
        q[k][mask] = result[k][mask]


def carry(q, stem, mode, v):
    t = phase(q)
    C, B = chest(q)
    old = grips(q)
    sock = saved(stem)
    # Express the same palm frames using the travelling handle roll.
    turns = [F @ sock[s][1].T for s, (p, F) in old.items()]
    change = h.slerp(*turns, t * 0 + 0.5)
    M = q["rotation"] @ change
    center = 0.5 * sum(x[-1] for x in arms(q).values())
    if mode == "roll":
        w = 1 - ease(t, 22, 39)
        M = h.slerp(q["rotation"], M, w)
        sockets = {}
        for s, (p, F) in old.items():
            a, H = sock[s]
            # Grip changes on the handle surface, never through its center.
            from motion807_heavy import rot

            angle = np.arctan2(a[0], a[2]) - np.arctan2(p[:, 0], p[:, 2])
            angle = np.angle(np.exp(1j * angle))
            offset = mv(rot("y", np.degrees(angle * w)), p)
            offset[:, 1] += (a[1] - p[:, 1]) * w
            sockets[s] = offset, h.slerp(F, H, w)
    else:
        w = (
            1 - ease(t, 42, 47)
            if mode == "roll_forward"
            else ease(t, 1, 6) * (1 - ease(t, 49, 54))
        )
        sockets = {s: (np.tile(p, (len(t), 1)), F) for s, (p, F) in sock.items()}
    if stem == "banner_2h" and mode != "roll":
        u = t if mode == "roll_forward" else 48 - t
        # Remove the shortest-arc switch at the inversion in chest space.
        span = (u > 25) & (u < 42)
        for x in (M, center, *[q[k] for k in BONES]):
            i, j = np.flatnonzero(span)[[0, -1]] + [-1, 1]
            weight = ease(t, t[i], t[j])[i : j + 1]
            if x is center:
                loc = mv(tr(B), x - C)
                x[i : j + 1] = C[i : j + 1] + mv(
                    B[i : j + 1], loc[i] + (loc[j] - loc[i]) * weight[:, None]
                )
            else:
                L = tr(B) @ x if x is M else matrix(x)
                curve = h.slerp(L[i : i + 1], L[j : j + 1], weight)
                x[i : j + 1] = B[i : j + 1] @ curve if x is M else quat(curve)
    # Lift the long head through inversion by pitching the shaft, keeping
    # the load in front of the shoulders instead of lifting into the chest.
    u = t if mode != "roll_backward" else 48 - t
    if stem in ("banner_2h", "scythe"):
        from motion807_heavy import rot
        from motion814_heavy import swing

        gain = pulse(u, 15, 11)
        M = M @ rot("y", (-24 if stem == "banner_2h" else 30) * gain)
        if stem == "banner_2h":
            ray = M[:, :, 1]
            M = swing(ray, unit(ray + gain[:, None] * [0, 0.31, 0])) @ M
    if stem in AXES:
        center += B[:, :, 2] * (0.080 * pulse(u, 30, 10))[:, None]
    solve(q, M, center, sockets, w > 0, v)
    return q


def local(q, stem, start, end, sigma, v):
    """Smooth the handle about the moving chest. Refit the two palms after the turn."""
    t = phase(q)
    w = ease(t, start, start + 4) * (1 - ease(t, end - 4, end))
    C, B = chest(q)
    M = q["rotation"]
    center = 0.5 * sum(x[-1] for x in arms(q).values())
    local = tr(B) @ M
    target = B @ matrix(smooth(quat(local), sigma))
    turn = h.slerp(M, target, w)
    goal = h.interpolate(center, C + mv(B, smooth(mv(tr(B), center - C), sigma)), w)
    old = grips(q)
    for k in BONES:
        x = matrix(q[k])
        q[k] = quat(h.slerp(x, matrix(smooth(quat(x), sigma)), w))
    solve(q, turn, goal, old, w > 0, v)


def slide(q, stem, event, v):
    t = phase(q)
    channel = ease(t, event - 12, event - 1) * (1 - ease(t, event + 5, event + 16))
    anchor = ease(t, event - 16, event - 6) * (1 - ease(t, event + 6, event + 19))
    sockets = grips(q)
    p = sockets["Left"][0]
    p[:, 1] += (-0.28 - p[:, 1]) * anchor
    p = sockets["Right"][0]
    p[:, 1] += (-0.144 - p[:, 1]) * channel
    center = 0.5 * sum(x[-1] for x in arms(q).values())
    if event == 35 and stem == "axe_hammer_2h":
        center += chest(q)[1][:, :, 2] * (0.055 * pulse(t, 25, 7))[:, None]
    solve(
        q,
        q["rotation"],
        center,
        sockets,
        anchor > 0,
        v,
        cap=0.37145 - 0.018 * anchor[:, None],
    )


def bridge(q, start, end, v):
    """Follow a single arc between two poses. Choose its sign once for both arms."""
    i, j = start * 4, end * 4
    C, B = chest(q)
    S = grips(q)
    t = phase(q)
    mask = (t > start) & (t < end)
    w = ease(t, start, end)
    pivot = sum(x[-1] for x in arms(q).values()) * 0.5
    loc = mv(tr(B), pivot - C)
    mid = C + mv(B, loc[i] + w[:, None] * (loc[j] - loc[i]))
    L = tr(B) @ q["rotation"]
    turn = B @ h.slerp(L[i : i + 1], L[j : j + 1], w)
    for k in BONES:
        a = matrix(q[k])
        q[k][mask] = quat(h.slerp(a[i : i + 1], a[j : j + 1], w))[mask]
    solve(q, turn, mid, S, mask, v, cap=0.363)


def bend(q, start, end, strength):
    """Swivel each elbow on its reach circle. Preserve hands and shoulders in world space."""
    t = phase(q)
    w = ease(t, start, start + 5) * (1 - ease(t, end - 5, end))
    for s, (a, e, x) in arms(q).items():
        F = fk(q, h.b, s)
        U, L, H = [F[s + name][0] for name in ("UpperArm", "LowerArm", "Hand")]
        axis = unit(x - a)
        old = unit(e - a - axis * ((e - a) * axis).sum(1, keepdims=True))
        hand = H[:, :, 1]
        goal = unit(-hand + axis * (hand * axis).sum(1, keepdims=True))
        delta = np.arctan2((axis * np.cross(old, goal)).sum(1), (old * goal).sum(1))
        theta = np.degrees(np.arccos(np.clip((unit(x - e) * hand).sum(1), -1, 1)))
        u = smooth(delta * ease(theta, 35, 95), 6) * w * strength
        turn = R.from_rotvec(axis * u[:, None]).as_matrix()
        q[s + "UpperArm"] = quat(tr(F[s + "Shoulder"][0]) @ turn @ U)
        q[s + "Hand"] = quat(tr(turn @ L) @ H)


def release_elbow(q, s, center, degrees):
    """Keep the elbow outside the head or trunk through the loaded pose."""
    a, _, x = arms(q)[s]
    F = fk(q, h.b, s)
    U, L, H = [F[s + name][0] for name in ("UpperArm", "LowerArm", "Hand")]
    angle = np.deg2rad(degrees) * pulse(phase(q), center, 6)
    turn = R.from_rotvec(unit(x - a) * angle[:, None]).as_matrix()
    q[s + "UpperArm"] = quat(tr(F[s + "Shoulder"][0]) @ turn @ U)
    q[s + "Hand"] = quat(tr(turn @ L) @ H)


def apply(s):
    h.b = h.source.b = s.b
    for stem, v in geometry().items():
        adv = "chr_adv_" + stem + "_"
        atk = "chr_atk_" + stem + "_"
        updates = {}

        def use(key):
            if key not in updates:
                updates[key] = s.read(key)
            return updates[key]

        for key, mode in (
            (adv + "roll_forward", "roll_forward"),
            (adv + "roll_backward", "roll_backward"),
            (atk + "roll", "roll"),
        ):
            carry(use(key), stem, mode, v)
        for name in (*BONES, "rotation", "origin"):
            updates[atk + "roll"][name][:85] = updates[adv + "roll_forward"][name][:85]
        # A backward attack formerly swapped directly to the travel stations
        # at the shared tick despite a different handle position on the roll.
        base = updates[adv + "roll_backward"]
        q = use(atk + "roll_backward")
        for name in (*BONES, "rotation", "origin"):
            q[name][:137] = base[name][:137]
        bridge(q, 34, 46, v)
        local(q, stem, 29, 48, 4, v)
        bend(q, 34, 60, 0.6)
        if stem in AXES + ("sword_2h", "spear_2h", "banner_2h"):
            q = use(atk + "jump_right")
            bridge(q, 19, 32, v)
            local(q, stem, 18, 34, 4, v)
            bend(q, 18, 45, 0.6)
        if stem in ("spear_2h", "banner_2h"):
            local(use(atk + "jump_backward"), stem, 18, 34, 5, v)
        for side in ("left", "right"):
            if (
                stem not in RODS + AXES
                or (stem == "axe_2h" and side == "right")
                or (stem == "banner_2h" and side == "left")
            ):
                continue
            free = adv + ("roll" if side == "left" else "roll_right")
            cut = atk + "roll_" + side
            for key in (free, cut):
                q = use(key)
                local(
                    q,
                    stem,
                    5,
                    41,
                    9 if stem == "banner_2h" and side == "right" else 5,
                    v,
                )
                bend(q, 6, 40, 0.6)
                if stem == "banner_2h" and side == "right":
                    release_elbow(q, "Right", 15, 30)
            for name in (*BONES, "rotation", "origin"):
                updates[cut][name][:85] = updates[free][name][:85]
        if stem in AXES:
            for part in (
                "rise",
                "sneak_rise",
                "sweep_l",
                "sweep_r",
                "jump_left",
                "jump_right",
                "jump_backward",
                "roll_left",
                "roll_right",
                "roll_backward",
            ):
                key = atk + part
                q = use(key)
                (event,) = s.clips[key]["extras"]["events30"]
                slide(q, stem, event, v)
                bend(q, event - 16, event + 20, 0.8)
                if stem == "axe_hammer_2h" and part in ("rise", "sneak_rise"):
                    release_elbow(q, "Left", 25.75, -14)
        for k, q in updates.items():
            s.put(k, q)
