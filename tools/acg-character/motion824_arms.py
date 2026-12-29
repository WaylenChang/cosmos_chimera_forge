"""Guide the elbow around the shoulder-to-grip line in a moving body frame."""

import numpy as np
from scipy.ndimage import gaussian_filter1d as blur, maximum_filter1d
from motion822_body import unit, norm, dot, tr
from motion810_blades import mv, swing
from motion822_solve import quat
from motion821_arms import ramp
from motion824_find import data


def tangent(x, n):
    return x - n * dot(x, n)[:, None]


def solve(W, side, hz, loop, bias):
    u, forearm, h = [side + n for n in ("UpperArm", "LowerArm", "Hand")]
    U, A = W[u]
    L, E = W[forearm]
    H, P = W[h]
    C = W["UpperChest"][0]
    (upper, lower, pole), (a, b, p) = data(W, side)
    n = unit(upper + lower)
    radius = norm(pole)
    # A rolling body must carry its bend plane through inversion.
    earth = C[:, 1, :]
    vertical = np.array([0.0, 1.0, 0.0])
    upright = ramp((earth[:, 1] - 0.15) / 0.55)
    out = np.array([1 if side == "Left" else -1, 0.0, -0.24])
    danger = np.maximum(pole[:, 1], upright * p[:, 1])
    height = np.maximum(a[:, 1], upper[:, 1])
    problem = np.maximum(danger, np.minimum(height, danger + 0.015))
    if problem.max() < 0.001:
        return {}
    periodic = loop and norm(pole[0] - pole[-1]) < 0.003

    def smooth(x, sigma):
        if periodic:
            y = blur(x[:-1], sigma * hz, axis=0, mode="wrap")
            return np.concatenate([y, y[:1]])
        return blur(x, sigma * hz, axis=0, mode="nearest")

    def spread(x, seconds):
        v = maximum_filter1d(
            x, 2 * round(hz * seconds) + 1, mode="wrap" if periodic else "nearest"
        )
        return smooth(v, seconds * 0.48)

    # Let the upper arm open outwards as the load comes in. Swivel the
    # elbow about the grip axis, leaving all palm and finger frames free.
    active = spread(ramp((problem + 0.004) / 0.033), 0.105)
    away = unit(tangent(np.broadcast_to(out, n.shape), n))
    up = tangent(vertical + (0.62 * upright)[:, None] * earth, n)
    down = -unit(up)
    # Preserve the lateral sense of an existing low bend. Above the
    # reach line move away from the ribs, never mirror an inward pole.
    mix = ramp((danger + 0.022) / 0.065)
    pref = pole + ((0.28 + 0.16 * bias) * radius * active)[:, None] * away
    y = unit(up)
    pref -= y * np.maximum(0, dot(pref, y))[:, None]
    pref = pref * (1 - 0.78 * mix[:, None]) + (radius * active)[:, None] * (
        0.75 * mix[:, None] * away + (0.44 + 0.55 * bias) * down
    )
    # Minimise the amount of wrist flex needed to maintain the grip.
    palm = mv(tr(C), H[:, :, 1])
    need = ramp(
        (0.02 - dot(unit(upper + lower - pole - unit(pref) * radius[:, None]), palm))
        / 0.55
    )
    pref -= tangent(palm, n) * (radius * need * 1.4)[:, None]
    target = pole + (unit(pref) * radius[:, None] - pole) * active[:, None]
    # A time window on the correction keeps the original swing and
    # follow-through, including angular velocity through the wrap.
    v = target
    for j in range(7):
        raw = (
            smooth(v, 0.042 if j < 3 else 0.026)
            + (pole - smooth(pole, 0.042 if j < 3 else 0.026)) * (1 - active)[:, None]
        )
        v = unit(tangent(raw, n)) * radius[:, None]
        for axis, w in (
            (earth, upright),
            (np.broadcast_to(vertical, n.shape), np.ones(len(n))),
        ):
            z = tangent(axis, n)
            zlen = norm(z)
            z = unit(z)
            base = dot(upper - pole, axis)
            reach = np.minimum(
                0.90 * radius, np.maximum(0, (base + 0.007) / np.maximum(zlen, 0.1))
            )
            limit = -np.minimum(0.90 * radius, 0.006 + reach * 0.50) * active
            val = dot(v, z)
            strength = ramp((zlen - 0.03) / 0.21) * w
            lateral = tangent(v, z)
            alt = (
                unit(lateral) * np.sqrt(np.maximum(0, radius**2 - limit**2))[:, None]
                + limit[:, None] * z
            )
            v += (alt - v) * (strength * (val > limit))[:, None]
    v = (
        unit(
            tangent(
                smooth(v, 0.020) + (pole - smooth(pole, 0.020)) * (1 - active)[:, None],
                n,
            )
        )
        * radius[:, None]
    )
    # If the load forces a deep bend, use the remaining lateral arc before
    # asking the wrist to carry it. The palm still owns its complete rotation.
    for j in range(6):
        fore = upper + lower - (upper - pole + v)
        load = dot(unit(fore), palm)
        if load.min() > -0.33:
            break
        gradient = tangent(-palm, n)
        dist = np.minimum(0.038, np.maximum(0.0, (-0.33 - load) * norm(fore) * 1.8))
        target = unit(v + gradient * dist[:, None]) * radius[:, None]
        arc = smooth(target - v, 0.060)
        proposal = unit(tangent(v + arc, n)) * radius[:, None]
        valid = ramp((0.001 - proposal[:, 1]) / 0.009)
        v = unit(v + (proposal - v) * valid[:, None]) * radius[:, None]
    # Blend the pole correction through wrist-load changes.
    v = (
        unit(tangent(pole + smooth(v - pole, 0.021), n)) * radius[:, None]
        if load.min() < -0.33
        else v
    )
    # Keep natural raised, extended strokes. At a clip boundary the
    # world height of the actual shoulder is an additional hard constraint.
    z = tangent(earth, n)
    zlen = norm(z)
    z = unit(z)
    base = dot(upper - pole, earth)
    for i in [0, -1]:
        if base[i] + dot(v[i], earth[i]) < -0.001:
            continue
        limit = np.clip((-0.004 - base[i]) / max(zlen[i], 1e-8), -radius[i], radius[i])
        goal = (
            unit(tangent(v, z))[i] * np.sqrt(max(0, radius[i] ** 2 - limit**2))
            + limit * z[i]
        )
        angle = np.arctan2(np.cross(v[i], goal) @ n[i], v[i] @ goal)
        phase = np.abs(np.arange(len(n)) - (0 if i == 0 else len(n) - 1))
        from motion821_arms import rotation

        v = mv(rotation(n, angle * (1 - ramp(phase / (0.24 * hz)))), v)
    G = E + mv(C, v - pole)
    V = swing(E - A, G - A) @ U
    F = swing(P - E, P - G) @ L
    # Remove axial discontinuities from minimum-swing alignment. Transport
    # the old roll along the reoriented shaft before filtering it.
    from scipy.spatial.transform import Rotation
    from motion821_arms import rotation

    def carry(B, shaft):
        axis = unit(shaft)
        twist = B[1:] @ tr(swing(axis[:-1], axis[1:]) @ B[:-1])
        turns = dot(Rotation.from_matrix(twist).as_rotvec(), axis[1:])
        curve = np.r_[0.0, np.cumsum(turns)]
        roll = blur(curve, hz * 0.058, mode="nearest") - curve
        t = np.arange(len(B))
        return (
            rotation(axis, roll * ramp(np.minimum(t, t[::-1]) / (0.10 * hz)) * active)
            @ B
        )

    V = carry(V, G - A)
    F = carry(F, P - G)
    return {
        u: quat(tr(W[side + "Shoulder"][0]) @ V),
        forearm: quat(tr(V) @ F),
        h: quat(tr(F) @ H),
    }
