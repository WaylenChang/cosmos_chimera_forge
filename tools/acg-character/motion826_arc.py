"""Fit a single lifting and falling arc to the mounted two-handed weapon."""

import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d as blur
from motion825_arc import UP, shape, lower, contact
from motion826_turn import TAU, step, pivot, spin
from motion824_clock import _continuous
from motion824_midpoints import midpoint
from motion822_body import read_pose, world, norm, tr, mv, unit
from motion822_solve import quat
from motion821_arms import rotation
from motion810_grips import tool


def bearing(x):
    return np.unwrap(np.arctan2(x[:, 0], x[:, 2]))


def station(held, v):
    # Measure the middle of the head, not a corner whose path includes
    # wrist twist. Local Z points across the blade or out of the hammer cap.
    return {"hammer": 0.72, "axe": 0.692, "scythe": 1.34}.get(
        held, float(v[:, 1].max())
    )


def radius(x):
    return np.hypot(x[:, 0], x[:, 2])


def course(t, old, start, right, roll, jump, dash):
    a, b = [np.argmin(abs(t - v)) for v in [start, 0.0]]
    sign = -1 if right else 1
    near = old[b]
    offset = round((old[a] - near) / TAU)
    end = near + TAU * (offset - int(right))
    aim = end - 0.12 * (near - TAU * round(near / TAU))
    approach = np.radians(80 if not right else 91)
    # Follow the rear arc in the same direction all the way to the hit.
    # For an entry facing forward, wind back *during* the rise.
    p0 = old[a]
    p1 = aim - sign * approach
    keys = [start, start + 0.42 * (-6 - start), -6, -3, 0, 3, 6, 8.5]
    fraction = 0.30 if right else 0.63
    between = p0 + fraction * (p1 - p0)
    end0 = old[b + 34] + end - near
    points = [
        p0,
        between,
        p1,
        aim - sign * np.radians(52),
        aim,
        aim + 0.60 * (end0 - aim),
        aim + 0.925 * (end0 - aim),
        end0,
    ]
    if not right:
        # Finish the lateral wind while the hands are still climbing.
        # Through the crest the head must already be travelling forward.
        p1 = aim - np.radians(76)
        outer = (
            min(p0 - np.radians(8), aim - np.radians(94))
            if p0 > aim - np.radians(85)
            else p0 + 0.42 * (p1 - p0)
        )
        keys[1] = start + 0.62 * (-6 - start)
        points[1:3] = [outer, p1]
    if jump and right:
        points[1] = p0 + 0.14 * (p1 - p0)
    curve = PchipInterpolator([start - 3, *keys], [p0, *points])
    u = blur(curve(np.clip(t, start, 8.5)), 3.6, mode="nearest")
    # Keep a continuous turn count even when the last pose faces forward.
    out = (u - old) * step(t, start, start + 2)
    return out + (end - near - out) * step(t, 6, 11)


def lift(t, y, start, held, jump, dash):
    a = np.argmin(abs(t - start))
    top = -6.8 if not dash else -5.5
    # A single broad crown. Rise with the turn instead of lifting in place
    # and then redirecting the tip sideways. Match the inherited descent.
    crest = {
        "hammer": 1.42,
        "axe": 1.46,
        "staff": 1.53,
        "scythe": 1.50,
        "banner": 1.68,
        "spear": 1.63,
    }.get(held, 1.57)
    if jump:
        crest += 0.39
    i = np.argmin(abs(t))
    crest = max(crest, y[i] + 0.30, y[a] + 0.15)
    time = [start, start + 0.50 * (top - start), top, 0, 3.5]
    heights = [y[a], y[a] + 0.47 * (crest - y[a]), crest, y[i], y[i + 14]]
    if start <= -29 and y[a + 36] > 1.78:
        time[1:3] = [start + 8, -11]
        heights[1:3] = [1.31 if held in ("sword", "blade") else 1.47, crest + 0.12]
    curve = PchipInterpolator([start - 3, *time], [y[a], *heights])
    goal = blur(curve(np.clip(t, start, 3.5)), 3.4, mode="nearest")
    w = step(t, start, start + 1.75) * (1 - step(t, 0, 3.5))
    out = y + w * (goal - y)
    if start == -18:
        soft = blur(out, 4.5)
        out += (soft - out) * step(t, -20.75, -18) * (1 - step(t, -13, -9))
    return out


