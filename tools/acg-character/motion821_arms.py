"""Continuous elbow planes on the grip circle. Distances are in rig metres."""

from copy import deepcopy
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation
from motion810_blades import world, mv, tr, unit, matrix, quat, swing
from motion817_guards import dot

SIDES = ("Left", "Right")
LIMBS = [s + p for s in SIDES for p in ("UpperArm", "LowerArm", "Hand")]


def ramp(x):
    v = np.clip(x, 0, 1)
    return v**3 * (10 + v * (-15 + 6 * v))


def rotation(axis, angle):
    return Rotation.from_rotvec(axis * angle[:, None]).as_matrix()


def edges(t, duration=11):
    return 1 - ramp(t / duration), 1 - ramp((t[-1] - t) / duration)


def phase_wheel(s):
    # At tick 12 of the 16-tick airborne loop both elbows are below the
    # shoulder. Start + finish retains exactly one turn. Each optional loop
    # contributes one further turn. Preserve the two impact clocks per turn.
    meta = {}
    for suffix in ("", "_short"):
        a, b, c = [
            "chr_atk_dual_flurry_" + p + suffix for p in ("start", "loop", "finish")
        ]
        start, loop, end = [s.read(k) for k in (a, b, c)]
        assert [len(q["time"]) for q in (start, loop, end)] == [85, 65, 137]
        for k, q, ticks, ev in (
            (a, start, 33, [25, 33]),
            (b, loop, 16, [8, 16]),
            (c, end, 38, [12, 12]),
        ):
            out = {"time": np.arange(4 * ticks + 1) / 120}
            for key in q:
                if key == "time":
                    continue
                p = loop[key]
                travel = p[-1] - p[0] if key == "hip" else 0
                if k == a:
                    v = np.concatenate([start[key], p[1:49]])
                elif k == b:
                    v = np.concatenate([p[48:], p[1:49] + travel])
                else:
                    v = np.concatenate([p[48:-1], end[key]])
                out[key] = v
            assert k not in s.edits
            s.edits[k] = out
            extras = s.clips[k]["extras"]
            meta[k] = dict(original=deepcopy(extras), ticks=ticks, events=ev)
            extras.update(events30=ev, eventFrame30=ev[0], eventSeconds=ev[0] / 30)
    return meta


def sling(q, W, s, k, t):
    # A high carry cannot be corrected by rotating about the line from
    # shoulder to wrist. Transport the full assembly with the loaded arm.
    u = "RightUpperArm"
    U, A = W[u]
    E = W["RightLowerArm"][1]
    start, end = edges(t, 16)
    if s.menu[k].get("mode") == "roll" and s.menu[k].get("direction") == "backward":
        # The backward take stays in the shared carry through tick 21.
        start = 1 - ramp(t / 21)
    w = np.zeros_like(t)
    if (E - A)[0, 1] > 0:
        w += start
    if (E - A)[-1, 1] > 0:
        w += end
    row = s.menu[k]
    if row.get("adventure") and row.get("mode") not in ("jump", "roll"):
        w[:] = 1
    if not w.any():
        return
    if row.get("mode") == "roll" and row.get("adventure"):
        w = start + ramp((t - 35) / 18)
    route = s.routes.get(k)
    if route and s.menu[route["from"]].get("mode") not in ("jump", "roll"):
        release = route["tick"]
        close = row["mode"] in ("rise", "sweep_l", "sweep_r")
        drive = (t - release - 7) / 14 if close else (t - release) / 12
        w = 1 - ramp(drive) + end * ((E - A)[-1, 1] > 0)
    axis = W["UpperChest"][0][:, :, 2].copy()
    # Retain the same outward direction on tilted frames.
    sign = np.sign(np.cross(axis, E - A)[:, 1])
    for j, g in ((0, start), (-1, end)):
        if w[j] and sign[j] > 0:
            axis[g > 0] *= -1
    D = rotation(axis, w * 1.39)
    q[u] = quat(tr(W["RightShoulder"][0]) @ D @ U)
    track = s.track(k)

    def follow(x):
        v = np.asarray(x, dtype=float)
        return np.c_[A + mv(D, v[:, :3] - A), quat(D @ matrix(v[:, 3:]))]

    track["pose"] = follow(track["pose"])
    for name, part in track["parts"].items():
        if "pose" in part:
            updated = follow(part["pose"]).tolist()
            if (
                name == "stone"
                and k.startswith("chr_atk_")
                and (
                    row.get("mode") in ("attack", "run")
                    or row.get("direction") == "forward"
                )
            ):
                from motion821_ranged import standing

                stop = 4 * (
                    standing()[k]
                    if row["mode"] == "attack"
                    else s.clips[k]["extras"]["events30"][0]
                )
                assert not np.any(w[stop:]), k
                updated[stop:] = part["pose"][stop:]
            part["pose"] = updated
        else:
            p = np.asarray(part["nodes"])
            part["nodes"] = (A[:, None] + (p - A[:, None]) @ tr(D)).tolist()


