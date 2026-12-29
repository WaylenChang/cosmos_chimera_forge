"""Trail the greatsword on its actual tip and release it on the attack cut."""

from motion817_carry import (
    h,
    np,
    world,
    frame,
    norm,
    unit,
    tr,
    mv,
    swing,
    quat,
    R,
    hull,
    ease,
    phase,
    blend,
    grips,
    direction,
    least_squares,
    SIDES,
    two_links,
)


def orient(yaw, pitch, roll):
    return (
        R.from_euler(
            "YX", np.stack(np.broadcast_arrays(yaw, -np.pi / 2 - pitch), axis=-1)
        ).as_matrix()
        @ R.from_euler("y", roll).as_matrix()
    )


def fit(q, b, length):
    W = world(q, b)
    B, p = frame(W, b)
    i = len(p) // 2
    M = B[i]
    g = grips(q)
    hand = np.stack([g[d][1][i, :, 1] for d in SIDES])
    wrist = np.stack([g[d][0][i] for d in SIDES])
    a = np.stack([W[d + "UpperArm"][1][i] - p[i] for d in SIDES])

    def cost(z):
        c = M @ z[:3]
        A = orient(z[3], np.arcsin((c[1] + p[i, 1]) / length), z[4])
        turns = A @ R.from_euler("y", z[5:7, None]).as_matrix()
        target = c + mv(turns, wrist)
        v = target - a - direction(z[7:]) @ M.T * 0.184
        reach = norm(target - a)
        # The guard must stay outboard of the driving knee. Match the forearm
        # to each hand without changing either station or the palm radius.
        return np.r_[
            (norm(v).ravel() - 0.188096) * 2000,
            (unit(v) - mv(turns, hand)).ravel() * 1.65,
            (reach.ravel() - 0.310) * 46,
            np.minimum(reach.ravel() - 0.279, 0) * 95,
            (z[:3] - [0.0, -0.118, 0.254]) * 18,
            np.minimum(((target @ M)[:, 2] - 0.143), 0) * 75,
            np.minimum(z[2] - 0.238, 0) * 120,
            np.maximum(c[0] + 0.208, 0) * 80,
            (z[3] - 0.71) * 1.75,
            (z[4] + 0.3) * 0.28,
            z[5:7] * 0.2,
            (z[7:] - [0.23, -0.23]) * 0.5,
        ]

    result = least_squares(
        cost,
        [0, -0.12, 0.245, 0.68, -0.3, 0, 0, 0.23, -0.23],
        bounds=(
            [-0.15, -0.32, 0.17, 0.37, -3.14, -3.1, -3.1, 0.11, -1.2],
            [0.15, 0.08, 0.33, 1.16, 3.14, 3.1, 3.1, 1.2, -0.11],
        ),
        max_nfev=250,
    )
    return result.x


def drag(q, b, z, v, route=None):
    W = world(q, b)
    B, p = frame(W, b)
    t = phase(q)
    w = (
        np.ones(len(t))
        if route is None
        else 1 - ease(t, route["tick"], route["tick"] + 7)
    )
    active = w > 0
    length = v[:, 1].max()
    center = p + B @ z[:3]
    yaw = z[3] + np.arctan2(B[:, 0, 2], B[:, 0, 0]) + np.deg2rad(48)
    M = orient(yaw, np.arcsin((center[:, 1] - 0.0004) / length), z[4])
    old = q["rotation"]
    A = blend(old, M, w)
    o = q["origin"] + w[:, None] * (center - q["origin"])
    g = grips(q)
    hands = {}
    for j, d in enumerate(SIDES):
        palm, angle = g[d]
        G = A @ R.from_rotvec(w[:, None] * [0, z[j + 5], 0]).as_matrix()
        hands[d] = mv(G, palm), G @ angle
    # Project the release into reach without disturbing the trail itself.
    for _ in range(14):
        for d, (off, _) in hands.items():
            ray = o + off - W[d + "UpperArm"][1]
            o -= unit(ray) * np.maximum(0, norm(ray) - 0.3719)
        o[:, 1] = np.maximum(o[:, 1], 0.0004 - (A[:, 1] @ v.T).min(1))
    for j, d in enumerate(SIDES):
        upper, lower, palm = [d + suffix for suffix in ("UpperArm", "LowerArm", "Hand")]
        U, a = W[upper]
        L, e = W[lower]
        _, x = W[palm]
        off, H = hands[d]
        goal = o + off - a
        # A circle in the shoulder plane gives the exact two-link hinge.
        G = mv(tr(B), goal)
        radius = norm(G[:, :2]).ravel()
        theta = np.arctan2(G[:, 0], -G[:, 1])
        cosine = (norm(goal).ravel() ** 2 + 0.184**2 - 0.188096**2) / (
            2 * 0.184 * radius
        )
        shift = np.arccos(np.clip(cosine, -1, 1))
        u = direction(theta + shift)
        v2 = direction(theta - shift)
        sign = np.where((u @ direction(z[7:])[j]) > (v2 @ direction(z[7:])[j]), 1, -1)
        pole = mv(B, direction(theta + sign * shift))
        axis = unit(goal)
        src = unit(e - a - axis * ((e - a) * axis).sum(1, keepdims=True))
        end = unit(pole - axis * (pole * axis).sum(1, keepdims=True))
        angle = np.unwrap(
            np.arctan2((axis * np.cross(src, end)).sum(1), (src * end).sum(1))
        )
        angle -= 2 * np.pi * round(angle[np.flatnonzero(w > 0.9999)[-1]] / (2 * np.pi))
        guide = mv(R.from_rotvec(axis * (angle * w)[:, None]).as_matrix(), src)
        u, v2 = two_links(e - a, x - e, goal, guide)
        up = swing(e - a, u) @ U
        lo = swing(x - e, v2) @ L
        q[upper][active] = quat(tr(W[d + "Shoulder"][0]) @ up)[active]
        q[lower][active] = quat(tr(up) @ lo)[active]
        q[palm][active] = quat(tr(lo) @ H)[active]
    q["origin"][active] = o[active]
    # Turn the guard away from the driving knee. Preserve both axial grips.
    edge = R.from_rotvec(w[:, None] * [0, np.deg2rad(72), 0]).as_matrix()
    q["rotation"][active] = (A @ edge)[active]


def apply(s):
    h.b = h.source.b = s.b
    for mode in ("walk", "run", "sneak"):
        k = "chr_adv_sword_2h_" + mode
        v = hull(s.kit(499)["parts"][s.track(k)["held"]])
        q = s.edits[k]
        z = fit(q, s.b, v[:, 1].max())
        drag(q, s.b, z, v)
        for name, route in s.routes.items():
            if route["from"] != k:
                continue
            r = s.edits[name]
            drag(r, s.b, z, v, route)
            start = 4 * route["offset"]
            count = 4 * route["tick"] + 1
            for bone in r:
                if bone != "time":
                    r[bone][:count] = q[bone][start : start + count]
            if name == "chr_atk_sword_2h_dash":
                from motion816_heavy import pulse, solve, arms

                # Pass the guard in front of the body as the point lifts.
                u = pulse(phase(r), 25, 3)
                B, _ = frame(world(r, s.b), s.b)
                center = sum(x[-1] for x in arms(r).values()) * 0.5
                center += u[:, None] * (B @ np.array([0, 0, 0.055]))
                solve(r, r["rotation"], center, grips(r), u > 0, v, cap=0.371)