def roll_phase(t, held, M, velocity, start):
    if held in ("staff", "banner"):
        return np.zeros_like(t), 1
    local = mv(tr(M), velocity)
    # Back and front cutting edges and the two hammer faces can carry the
    # load. The single hooked scythe must arrive positive side first.
    side = 1 if held == "scythe" or local[np.argmin(abs(t)), 2] >= 0 else -1
    ang = np.unwrap(np.arctan2(side * local[:, 0], side * local[:, 2]))
    i = np.argmin(abs(t))
    ang = ang - TAU * round(ang[i] / TAU)
    # Avoid chasing an ill-defined tangent while the head settles.
    a, b = i - 18, i + 22
    ang = blur(ang.clip(-TAU * 0.75, TAU * 0.75)[a : b + 1], 2.1, mode="nearest")
    roll = np.interp(t, t[a : b + 1], ang)
    if held == "scythe" and roll[i] > np.pi * 0.75:
        roll -= TAU
    envelope = step(t, max(start, -17), -4.25) * (1 - step(t, 5.5, 15))
    return roll * envelope, side


def edge_roll(t, held, origin, frame, phase, side, v):
    # Rolling a head moves its leading face too. Integrate backward from
    # follow-through so the actual striking point has minimal cross-blade
    # slip. A centred implicit step is stable at high angular speed.
    if held not in ("hammer", "axe", "scythe"):
        return phase
    z = side * v[:, 2].max()
    height = {"hammer": 0.72, "axe": 0.692, "scythe": 1.08}[held]
    center = origin + height * frame[:, :, 1]
    vel = mv(tr(frame[:-1]), np.diff(center, axis=0))
    omega = mv(tr(frame[:-1]), np.diff(frame[:, :, 2], axis=0))[:, 0]
    integrated = phase.copy()
    a, b = np.searchsorted(t, [-8, 5.25])
    for j in range(b - 1, a - 1, -1):
        x, _, w = vel[j]
        f = integrated[j + 1]
        u = f
        for _ in range(4):
            mid = 0.5 * (u + f)
            val = u - f - omega[j] - (np.cos(mid) * x - np.sin(mid) * w) / z
            u -= val / max(0.5, 1 + 0.5 * (np.sin(mid) * x + np.cos(mid) * w) / z)
        integrated[j] = u
    out = phase + (integrated - phase) * step(t, -8, -3.5) * (1 - step(t, 3, 5.25))
    if held == "scythe":
        from scipy.interpolate import CubicHermiteSpline

        a, b = np.searchsorted(t, [2.0, 8.0])
        slopes = np.gradient(out, 0.25)
        x = out[[a, b]]
        d = slopes[[a, b]]
        out[a : b + 1] = CubicHermiteSpline([2, 8], x, d)(t[a : b + 1])
    return out


def path_between(path, old, active):
    rate = (len(old) - 1) // (len(path) - 1)
    assert rate in (1, 2)
    if rate == 2:
        out = old.copy()
        out[::2] = path
        out[1::2, :3] = midpoint(path[:, :3])
        out[1::2, 3:] = midpoint(path[:, 3:])
        inactive = ~(active[:-1] | active[1:])
        out[1::2][inactive] = old[1::2][inactive]
    else:
        out = path
    out[::rate][~active] = old[::rate][~active]
    out[:, 3:] = _continuous(out[:, 3:])
    return out


