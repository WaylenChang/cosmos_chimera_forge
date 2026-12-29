"""Let a supported stock turn in the chest plane through defense."""

from motion817_carry import (
    np,
    R,
    least_squares,
    world,
    frame,
    mv,
    tr,
    quat,
    unit,
    norm,
    swing,
    two_links,
    mount,
    blend,
    SIDES,
    phase,
    ease,
)
from motion816_mobile import geometry
from motion817_guards import wrist


def fit(W, B, c, M, p, x, i):
    # Minimize wrist flexion at both ends of the same rigid object. The
    # barrel midpoint stays in front of the sternum, not the trigger hand.
    a = np.array([B[i].T @ (W[d + "UpperArm"][1][i] - c[i]) for d in SIDES])
    off = np.array([M[i].T @ (W[d + "Hand"][1][i] - p[i]) - x for d in SIDES])
    forward = np.array([M[i].T @ W[d + "Hand"][0][i, :, 1] for d in SIDES])

    def pose(z):
        A = R.from_euler("ZY", z[:2]).as_matrix() @ R.from_euler("Z", z[2]).as_matrix()
        u = z[6:].reshape(2, 3)
        return A, z[3:6], unit(u)

    def cost(z):
        A, v, u = pose(z)
        hand = v + off @ A.T
        elbow = a + 0.184 * u
        fore = hand - elbow
        return np.r_[
            (norm(fore)[:, 0] - 0.188096) * 450,
            ((fore / 0.188096 - forward @ A.T) * 4.5).ravel(),
            (v - [0, 0.045, 0.285]) * [13, 14, 10],
            (A[:, 2] - [0.86, 0.5, 0]) * [1.6, 1.3, 8],
            ((u - [[0.36, -0.8, 0.5], [-0.36, -0.8, 0.5]]) * 0.65).ravel(),
            (norm(z[6:].reshape(2, 3))[:, 0] - 1) * 3,
            np.maximum(0.1 - hand[:, 2], 0) * 55,
            np.minimum(elbow[:, 0] * [1, -1] - 0.105, 0) * 35,
        ]

    choices = [
        least_squares(
            cost,
            [0.5, 1.57, roll, 0, 0.045, 0.285, 0.3, -0.75, 0.6, -0.3, -0.75, 0.6],
            max_nfev=68,
        )
        for roll in (0, 2.1, -2.1)
    ]
    return pose(min(choices, key=lambda r: r.cost).x)


def guard(s, k, q, models):
    W = world(q, s.b)
    B, c = frame(W, s.b)
    M, p, v = next(geometry(s, k, q))
    x = (v.min(0) + v.max(0)) * 0.5
    i = len(c) // 2
    stem = s.menu[k]["stem"]
    if stem not in models:
        models[stem] = fit(W, B, c, M, p, x, i)
    target, ctr, poles = models[stem]
    t = phase(q)
    w = ease(t, 0, 8) * (1 - ease(t, t[-1] - 8, t[-1]))
    # Preserve recoil and parry motion at full weight in the moving chest frame.
    base = tr(B) @ M
    angle = R.from_matrix(base @ base[i].T).as_rotvec()
    kick = R.from_rotvec(0.22 * angle).as_matrix()
    start = B @ base[0]
    new = blend(start, B @ kick @ target, w)
    old = mv(tr(B), p + M @ x - c)
    ctr0 = c + B @ old[0]
    center = ctr0 + w[:, None] * (c + mv(B, ctr + 0.42 * (old - old[i])) - ctr0)
    A = new @ tr(M)
    off = {d: mv(A, W[d + "Hand"][1] - p - M @ x) for d in SIDES}
    for _ in range(14):
        for d in SIDES:
            ray = center + off[d] - W[d + "UpperArm"][1]
            center -= unit(ray) * np.maximum(norm(ray) - 0.370, 0)
    for j, d in enumerate(SIDES):
        upper, lower, palm = [d + part for part in ("UpperArm", "LowerArm", "Hand")]
        U, a = W[upper]
        L, e = W[lower]
        H, pos = W[palm]
        goal = center + off[d] - a
        pole = B @ poles[j]
        y = mv(tr(B), e - a)
        hint = (1 - w[:, None]) * (B @ y[0]) + w[:, None] * pole * 0.184
        if stem == "harpoon_reel" and d == "Left":
            hint += B[:, :, 0] * (0.36 * w * (1 - w))[:, None]
        u, v = two_links(
            e - a,
            pos - e,
            goal,
            hint,
        )
        # Transport the entry planes instead of inheriting the inverted old stock.
        carrier = B @ B[0].T
        Up = swing(carrier @ (e[0] - a[0]), u) @ carrier @ U[0]
        Lo = swing(carrier @ (pos[0] - e[0]), v) @ carrier @ L[0]
        palmRot = A @ H
        link = s.b[lower][:3, :3].T @ (s.b[palm][:3, 3] - s.b[lower][:3, 3])
        natural = swing(palmRot @ link, v) @ palmRot
        Lo = blend(Lo, natural, w)
        # Preserve exact exit handoff on all four joint channels.
        release = ease(t, t[-1] - 6, t[-1])
        Up = blend(Up, swing(np.tile(e[-1] - a[-1], (len(t), 1)), u) @ U[-1], release)
        Lo = blend(Lo, swing(np.tile(pos[-1] - e[-1], (len(t), 1)), v) @ L[-1], release)
        q[upper] = quat(tr(W[d + "Shoulder"][0]) @ Up)
        q[lower] = quat(tr(Up) @ Lo)
        q[palm] = quat(tr(Lo) @ palmRot)
    return A, center - mv(A, p + M @ x)


def apply(s):
    models = {}
    for k, r in s.menu.items():
        if r.get("mode") not in ("guard", "block", "parry") or not (
            r["camera"] in (609, 619) or r["stem"] == "harpoon_reel"
        ):
            continue
        q = s.read(k)
        A, v = guard(s, k, q, models)
        mount(s.track(k), A, v)
        s.edits[k] = q


if __name__ == "__main__":
    import motion816_stage as c
    from motion816_mobile import grip

    s = c.Study(c.STAGE)
    apply(s)
    for k, q in s.edits.items():
        W = world(q, s.b)
        peak = max(
            np.degrees(
                R.from_matrix(
                    tr(R.from_quat(q[d + name][1:]).as_matrix())
                    @ R.from_quat(q[d + name][:-1]).as_matrix()
                ).magnitude()
            ).max()
            for d in SIDES
            for name in ("LowerArm", "UpperArm", "Hand")
        )
        print(
            k,
            *(round(wrist(W, d).max(), 1) for d in SIDES),
            round(peak, 1),
            np.round(grip(q, s.menu[k], s.b), 3),
        )