def bow(q, W, s, k, t):
    # Translate both wrists and the bow as a unit. Arrow transforms are
    # local to the bow. Never move a released projectile.
    a = W["LeftUpperArm"][1]
    h = (W["LeftLowerArm"][1] - a)[:, 1]
    start, end = edges(t, 10)
    w = start * (h[0] > 0) + end * (h[-1] > 0)
    if not w.any():
        return False
    delta = np.array([0.0, -0.063, -0.018]) * w[:, None]
    for side in SIDES:
        U, A = W[side + "UpperArm"]
        L, E = W[side + "LowerArm"]
        H, P = W[side + "Hand"]
        new = P + delta - A
        n = unit(new)
        mid = (dot(E - A, E - A) - dot(P - E, P - E) + dot(new, new)) / (
            2 * np.linalg.norm(new, axis=1)
        )
        radius2 = dot(E - A, E - A) - mid**2
        assert np.min(radius2[w > 0]) > -1e-8, (k, side, radius2.min())
        pole = unit(E - A - n * dot(E - A, n)[:, None])
        elbow = A + mid[:, None] * n + np.sqrt(np.maximum(radius2, 0))[:, None] * pole
        apply_arm(q, W, side, elbow, P + delta, w > 0)
    for f, d in zip(s.track(k), delta[::4], strict=True):
        f["p"] = (np.asarray(f["p"]) + d).tolist()
    return True


def apply_arm(q, W, side, elbow, hand, use, orient=None):
    u, lower, h = [side + p for p in ("UpperArm", "LowerArm", "Hand")]
    U, A = W[u]
    L, E = W[lower]
    H, P = W[h]
    if orient is None:
        orient = (U, L)

    # The local long axis is the actual bind offset, not an assumed bone axis.
    def align(old, frame, src, dst):
        return swing(mv(frame @ tr(old), src), dst) @ frame

    U2 = align(U, orient[0], E - A, elbow - A)
    L2 = align(L, orient[1], P - E, hand - elbow)
    for n, M in (
        (u, tr(W[side + "Shoulder"][0]) @ U2),
        (lower, tr(U2) @ L2),
        (h, tr(L2) @ H),
    ):
        q[n][use] = quat(M)[use]


def settle(q, W, side, t, cut, guard=False):
    U, A = W[side + "UpperArm"]
    L, E = W[side + "LowerArm"]
    H, P = W[side + "Hand"]
    n = unit(P - A)
    d = E - A
    center = n * dot(n, d)[:, None]
    radial = d - center
    radius = np.linalg.norm(radial, axis=1)
    theta = np.zeros_like(t)
    for j, w in zip((0, -1), edges(t, 12)):
        if d[j, 1] <= -0.004:
            continue
        # Choose the shorter descent towards the bottom of the reach circle.
        y, z = radial[j, 1], np.cross(n[j], radial[j])[1]
        apex = np.arctan2(z, y)
        limit = np.arccos(
            np.clip((-0.009 - center[j, 1]) / max(np.hypot(y, z), 1e-8), -1, 1)
        )
        theta += w * (apex - np.copysign(max(limit, abs(apex)), apex))
    # Suppress fast pole reversals and axial roll impulses. The speed of the
    # cutting edge is independent of the elbow swivel. Retain the two seams.
    ease = ramp((t - cut) / 4) * ramp((t[-1] - t) / 4)

    def low(x):
        return gaussian_filter1d(x, 4.0, axis=0, mode="nearest")

    guide = (
        gaussian_filter1d(radial, 7, axis=0, mode="nearest") if guard else low(radial)
    )
    angle = np.arctan2(dot(n, np.cross(radial, guide)), dot(radial, guide))

    def flips(turn):
        pts = (A - q["hip"] + center + mv(rotation(n, turn), radial))[::4]
        v = np.diff(pts, axis=0) * 30
        return dot(v[1:], v[:-1]) < -0.04

    before = flips(theta)
    base = theta.copy()
    for gain in (1.0, 0.5, 0.15, 0.0):
        candidate = base + gain * ease * np.clip(angle, -0.88, 0.88) * ramp(
            radius / 0.022
        )
        if guard or not np.any(flips(candidate) & ~before):
            theta = candidate
            break

    def fair(M, axis):
        # Transport through the swing before filtering the signed twist.
        # A quaternion mean alone fails around a fast half-turn.
        v = unit(axis)
        rel = M[1:] @ tr(swing(v[:-1], v[1:]) @ M[:-1])
        roll = dot(Rotation.from_matrix(rel).as_rotvec(), v[1:])
        sigma = 12 if np.max(abs(roll)) > 0.14 else 4
        angle = np.r_[0, np.cumsum(roll)]
        fitted = gaussian_filter1d(angle, sigma, mode="nearest")
        return rotation(v, (fitted - angle) * ease) @ M

    theta = soften_crossing(t, cut, n, center, radial, theta)
    turn = rotation(n, theta)
    elbow = A + center + mv(turn, radial)
    apply_arm(
        q,
        W,
        side,
        elbow,
        P,
        (ease > 0) | (theta != 0),
        (fair(U, E - A), fair(L, P - E)),
    )


