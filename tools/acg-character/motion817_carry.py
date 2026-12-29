"""Fit a shared load between two relaxed elbows in the moving chest plane."""

from motion816_stage import np
from motion816_heavy import world, h, grips, tr, mv, matrix, quat, R
from motion809_support import unit, swing
from motion815_mobile import paired
from motion815_travel import ease, phase, rot
from motion816_blades import leg
from motion797_floor import hull
from scipy.optimize import least_squares


SIDES = ("Left", "Right")
MODES = ("walk", "run", "sneak", "idle", "crouch", "jump")


def pair(r):
    return r["family"] == "heavy" or (r["family"] == "mobile" and paired(r))


def frame(W, b):
    C, p = W["UpperChest"]
    return C @ b["UpperChest"][:3, :3].T, p


def direction(a):
    return np.column_stack((np.sin(a), -np.cos(a), a * 0))


def fit(s, stem):
    """Use the actual palm pair and solve one rest carry per loadout. The
    right hand owns positive shaft stations. No virtual shoulder translation."""
    key = "chr_adv_" + stem + "_idle"
    row = s.menu[key]
    q = s.edits[key] if key in s.edits else s.read(key)
    W = world(q, s.b)
    B, p = frame(W, s.b)
    heavy = row["family"] == "heavy"
    A = q["rotation"][0] if heavy else W["LeftHand"][0][0]
    ref = B[0].T @ A
    mid = (W["LeftHand"][1][0] + W["RightHand"][1][0]) / 2
    a = np.array([B[0].T @ (W[d + "UpperArm"][1][0] - p[0]) for d in SIDES])
    x = np.array([A.T @ (W[d + "Hand"][1][0] - mid) for d in SIDES])
    H = np.array([A.T @ W[d + "Hand"][0][0, :, 1] for d in SIDES])
    center = B[0].T @ (mid - p[0])
    bow = row["camera"] == 446
    goal = (
        np.array([0.0, -0.107, 0.17])
        if heavy
        else center + [0.0, -0.12 if bow else -0.04, -0.07]
    )

    def settings(z):
        return z[:3], R.from_rotvec(z[3:6]).as_matrix() @ ref, z[6:8]

    if heavy:
        offset = np.stack([grips(q)[d][0][0] for d in SIDES])

    def cost(z):
        c, M, angle = settings(z)
        e = a + 0.184 * direction(angle)
        if heavy:
            wrap = R.from_euler("y", z[8:, None]).as_matrix()
            turns = M @ wrap
            local = mv(turns, offset)
            t = c + local - local.mean(0)
            forward = mv(turns, H)
        else:
            t = c + x @ M.T
            forward = H @ M.T
        v = t - e
        residual = [
            (np.linalg.norm(v, axis=1) - 0.188096) * 2200,
            (v / 0.188096 - forward).ravel() * 1.4,
            (c - goal) * 13,
            (angle - [0.245, -0.245]) * 1.1,
            z[3:6] * 0.42,
            np.minimum(t[:, 2] - 0.112, 0) * 65,
            np.minimum(v[:, 2] - 0.049, 0) * 40,
        ]
        if heavy:
            pitch = (
                -0.53
                if stem == "sword_2h"
                else 0.23
                if stem in ("spear_2h", "banner_2h")
                else -0.19
            )
            residual.append(z[8:] * 0.22)
            residual.append((M[:, 1] - [-0.91, pitch, 0]) * [2, 6, 3])
            residual.append([max(0.0, 0.172 - c[2]) * 38])
        return np.concatenate(residual)

    bounds = (
        [-1] * 3 + [-3.4] * 3 + [0.075, -0.84],
        [1] * 3 + [3.4] * 3 + [0.84, -0.075],
    )
    if heavy:
        bounds = (bounds[0] + [-2.1] * 2, bounds[1] + [2.1] * 2)
    result = least_squares(
        cost,
        np.r_[goal, np.zeros(3), 0.27, -0.27, np.zeros(2 if heavy else 0)],
        bounds=bounds,
        max_nfev=140,
    )
    c, M, angle = settings(result.x)
    return c, M, direction(angle), result.x[8:]


