"""Reshape the carry in chest coordinates and release it at shared branch cuts."""

from motion817_carry import (
    h,
    np,
    world,
    frame,
    mv,
    tr,
    matrix,
    grips,
    rot,
    unit,
    swing,
    quat,
    norm,
    R,
    hull,
    direction,
    phase,
    least_squares,
    pair,
    ease,
    redirect,
    mount,
    SIDES,
    MODES,
    two_links,
    leg,
)
from motion815_mobile import primary
from motion816_heavy import AXES


def pose(s, k):
    return s.edits[k] if k in s.edits else s.read(k)


def load_frame(s, stem):
    # Fit one carry per loadout. Keep both elbows in the chest plane while
    # opening the elbow hinge. Only rotation around a shaft is unconstrained.
    k = "chr_adv_" + stem + "_idle"
    r, q = s.menu[k], pose(s, k)
    W = world(q, s.b)
    B, p = frame(W, s.b)
    heavy = r["family"] == "heavy"
    wide = stem in AXES
    M = q["rotation"][0] if heavy else W["LeftHand"][0][0]
    ref = B[0].T @ M
    mid = sum(W[d + "Hand"][1][0] for d in SIDES) / 2
    sh = np.stack([B[0].T @ (W[d + "UpperArm"][1][0] - p[0]) for d in SIDES])
    hand = np.stack([M.T @ W[d + "Hand"][0][0, :, 1] for d in SIDES])
    if heavy:
        g = grips(q)
        wrist = np.stack([g[d][0][0] for d in SIDES])
    else:
        wrist = np.stack([M.T @ (W[d + "Hand"][1][0] - mid) for d in SIDES])
    goal = np.array(
        [0, -0.123 if wide else -0.147 if heavy else -0.205, 0.19 if heavy else 0.165]
    )
    if r["camera"] == 446:
        goal += [0.09, 0.065, 0.055]
    outward = 0.75 if wide else 0.22
    angles = np.array([outward, -outward])

    def unpack(z):
        return z[:3], R.from_rotvec(z[3:6]).as_matrix() @ ref, z[6:8]

    def error(z):
        c, A, ang = unpack(z)
        U = A @ R.from_euler("y", z[8:, None]).as_matrix() if heavy else A
        f = mv(U, hand) if heavy else hand @ A.T
        t = mv(U, wrist) if heavy else wrist @ A.T
        t = t - t.mean(0) + c
        e = sh + 0.184 * direction(ang)
        v = t - e
        reach = norm(t - sh).ravel()
        pieces = [
            (norm(v).ravel() - 0.188096) * 2600,
            (unit(v) - f).ravel() * (3.4 if r["camera"] == 446 else 1.75),
            (
                reach
                - (
                    0.318
                    if r["camera"] == 446
                    else 0.307
                    if heavy and not wide
                    else 0.343
                )
            )
            * 57,
            np.minimum(
                reach
                - (
                    0.29
                    if heavy and not wide
                    else 0.30
                    if r["camera"] == 446
                    else 0.322
                ),
                0,
            )
            * 110,
            (c - goal) * 13,
            (ang - angles) * 0.8,
            z[3:6] * 0.45,
            np.minimum(t[:, 2] - 0.123, 0) * 68,
            np.minimum(v[:, 2] - 0.065, 0) * 45,
        ]
        if heavy:
            slope = (
                0.22
                if stem in ("spear_2h", "banner_2h")
                else -0.51
                if wide
                else -0.37
                if stem == "sword_2h"
                else -0.31
            )
            if wide:
                pieces.append(np.maximum(0, ang - [1.12, 1.12]) * 110)
                pieces.append(np.minimum(0, ang + [0.93, 0.93]) * 110)
            if not wide:
                pieces.extend(
                    [
                        np.minimum(ang * [1, -1] - 0.23, 0) * 120,
                        np.minimum(t[:, 2] - 0.19, 0) * 123,
                        np.minimum(t[:, 1] + 0.18, 0) * 75,
                    ]
                )
            midline = t[0] - U[0] @ wrist[0]
            cross = midline - A[:, 1] * (midline[0] / min(-0.12, A[0, 1]))
            pieces.append(np.minimum(cross[2:3] - (0.231 if wide else 0.258), 0) * 129)
            pieces.extend(
                [
                    z[8:] * 0.15,
                    (A[:, 1] - [-0.99, slope, 0]) * [3, 21 if wide else 13, 5],
                ]
            )
        return np.concatenate(pieces)

    low = [-0.3, -0.32, 0.05, -3, -3, -3, -0.24, -1.23]
    high = [0.3, 0.1, 0.35, 3, 3, 3, 1.23, 0.24]
    if heavy:
        low.extend([-2.5] * 2)
        high.extend([2.5] * 2)
    result = least_squares(
        error,
        np.r_[goal, np.zeros(3), angles, np.zeros(2 if heavy else 0)],
        bounds=(low, high),
        max_nfev=200,
    )
    c, A, theta = unpack(result.x)
    return c, A, direction(theta), result.x[8:]


