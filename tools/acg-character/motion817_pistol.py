"""Brace the two pistols on opposite sides of the sternum with lowered muzzles."""

from motion817_carry import (
    np,
    world,
    frame,
    unit,
    norm,
    mv,
    tr,
    quat,
    phase,
    ease,
    swing,
    blend,
    two_links,
    SIDES,
)
from motion816_mobile import geometry


def solve(paired, a, base, offset, sign, depth):
    from scipy.optimize import least_squares
    from motion817_carry import rot

    def pose(z):
        direction = np.array([-sign * np.cos(z[0]), np.sin(z[0]), z[1]])
        M = (
            swing(base[None, :, 1], direction[None])[0]
            @ base
            @ rot("y", np.degrees(z[2]))
        )
        fore = z[3:6] / np.linalg.norm(z[3:6])
        up = z[6:9] / np.linalg.norm(z[6:9])
        goal = a + 0.184 * up + 0.188096 * fore
        return M, goal, fore, up

    def cost(z):
        M, goal, f, u = pose(z)
        ctr = goal + M @ offset
        return np.r_[
            (ctr - [sign * (0.114 if paired else 0.006), 0.045, depth]) * [21, 18, 24],
            (f - M[:, 1]) * 3.0,
            z[1] * 14,
            z[2] * 0.24,
            (u - [sign * 0.61, -0.4, 0.5]) * 0.65,
            (np.linalg.norm(z[3:6]) - 1),
            (np.linalg.norm(z[6:9]) - 1),
            min(goal[2] - 0.12, 0) * 40,
            (z[0] + (1.28 if paired else 0.43)) * 4.5,
        ]

    trial = [
        least_squares(
            cost,
            [
                -1.2 if paired else -0.43,
                0.1,
                r,
                -sign * 0.7,
                0.1,
                0.6,
                sign * 0.6,
                -0.4,
                0.5,
            ],
            max_nfev=60,
        )
        for r in (-1, 1)
    ]
    return pose(min(trial, key=lambda r: r.cost).x)


def guard(s, k, q):
    W = world(q, s.b)
    B, c = frame(W, s.b)
    t = phase(q)
    parts = dict(zip(("Right", "Left"), geometry(s, k, q)))
    w = ease(t, 0, 12) * (1 - ease(t, t[-1] - 12, t[-1]))
    for j, d in enumerate(SIDES):
        U, a = W[d + "UpperArm"]
        L, e = W[d + "LowerArm"]
        H, p = W[d + "Hand"]
        sign = 1 - 2 * j
        carrier = B @ B[0].T
        if d not in parts:
            # The free palm braces beside the face. Retain the original reach.
            hand = swing(H[:, :, 1], p - e) @ H
            q[d + "Hand"] = quat(tr(L) @ blend(H, hand, w * 0.76))
            continue
        M, x, v = parts[d]
        mid = (v.min(0) + v.max(0)) / 2
        center = x + M @ mid
        offset = tr(H)[0] @ (center[0] - p[0])
        i = len(w) // 2
        # Keep each prop near the chest. The wrist can
        # articulate freely without changing the authored local socket.
        depth = 0.21 if j == 0 else 0.285
        turn0, goal, _, u0 = solve(
            len(parts) == 2, B[0].T @ (a[0] - c[0]), B[0].T @ H[0], offset, sign, depth
        )
        base = carrier @ H[0]
        target = blend(base, B @ turn0, w)
        old = mv(tr(B), center - c)
        start = c + carrier @ (p[0] - c[0])
        dest = c + mv(B, goal + 0.13 * (old - old[i]))
        ray = start + (dest - start) * w[:, None] - a
        ray += B[:, :, 0] * (sign * 0.045 * 4 * w * (1 - w))[:, None]
        ray = unit(ray) * np.minimum(0.369, norm(ray))
        pole = B @ u0
        u, v = two_links(
            e - a,
            p - e,
            ray,
            (carrier @ (e[0] - a[0])) * (1 - w[:, None]) + pole * 0.184 * w[:, None],
        )
        up = swing(carrier @ (e[0] - a[0]), u) @ carrier @ U[0]
        lo = swing(carrier @ (p[0] - e[0]), v) @ carrier @ L[0]
        link = s.b[d + "LowerArm"][:3, :3].T @ (
            s.b[d + "Hand"][:3, 3] - s.b[d + "LowerArm"][:3, 3]
        )
        natural = swing(target @ link, v) @ target
        lo = blend(lo, natural, w)
        q[d + "UpperArm"] = quat(tr(W[d + "Shoulder"][0]) @ up)
        q[d + "LowerArm"] = quat(tr(up) @ lo)
        q[d + "Hand"] = quat(tr(lo) @ target)


def apply(s):
    for k, r in s.menu.items():
        if (
            r.get("mode") in ("guard", "block", "parry")
            and r["family"] == "mobile"
            and r["camera"] in (605, 612)
        ):
            q = s.read(k)
            guard(s, k, q)
            s.edits[k] = q