def norm(x):
    return np.linalg.norm(x, axis=1, keepdims=True)


def blend(A, B, w):
    """Retain one arc through an attack handover, even across 180 degrees."""
    d = R.from_matrix(B @ tr(A)).as_quat()
    d[0] *= 1 if d[0, -1] >= 0 else -1
    d[1:] *= np.cumprod(np.where((d[:-1] * d[1:]).sum(1) < 0, -1, 1))[:, None]
    v = d[:, :3]
    return (
        R.from_rotvec(
            unit(v) * (2 * np.arctan2(norm(v), d[:, 3:])) * w[:, None]
        ).as_matrix()
        @ A
    )


def two_links(u, v, goal, pole):
    axis = unit(goal)
    a, c = norm(u), norm(v)
    l = np.clip(norm(goal), abs(a - c) + 1e-8, a + c - 1e-9)
    z = (l * l + a * a - c * c) / (2 * l)
    up = axis * z + unit(pole - axis * (axis * pole).sum(1, keepdims=True)) * np.sqrt(
        np.maximum(0, a * a - z * z)
    )
    return up, axis * l - up


def spine(q, b, r, w, W):
    """Yaw about the straight, forward-leaning axis. Counter-rotate the legs
    and solve back to the two original ankles at each native sample."""
    D = W["Neck"][1] - q["hip"]
    pitch = np.degrees(np.arctan2(D[:, 2], D[:, 1]))
    heavy = r["family"] == "heavy"
    if r["mode"] == "jump" and heavy:
        pitch = 13 + 3 * np.sin(phase(q) * np.pi / 34)
    pitch = np.maximum(2.0, pitch)
    front = rot("x", pitch)
    parent = matrix(q["Root"])
    for i, (j, k) in enumerate(
        zip(
            ("Hips", "Spine", "Chest", "UpperChest"),
            ("Spine", "Chest", "UpperChest", "Neck"),
        )
    ):
        old, p = W[j]
        target = swing(W[k][1] - p, front[:, :, 1]) @ old
        if i and heavy:
            yaw = (
                52
                if r["stem"] in ("spear_2h", "banner_2h")
                else -48
                if r["stem"] == "sword_2h"
                else -29
            )
            # A small gait turn retains shoulder rhythm without lateral spinal bow.
            twist = (
                np.sin(phase(q) * (np.pi / 33 if r["mode"] == "run" else np.pi / 45))
                * 2
                if r["mode"] in ("walk", "run")
                else 0
            )
            target = (
                front @ rot("y", (yaw + twist) * [0, 0.38, 0.74, 1][i]) @ b[j][:3, :3]
            )
        new = blend(old, target, w)
        if j == "Hips":
            for d in SIDES:
                (_, _), (U, a), (L, e), (F, x) = leg(q, b, d)
                base = q["hip"] + mv(new @ tr(old), a - q["hip"])
                u, v = e - a, x - e
                turn = swing(x - a, x - base)
                hu, hl = two_links(u, v, x - base, mv(turn, u))
                upper = swing(mv(turn, u), hu) @ turn @ U
                lower = swing(mv(turn, v), hl) @ turn @ L
                q[d + "UpperLeg"] = quat(tr(new) @ upper)
                q[d + "LowerLeg"] = quat(tr(upper) @ lower)
                q[d + "Foot"] = quat(tr(lower) @ F)
        q[j] = quat(tr(parent) @ new)
        parent = new
    neck = W["Neck"][0]
    q["Neck"] = quat(tr(parent) @ neck)
    if heavy:
        # Follow the forward path with the head instead of turning with the shaft.
        look = front @ rot("x", -0.70 * pitch) @ b["Head"][:3, :3]
        q["Head"] = quat(tr(neck) @ blend(W["Head"][0], look, w))


