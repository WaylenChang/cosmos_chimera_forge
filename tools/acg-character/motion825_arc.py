"""Two-handed sweep. Work in metres on the original rig and physical props."""

import numpy as np
from scipy.ndimage import gaussian_filter1d as smooth, minimum_filter1d
from motion810_blades import align_arm, swing
from motion821_arms import rotation, ramp
from motion822_solve import quat
from motion822_body import SIDES, norm, dot, tr, mv, unit, world, read_pose
from motion797_floor import hull
from motion810_grips import tool
from motion824_clock import _continuous
from motion824_arms import solve
from motion824_find import data
from motion809_heavy import point

UP = np.array([0.0, 1.0, 0.0])
G = 9.81
GAP = 0.0006


def sweeps(s):
    names = [
        k for k, r in s.menu.items() if r["family"] == "heavy" and "橫掃" in r["label"]
    ]
    assert len(names) == 57 and "chr_atk_spear_2h_dash" not in names
    return names


def shape(s, k):
    r = s.menu[k]
    track = s.track(k)
    v = hull(s.kit(r["camera"])["parts"][track["held"]])
    return v, point(dict(r, held=track["held"]), v)


def lower(pos, M, v):
    return pos[:, 1] + (M[:, 1] @ v.T).min(1)


def turn(t, right, lateral):
    # The pelvis leads. Load away from the cut before unwinding through the target.
    sign = -1 if right else 1
    wind = 12 if right else 18 if lateral else 3
    cast = 34 if right else 13 if lateral else 2
    load = ramp((t + 15) / 10)
    follow = 1 - ramp((t - 9) / 14)
    # Match the derivatives across the hit instead of pausing in front.
    base = min(wind, cast)
    yaw = (
        sign
        * load
        * follow
        * (
            base * (2 * ramp((t + 5) / 10) - 1)
            - (wind - base) * (1 - ramp((t + 6) / 6))
            + (cast - base) * ramp(t / 7)
        )
    )
    hips = sign * load * follow * (-16 + 39 * ramp((t + 7) / 12))
    return np.radians(yaw), np.radians(hips)


def brace(q, W, hip_angles):
    # Preserve the animated foot transforms. Taper the pelvic lead before a
    # straight support leg would need to stretch beyond its bind length.
    H, B = W["Hips"]
    legs = []
    scale = np.ones(len(B))
    for side in SIDES:
        u, shin_name, f = [side + n for n in ("UpperLeg", "LowerLeg", "Foot")]
        U, A = W[u]
        L, K = W[shin_name]
        F, P = W[f]
        limit = np.maximum(norm(P - A), norm(A - K) + norm(K - P) - 0.0015)
        for _ in range(9):
            a = B + mv(rotation(UP, hip_angles * scale), A - B)
            scale[norm(P - a) > limit + 1e-8] *= 0.55
        legs.append((u, shin_name, f, U, A, L, K, F, P))
    scale[scale < 0.01] = 0
    scale = np.minimum(scale, smooth(minimum_filter1d(scale, 15), 5))
    Y = rotation(UP, hip_angles * scale)
    q["Hips"] = quat(tr(W["Root"][0]) @ Y @ H)
    for u, shin_name, f, U, A, L, K, F, P in legs:
        a = B + mv(Y, A - B)
        ray = unit(P - a)
        d = norm(P - a)
        b, c = norm(K - A), norm(P - K)
        along = (b * b - c * c + d * d) / (2 * d)
        pole = mv(swing(P - A, P - a), K - A)
        pole = unit(pole - ray * dot(pole, ray)[:, None])
        knee = (
            ray * along[:, None]
            + pole * np.sqrt(np.maximum(0, b * b - along * along))[:, None]
        )
        thigh = swing(K - A, knee) @ U
        shin = swing(P - K, P - a - knee) @ L
        q[u] = quat(tr(Y @ H) @ thigh)
        q[shin_name] = quat(tr(thigh) @ shin)
        q[f] = quat(tr(shin) @ F)
    return Y @ H


def contact(jump):
    return 8.75 if jump else 7.75


def falling(t, land, height):
    # Integrate constant vertical acceleration until the last fraction of a
    # tick. Arrest the normal component at the floor. No vertical rebound.
    duration = 30 * np.sqrt(2 * height / G)
    w = 1.25
    start = land - duration - w / 2
    x = np.maximum(t - start, 0)
    prev = duration - w / 2
    z = np.clip((x - prev) / w, 0, 1)
    free = height - 0.5 * G * (x / 30) ** 2
    # Hermite landing at rest with the incoming velocity.
    h = height - 0.5 * G * (prev / 30) ** 2
    return GAP + np.where(
        x < prev,
        free,
        h * (1 - z) ** 2 * (1 + 2 * z) - w * G * prev / 900 * z * (1 - z) ** 2,
    )