def tilt(q, b, W, r, w, short):
    # Keep the spine straight through the yaw and turn the gaze back to the path.
    D = W["Neck"][1] - q["hip"]
    old = np.degrees(np.arctan2(D[:, 2], D[:, 1]))
    mode = r["mode"]
    heavy = r["family"] == "heavy"
    if mode == "run":
        target = 43 if short else (40 if heavy else 32 if pair(r) else 23)
    elif mode == "walk":
        target = 24 if heavy else 17 if pair(r) else 12
    elif mode == "sneak":
        target = 32 if heavy else 26
    else:
        return
    pitch = np.maximum(0, target - old.mean()) * w
    turn = rot("x", pitch)
    A = turn @ W["Hips"][0]
    for d in SIDES:
        (_, _), (U, a), (L, e), (F, x) = leg(q, b, d)
        base = q["hip"] + mv(turn, a - q["hip"])
        v = swing(x - a, x - base)
        u1, u2 = two_links(e - a, x - e, x - base, mv(v, e - a))
        u = swing(mv(v, e - a), u1) @ v @ U
        l = swing(mv(v, x - e), u2) @ v @ L
        q[d + "UpperLeg"] = quat(tr(A) @ u)
        q[d + "LowerLeg"] = quat(tr(u) @ l)
        q[d + "Foot"] = quat(tr(l) @ F)
    q["Hips"] = quat(tr(matrix(q["Root"])) @ A)
    q["Neck"] = quat(
        tr(turn @ W["UpperChest"][0]) @ rot("x", 0.18 * pitch) @ W["Neck"][0]
    )


def extend(q, b, W, V, r, w, short):
    # Uncoupled hands carry their existing equipment through the elbow change.
    # Keep the original angular rhythm, opening toward an extended running arm.
    B, _ = frame(V, b)
    for j, d in enumerate(SIDES):
        upper, lower, palm = (d + n for n in ("UpperArm", "LowerArm", "Hand"))
        U, a = V[upper]
        L, e = V[lower]
        H, x = V[palm]
        u, v = e - a, x - e
        axis = unit(x - a)
        swing_w = 1 if r["mode"] == "run" else 0.52
        local = mv(tr(B), axis)
        if short:
            # Sweep the free arm back. Keep the shield ahead of the rib cage.
            shield = j == 0 and r["stem"] == "sword_shield_guard"
            pump = np.sin(phase(q) * np.pi / 9 + j * np.pi)
            local[:, 1] -= 0.75 if not shield else 0.37
            local[:, 2] += (-0.57 + 0.31 * pump) if not shield else 0.13
        elif r["family"] in ("shield", "dual"):
            local[:, 1] -= 0.55 * swing_w
            local[:, 2] -= 0.12 * swing_w
        dst = unit(mv(B, unit(local)))
        length = norm(x - a)
        out = unit(axis + (dst - axis) * w[:, None])
        reach = (
            length + np.maximum(0, (0.351 if short else 0.341) - length) * w[:, None]
        )
        roll = swing(axis, out)
        u1, v1 = two_links(u, v, out * reach, mv(roll, u))
        up = swing(mv(roll, u), u1) @ roll @ U
        M = swing(mv(roll, v), v1) @ roll
        lo = M @ L
        q[upper] = quat(tr(V[d + "Shoulder"][0]) @ up)
        q[lower] = quat(tr(up) @ lo)
        q[palm] = quat(tr(lo) @ M @ H)
        if d == primary(r):
            A = M @ H @ tr(W[palm][0])
            offset = a + u1 + v1 - mv(A, W[palm][1])
    return A, offset


def change(s, k, model, points):
    r = s.menu[k]
    route = s.routes.get(k)
    root = route["from"] if route else k
    base = s.menu[root]
    q = pose(s, k)
    t = phase(q)
    w = np.ones(len(t))
    if route:
        cut = route["tick"]
        end = min(
            [cut + 11]
            + [i - 1 for i in s.clips[k]["extras"]["events30"] if i > cut + 1]
        )
        w -= ease(t, cut, end)
    idx = w > 0
    x = {n: a[idx].copy() for n, a in q.items()}
    W = world(x, s.b)
    short = root.endswith("_run_short") or root == "chr_adv_dagger_wand_1h_run"
    tilt(x, s.b, W, base, w[idx], short)
    V = world(x, s.b)
    if model:
        # The 817E source already owns the jump turn and staff exchange.
        A, v = redirect(x, s.b, W, V, base, w[idx], model, points)
    else:
        A, v = extend(x, s.b, W, V, base, w[idx], short)
    if r["family"] == "mobile":
        move = np.tile(np.eye(3), (len(t), 1, 1))
        offset = np.zeros((len(t), 3))
        move[idx], offset[idx] = A, v
        mount(s.track(k), move, offset)
    for n, a in x.items():
        q[n][idx] = a
    if route:
        start = route["offset"] * 4
        n = route["tick"] * 4 + 1
        parent = s.edits[root]
        for name in q:
            if name != "time":
                q[name][:n] = parent[name][start : start + n]
        if r["family"] == "mobile":
            curr, prev = s.track(k), s.track(root)
            if isinstance(curr, list):
                for i, row in enumerate(curr[: route["tick"] + 1]):
                    for name in ("p", "q"):
                        row[name] = prev[route["offset"] + i][name]
            elif "pose" in curr:
                rate = (len(curr["pose"]) - 1) // (len(t) - 1)
                source = (len(prev["pose"]) - 1) // (len(parent["time"]) - 1)
                for i in range(n):
                    curr["pose"][i * rate] = prev["pose"][(start + i) * source]
    if k not in s.edits:
        s.put(k, q)


def apply(s, stems=None):
    h.b = h.source.b = s.b
    targets = {}
    selected = set()
    for k, r in s.menu.items():
        if not r.get("adventure") or r["family"] == "unarmed" or r["mode"] not in MODES:
            continue
        stem = r["stem"]
        if stems and stem not in stems:
            continue
        if r["mode"] not in ("run", "walk", "sneak") and r["family"] != "heavy":
            continue
        if stem not in targets:
            v = (
                hull(s.kit(r["camera"])["parts"][s.track(k)["held"]])
                if r["family"] == "heavy"
                else None
            )
            targets[stem] = (load_frame(s, stem) if pair(r) else None, v)
        change(s, k, *targets[stem])
        selected.add(k)
    for k, route in s.routes.items():
        if route["from"] in selected:
            change(s, k, *targets[s.menu[k]["stem"]])