def redirect(q, b, W, V, r, w, model, points):
    """One rigid frame for both hands. On long handles the palm can swivel
    around the shaft at its own station, without changing the finger wrap."""
    c, M, poles, roll = model
    heavy = "origin" in q
    B, p = frame(V, b)
    old = q["rotation"] if heavy else W["LeftHand"][0]
    new = blend(old, B @ M, w)
    mid = sum(W[d + "Hand"][1] for d in SIDES) * 0.5
    # Carry a little vertical arm movement from the original gait.
    oldB, op = frame(W, b)
    local = mv(tr(oldB), mid - op)
    ctr = p + B @ c + B[:, :, 1] * (0.22 * (local[:, 1:2] - local[:1, 1:2]))
    center = mid + w[:, None] * (ctr - mid)
    if (
        r["stem"] in ("axe_2h", "banner_2h")
        and r.get("mode") == "jump"
        and not r.get("adventure")
    ):
        center += B[:, :, 2] * (0.090 * 4 * w * (1 - w))[:, None]
    casting = r["stem"] == "staff_2h" and r["mode"] == "attack"
    if casting:
        center += B[:, :, 2] * (0.11 * 4 * w * (1 - w))[:, None]
    A = new @ tr(old)
    wrist = {}
    hand = {}
    pivot = q["origin"] if heavy else mid
    for j, d in enumerate(SIDES):
        H, x = W[d + "Hand"]
        change = new @ rot("y", np.degrees(roll[j] * w)) @ tr(old) if heavy else A
        wrist[d] = mv(change, x - pivot)
        hand[d] = change @ H
    origin = center - 0.5 * sum(wrist.values())
    if heavy:
        floor = 0.011 - (new[:, 1] @ points.T).min(1)
    for _ in range(18):
        if heavy:
            origin[:, 1] = np.maximum(origin[:, 1], floor)
        for d in SIDES:
            v = origin + wrist[d] - V[d + "UpperArm"][1]
            cap = 0.372095 - 0.006 * w[:, None]
            origin -= unit(v) * np.maximum(0, norm(v) - cap)
    for j, d in enumerate(SIDES):
        upper, lower, palm = [d + part for part in ("UpperArm", "LowerArm", "Hand")]
        U, a = V[upper]
        L, e = V[lower]
        _, x = V[palm]
        goal = origin + wrist[d] - a
        axis = unit(goal)
        trans = swing(x - a, goal)

        def plane(u):
            return unit(u - axis * (u * axis).sum(1, keepdims=True))

        src = plane(mv(trans, e - a))
        dst = plane(B @ poles[j])
        angle = np.arctan2((axis * np.cross(src, dst)).sum(1), (src * dst).sum(1))
        # Choose the nearest pole at the last common key.
        angle = np.unwrap(angle)
        angle -= (
            2 * np.pi * round(angle[np.flatnonzero(w >= 0.99999)[-1]] / (2 * np.pi))
        )
        if d == "Left" and r["stem"] == "sword_2h" and np.min(w) < 0.5:
            # The shorter arc can pass through the ribcage when unwinding
            # the trailing grip. Choose the outside route about the same ray.
            mid = np.argmin(abs(w - 0.5))
            arm = mv(R.from_rotvec(axis * (angle * w)[:, None]).as_matrix(), src)
            test, _ = two_links(e - a, x - e, goal, arm)
            local = mv(tr(B), a + test - p)
            if local[mid, 0] < 0.10 and local[mid, 2] < 0.11:
                angle -= np.sign(angle[mid]) * 2 * np.pi
        pole = mv(R.from_rotvec(axis * (angle * w)[:, None]).as_matrix(), src)
        if casting:
            outside = B @ np.array([1.0 - 2 * j, -0.45, 0.25])
            pole = unit(pole + plane(outside) * (6 * w * (1 - w))[:, None])
        u, v = two_links(e - a, x - e, goal, pole)
        Up = swing(mv(trans, e - a), u) @ trans @ U
        Lo = swing(mv(trans, x - e), v) @ trans @ L
        # Let the forearm take pronation. Preserve the bending hinge in
        # the upper arm and avoid folding the wrist around the stock.
        link = b[lower][:3, :3].T @ (b[palm][:3, 3] - b[lower][:3, 3])
        natural = swing(hand[d] @ link, v) @ hand[d]
        # At a cast the original palm can point back down the forearm.
        # Release the last shared roll about the moving limb, avoiding an
        # ambiguous swing when these two directions oppose one another.
        last = np.flatnonzero(w >= 0.99999)[-1]
        twist = R.from_matrix(natural[last] @ Lo[last].T).as_rotvec() @ unit(v)[last]
        saved = Lo
        Lo = natural.copy()
        Lo[last:] = (
            R.from_rotvec(unit(v[last:]) * (twist * w[last:, None])).as_matrix()
            @ saved[last:]
        )
        # Point the outside of the upper arm away from the bend. Distribute
        # axial roll above the elbow instead of twisting the forearm in place.
        from motion495_body import basis

        neutral = b[upper][:3, :3]
        bone = b[lower][:3, 3] - b[upper][:3, 3]
        hinge = (
            basis(u, v)
            @ basis(np.tile(bone, (len(u), 1)), np.tile([0.0, 0.0, 1.0], (len(u), 1)))[
                0
            ].T
            @ neutral
        )
        axis_u = unit(u)
        turn = R.from_matrix(hinge[last] @ Up[last].T).as_rotvec() @ axis_u[last]
        saved = Up
        Up = hinge.copy()
        Up[last:] = (
            R.from_rotvec(axis_u[last:] * (turn * w[last:, None])).as_matrix()
            @ saved[last:]
        )
        q[upper] = quat(tr(V[d + "Shoulder"][0]) @ Up)
        q[lower] = quat(tr(Up) @ Lo)
        q[palm] = quat(tr(Lo) @ hand[d])
    if heavy:
        q["origin"], q["rotation"] = origin, new
    return A, origin - mv(A, pivot)