def sweep(s, k, *, clearance=True):
    src = read_pose(s, k)
    W = world(src, s.b)
    q = {n: v.copy() for n, v in src.items()}
    track = s.track(k)
    tool(q, track)
    P, M = q.pop("origin"), q.pop("rotation")
    v, edge = shape(s, k)
    stem = track["held"]
    (event,) = s.clips[k]["extras"]["events30"]
    t = q["time"] * 30 - event
    assert len(t) == 4 * round(q["time"][-1] * 30) + 1
    jump = "_jump_" in k
    dash = k.endswith("dash")
    right = k.endswith(("_r", "_right"))
    lateral = right or k.endswith(("_l", "_left"))
    land = contact(jump)
    yaw, hip = turn(t, right, lateral)
    weight = ramp((t + (12 if dash else 13)) / (6 if dash else 7))
    recover = ramp((t - land - 1) / (8 if lateral and "_roll_" not in k else 10))
    power = weight * (1 - recover)
    yaw *= ramp((t + 13) / 6)
    hip *= ramp((t + 13) / 6)
    Y = rotation(UP, yaw)
    spine = W["Spine"][1]
    center = sum(W[side + "Hand"][1] for side in SIDES) * 0.5
    shoulder = sum(W[side + "UpperArm"][1] for side in SIDES) * 0.5
    pivot = center + 0.34 * (shoulder - center)
    axis = unit(np.cross(UP, P + M @ edge - pivot))
    profile = {
        "hammer": 1.10,
        "axe": 1.22,
        "scythe": 1.38,
        "spear": 1.34 if lateral else 1.53,
        "banner": 1.44,
        "staff": 1.42,
    }
    height = profile.get(stem, 1.55) + (0.49 if jump else 0)
    head = v[v[:, 1] > 0.58 * v[:, 1].max()]
    fall = falling(t, land, height)
    r = 0.62 if lateral else 0.28
    push = 0.12 if lateral else 0.0
    extend = 0.0
    # The low running stance needs more torso participation so the near
    # hand clears the ribs. Carry the bent scythe shaft past the lead knee.
    if clearance:
        if dash and stem in ("hammer", "axe"):
            r = 0.45
        moving_scythe = stem == "scythe" and (jump or "_roll_" in k)
        across_knee = stem == "axe" and k.endswith(("_roll_left", "_jump_left"))
        if moving_scythe or across_knee:
            r, push, extend = 0.55, 0.0, 0.05
    hands = []
    for side in SIDES:
        A, E, F = [W[side + n][1] for n in ("UpperArm", "LowerArm", "Hand")]
        hands.append((A, F, np.maximum(norm(F - A), norm(A - E) + norm(E - F) - 0.005)))

    def cast(angle):
        pitch = rotation(axis, angle * r)
        wrist = rotation(axis, angle * (1 - r))
        away = W["UpperChest"][0][:, :, 2]
        delta = (-UP * push + extend * away) * np.maximum(0, angle)[:, None]
        # Slide both hand targets together if one arm approaches full extension.
        arms = [(pivot + mv(wrist, F - pivot) - A, reach) for A, F, reach in hands]
        for _ in range(3):
            for d, reach in arms:
                ray = d + delta
                delta -= unit(ray) * np.maximum(norm(ray) - reach, 0)[:, None]
        origin = spine + mv(pitch, pivot - spine + mv(wrist, P - pivot) + delta)
        return pitch, wrist, delta, origin, pitch @ wrist @ M

    low = np.full(len(t), -0.82)
    high = np.full(len(t), 1.85)
    for _ in range(22):
        mid = (low + high) * 0.5
        *_, o, m = cast(mid)
        greater = lower(o, m, head) > fall
        low = np.where(greater, mid, low)
        high = np.where(greater, high, mid)
    angle = mid * power
    D, J, shift, o, m = cast(angle)
    H = brace(q, W, hip)
    rot = Y @ D
    q["Spine"] = quat(tr(H) @ rot @ W["Spine"][0])
    # Keep the gaze tracking the target while the weight carries the shoulders.
    headrot = rotation(UP, yaw * 0.58) @ rotation(axis, angle * r * 0.37)
    q["Neck"] = quat(tr(rot @ W["UpperChest"][0]) @ headrot @ W["Neck"][0])
    for side in SIDES:
        target = pivot + mv(J, W[side + "Hand"][1] - pivot) + shift
        align_arm(q, W, side, target, J)
    now = world(q, s.b)
    for side in SIDES:
        if data(now, side)[0][2][:, 1].max() > -0.0005:
            q.update(solve(now, side, 120, False, 0.7))
    from motion824_polish import release, crossing
    from motion822_body import angle as degrees

    for side in SIDES:
        now = world(q, s.b)
        F, Palm = now[side + "Hand"]
        load = degrees(Palm - now[side + "LowerArm"][1], F[:, :, 1])
        if load.max() > 122:
            release(q, now, side, 120, 4 * (event - 12))
        crossing(q, now, side, 120, 4 * (event - 12))
    # Preserve the full grip and soften the forearm torque as the planted
    # left roll transfers to recovery.
    if k.endswith("_roll_left") and stem in ("axe", "hammer", "staff"):
        from motion823_fair import relax

        relax(q, world(q, s.b), "Right", 120, False, 4 * (event - 12))
    pos = (
        spine
        + mv(Y, o - spine)
        + mv(H @ tr(W["Hips"][0]), spine - W["Hips"][1])
        - (spine - W["Hips"][1])
    )
    orient = Y @ m
    outside = (t <= -13) | (t >= 23)
    for n in q:
        q[n][outside] = src[n][outside]
    path = np.c_[pos, _continuous(quat(orient))]
    old = np.asarray(track["pose"])
    rate = (len(old) - 1) // (len(t) - 1)
    assert rate in (1, 2)
    if rate == 2:
        from motion824_midpoints import midpoint

        full = old.copy()
        full[::2] = path
        full[1::2, :3] = midpoint(pos)
        full[1::2, 3:] = midpoint(path[:, 3:])
        path = full
    preserve = np.repeat(outside[:-1] & outside[1:], rate).nonzero()[0]
    path[preserve] = old[preserve]
    path[-1] = old[-1]
    path[:, 3:] = _continuous(path[:, 3:])
    return q, path, dict(event=event, land=land, height=height, stem=stem)