def adjust(s, k, q):
    t = q["time"] * 30
    W = world(q, s.b)
    r = s.menu[k]
    if r["stem"] == "sling_whirl":
        sling(q, W, s, k, t)
        W = world(q, s.b)
    if r["camera"] == 446 and bow(q, W, s, k, t):
        W = world(q, s.b)
    for side in SIDES:
        settle(
            q,
            W,
            side,
            t,
            s.routes.get(k, {}).get("tick", 0),
            r["camera"] == 446 and r.get("mode") == "guard" and side == "Left",
        )
    final = world(q, s.b)
    for side in SIDES:
        for i in (0, 1):
            assert np.max(abs(final[side + "Hand"][i] - W[side + "Hand"][i])) < 2e-6, k
        d = final[side + "LowerArm"][1] - final[side + "UpperArm"][1]
        assert max(d[[0, -1], 1]) <= 0, (k, side, d[[0, -1], 1])
    return q


def carry_seam(q, prev, at, source, b):
    """Release the source swivel and roll gradually beyond the shared key."""
    if max(1 - abs(q[n][at] @ prev[n][source]) for n in LIMBS) < 1e-6:
        return
    index = slice(at, at + 17)
    after = {n: x[index] for n, x in q.items()}
    W = world(after, b)
    prior = world({n: x[source : source + 1] for n, x in prev.items()}, b)
    w = 1 - ramp(np.arange(17) / 16)
    for side in SIDES:
        U, A = W[side + "UpperArm"]
        L, E = W[side + "LowerArm"]
        H, P = W[side + "Hand"]
        n = unit(P - A)
        center = A + n * dot(n, E - A)[:, None]
        e0 = E[0] - center[0]
        e1 = prior[side + "LowerArm"][1][0] - center[0]
        angle = np.arctan2(n[0] @ np.cross(e0, e1), e0 @ e1)
        elbow = center + mv(rotation(n, angle * w), E - center)
        frames = []
        for name, M in (("UpperArm", U), ("LowerArm", L)):
            delta = prior[side + name][0][0] @ M[0].T
            turn = Rotation.from_matrix(delta).as_rotvec()
            frames.append(Rotation.from_rotvec(turn * w[:, None]).as_matrix() @ M)
        apply_arm(after, W, side, elbow, P, w > 0, frames)


def soften_crossing(t, cut, n, center, radial, theta):
    """Choose a small, smooth swivel if an elbow reverses as it crosses the shoulder."""

    def positions(turns):
        phi = turns[:, ::4, None]
        y = radial[::4]
        return center[::4] + np.cos(phi) * y + np.sin(phi) * np.cross(n[::4], y)

    def motion(x):
        u = np.diff(x, axis=1) * 30
        return (u[:, 1:] * u[:, :-1]).sum(2)

    def flags(x):
        crosses = np.diff(x[:, :, 1] > 0, axis=1)
        return (crosses[:, :-1] | crosses[:, 1:]) & (motion(x) < -0.04)

    current = positions(theta[None])
    hits = np.flatnonzero(flags(current)[0]) + 1
    if not len(hits):
        return theta
    support = ramp((t - cut) / 3) * ramp((t[-1] - t) / 3)
    for j in hits:
        if not flags(current)[0, j - 1]:
            continue
        u = np.array(
            [
                support * (1 - ramp(abs(t - j - off) / w))
                for w in (3, 4.5, 6)
                for off in (-1, 0, 1)
            ]
        )
        trials = (np.arange(-16, 17)[:, None, None] * 0.045 * u[None]).reshape(
            -1, len(t)
        )
        paths = positions(theta[None] + trials)
        # Prefer a continuous arc and preserve the arm's natural range. A
        # disappearing height crossing alone cannot justify an abrupt break.
        accel = np.diff(paths, 2, axis=1)
        cost = np.sum(accel**2, axis=(1, 2)) + 0.19 * np.sum(
            (paths - current) ** 2, axis=(1, 2)
        )
        cost += 0.00003 * np.sum(trials**2, axis=1)
        cost += flags(paths).sum(1) * 0.075
        cost += np.maximum(-motion(paths) - 0.04, 0).sum(1) * 0.0007
        cost += np.sum(
            np.maximum(paths[:, :, 1] - np.maximum(current[:, :, 1], 0), 0) ** 2, axis=1
        )
        best = np.argmin(cost)
        theta += trials[best]
        current = paths[best : best + 1]
    return theta