def mount(track, A, delta):
    """Move each world track on its own clock. Leave hand-local sockets intact."""
    from motion816_stage import m

    n = len(A)
    if isinstance(track, list):
        for t, a, v in zip(track, A[::4], delta[::4], strict=True):
            t["p"] = (a @ t["p"] + v).tolist()
            t["q"] = (
                R.from_matrix(a @ R.from_quat(t["q"]).as_matrix()).as_quat().tolist()
            )
        return

    def resample(count):
        if count == n:
            return A, delta
        t = np.arange(n)
        return matrix(m.sample(t, quat(A), count, True)), m.sample(t, delta, count)

    for item in (track, *track.get("parts", {}).values()):
        if "pose" in item:
            x = np.array(item["pose"], float)
            a, v = resample(len(x))
            item["pose"] = np.c_[
                mv(a, x[:, :3]) + v, quat(a @ matrix(x[:, 3:]))
            ].tolist()
        if "nodes" in item:
            x = np.array(item["nodes"])
            a, v = resample(len(x))
            item["nodes"] = (x @ tr(a) + v[:, None, :]).tolist()


def adjust(s, k, model, points):
    r = s.menu[k]
    route = s.routes.get(k)
    base = s.menu[route["from"]] if route else r
    q = s.edits[k] if k in s.edits else s.read(k)
    t = phase(q)
    w = np.ones(len(t))
    if route:
        cut = route["tick"]
        end = min(
            [cut + 12]
            + [i - 1 for i in s.clips[k]["extras"]["events30"] if i > cut + 1]
        )
        w -= ease(t, cut, end)
    active = w > 0
    part = {b: x[active].copy() for b, x in q.items()}
    W = world(part, s.b)
    spine(part, s.b, base, w[active], W)
    V = world(part, s.b)
    if model:
        A, v = redirect(part, s.b, W, V, r, w[active], model, points)
    else:
        a, old = frame(W, s.b)
        b, new = frame(V, s.b)
        A = b @ tr(a)
        v = new - mv(A, old)
    if r["family"] == "mobile":
        move = np.tile(np.eye(3), (len(t), 1, 1))
        offset = np.zeros((len(t), 3))
        move[active], offset[active] = A, v
        mount(s.track(k), move, offset)
    for b, x in part.items():
        q[b][active] = x
    if route:
        # The exact 120 Hz common interval takes priority over independently
        # evaluated roll, angle unwrap, and support decisions at the join.
        start = route["offset"] * 4
        n = route["tick"] * 4 + 1
        parent = s.edits[route["from"]]
        for b in q:
            if b != "time":
                q[b][:n] = parent[b][start : start + n]
        if r["family"] == "mobile":
            curr, prev = (s.track(a) for a in (k, route["from"]))
            if isinstance(curr, list):
                for i, x in enumerate(curr[: route["tick"] + 1]):
                    for name in ("p", "q"):
                        x[name] = prev[route["offset"] + i][name]
            elif "pose" in curr:
                rate = (len(curr["pose"]) - 1) // (len(t) - 1)
                source = (len(prev["pose"]) - 1) // (len(parent["time"]) - 1)
                for i in range(n):
                    curr["pose"][i * rate] = prev["pose"][(start + i) * source]
    if k in ("chr_atk_staff_2h_cone", "chr_atk_staff_2h_arc", "chr_atk_staff_2h_line"):
        # The legacy cast flips its right palm almost 180 degrees on the
        # shaft. Unwind through one continuous handle-local arc instead.
        first, last = 4 * route["tick"], (12 if k.endswith("_arc") else 10) * 4
        H = world(q, s.b)
        local = tr(q["rotation"]) @ H["RightHand"][0]
        a, b = local[first], local[last]
        L = H["RightLowerArm"][0]
        M = q["rotation"] @ h.slerp(a[None], b[None], ease(t, first / 4, last / 4))
        q["RightHand"][first + 1 : last] = quat(tr(L) @ M)[first + 1 : last]
    if k in ("chr_atk_axe_2h_jump", "chr_atk_banner_2h_jump"):
        # Clear the trailing pole and axe head on the turn out of takeoff.
        from motion816_heavy import pulse, solve, arms

        B, _ = frame(world(q, s.b), s.b)
        center = sum(x[-1] for x in arms(q).values()) * 0.5
        flag = r["stem"] == "banner_2h"
        u = pulse(t, 24 if flag else 26, 5)
        M = q["rotation"]
        if flag:
            # Cant the pole outwards as it passes the ribs between ticks 24 and 25.
            M = B @ rot("y", -36 * u) @ rot("z", 25 * u) @ tr(B) @ M
        else:
            center += u[:, None] * (B @ np.array([-0.115, 0, 0.025]))
        solve(q, M, center, grips(q), u > 0, points, cap=0.369)
    if k not in s.edits:
        s.put(k, q)


def apply(s, stems=None):
    h.b = h.source.b = s.b
    targets = {}
    for k, r in s.menu.items():
        if (
            not r.get("adventure")
            or r.get("mode") not in MODES
            or r["family"] == "unarmed"
        ):
            continue
        stem = r["stem"]
        if stems and stem not in stems:
            continue
        if stem not in targets:
            points = (
                hull(s.kit(r["camera"])["parts"][s.track(k)["held"]])
                if r["family"] == "heavy"
                else None
            )
            targets[stem] = (fit(s, stem) if pair(r) else None, points)
        adjust(s, k, *targets[stem])
    for k, route in s.routes.items():
        if route["from"] in s.edits and s.menu[route["from"]]["mode"] in MODES:
            adjust(s, k, *targets[s.menu[k]["stem"]])