def sweep(s, k):
    src = read_pose(s, k)
    q = {n: x.copy() for n, x in src.items()}
    W = world(src, s.b)
    track = s.track(k)
    held = track["held"]
    tool(q, track)
    P, M = q.pop("origin"), q.pop("rotation")
    v, _ = shape(s, k)
    h = station(held, v)
    (event,) = s.clips[k]["extras"]["events30"]
    t = q["time"] * 30 - event
    right = k.endswith(("_r", "_right"))
    roll = "_roll_" in k
    jump = "_jump_" in k
    dash = k.endswith("dash")
    start = (
        (-18 if right else -20) if roll else -16 if jump else -12.75 if dash else -30
    )
    spine = W["Spine"][1]
    point = P + M[:, :, 1] * h
    rel = point - spine
    heading = bearing(rel)
    yaw = course(t, heading, start, right, roll, jump, dash)
    phi = spin(t, yaw, jump, roll) if right else np.zeros(len(t))
    H = pivot(q, W, t, phi, jump, roll) if right else W["Hips"][0]
    base = W["Hips"][1] + mv(H @ tr(W["Hips"][0]), spine - W["Hips"][1])
    axis = unit(np.cross(UP, rel))
    Y = rotation(UP, yaw)
    goal = lift(t, point[:, 1], start, held, jump, dash)
    tilt = np.arctan2(rel[:, 1], radius(rel)) - np.arcsin(
        np.clip((goal - base[:, 1]) / norm(rel), -0.98, 0.98)
    )

    def carry(angle):
        D = Y @ rotation(axis, angle)
        return D, base + mv(D, P - spine), D @ M

    # Remove the radial kink of a foreshortened handle as the grip opens.
    # Lift and wind in the same stroke. A shared translation keeps the two
    # wrist targets aligned with their stations on the carrier.
    D, o, U = carry(tilt)
    center = o + U[:, :, 1] * h
    radial = center - base
    radial[:, 1] = 0
    dist = norm(radial)
    window = step(t, start, start + 4) * (1 - step(t, -7, -3))
    fix = (blur(dist, 5.5) - dist) * window
    if right and start == -30 and held in ("axe", "hammer"):
        # Leave room to extend both elbows as the short handle passes the
        # rear hip. Saturating reach here puts a kink in the head path.
        fix -= 0.032 * step(t, -29, -24) * (1 - step(t, -23, -16))
    shift = unit(radial) * fix[:, None]
    if dash and held in ("blade", "staff", "scythe"):
        # Bring both hands out past the ribs as the run releases into the cut.
        out = mv(D, W["UpperChest"][0][:, :, 2])
        out[:, 1] = 0
        shift += (
            unit(out) * (0.042 * step(t, -14, -11.1) * (1 - step(t, -9, -5)))[:, None]
        )
    velocity = np.gradient(center + shift, axis=0)
    phase, side = roll_phase(t, held, U, velocity, start)
    if held == "scythe" and right:
        # Carry the hook from the trailing side, through the tangent,
        # down onto the tip. Do not counter-rotate through the wrist.
        phase += (np.radians(-33) * (1 - step(t, contact(jump), 15)) - phase) * step(
            t, 3.8, contact(jump)
        )
    phase = edge_roll(t, held, o + shift, U, phase, side, v)
    axial = rotation(UP, phase)
    # Resolve ground after roll. The outer rim of a hammer can be well
    # below its centre. Keep the original ground load and lift timing.
    original = lower(P, M, v)
    ground = lower(o, U @ axial, v)
    wanted = np.maximum(0.001, ground)
    blend = step(t, 3.75, contact(jump) - 0.75) * (
        1 - step(t, contact(jump) + 1, 14.75)
    )
    if held == "scythe":
        # The hook reaches the floor before the shaft. Impose the ground
        # trajectory on that leading contour through the end of the cut.
        blend = step(t, 1.95, contact(jump) - 1.0) * (
            1 - step(t, contact(jump) + 1, 14.75)
        )
    wanted += blend * (original - wanted)
    adjust = (np.abs(wanted - ground) > 1e-7) & (t > start) & (t < 16)
    # Select the relevant end of a long shaft before seeking a root.
    # With a raised point the lower of the two ends may be the butt.
    distal = v[v[:, 1] > 0.53 * v[:, 1].max()]
    leading = lower(o, U @ axial, distal)
    adjust &= (leading < ground + 0.01) | (t < 9)
    lo = tilt - 0.74
    hi = tilt + 0.74
    for _ in range(21):
        theta = 0.5 * (lo + hi)
        D, o, U = carry(theta)
        above = lower(o, U @ axial, distal) > wanted
        lo = np.where(above, theta, lo)
        hi = np.where(above, hi, theta)
    tilt = np.where(adjust, theta, tilt)
    D, o, U = carry(tilt)
    from motion826_grip import settle

    o = settle(q, W, s.b, t, D, P, M, shift, phase, start, held) + o
    q["Spine"] = quat(tr(H) @ D @ W["Spine"][0])
    if jump and held in ("axe", "hammer"):
        from motion823_fair import relax

        for arm in ("Left", "Right"):
            relax(q, world(q, s.b), arm, 120, False, (event + start) * 4)
    from motion826_clear import clear

    clear(q, s.b, k, held, t + event)
    q["Neck"] = quat(
        tr(D @ W["UpperChest"][0]) @ Y @ rotation(axis, tilt * 0.48) @ W["Neck"][0]
    )
    first = -21 if right and roll else -14 if dash else start
    active = (t > first) & (t < 16)
    for n in q:
        q[n][~active] = src[n][~active]
    path = path_between(np.c_[o, quat(U @ axial)], np.asarray(track["pose"]), active)
    return (
        q,
        path,
        dict(
            start=start,
            event=event,
            height=h,
            side=side,
            right=right,
            held=held,
            land=contact(jump),
        ),
        (yaw, phi, tilt, phase),
    )
