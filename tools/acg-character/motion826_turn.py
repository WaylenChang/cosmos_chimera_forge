"""Carry the hip through a complete turn. Use a planted pivot and a free leg."""

import numpy as np
from scipy.ndimage import gaussian_filter1d as blur
from motion822_body import unit, norm, dot, tr, mv
from motion810_blades import swing
from motion822_solve import quat
from motion821_arms import rotation, ramp
from motion825_arc import UP

TAU = np.pi * 2


def step(t, a, b):
    return ramp((t - a) / (b - a))


def spin(t, angle, jump, roll):
    # Share momentum between the shoulder line and the lower body. Roll
    # exits have a different support window from a standing step.
    if jump:
        speed = blur(((t >= -13.5) & (t <= -3.25)).astype(float), 5.5)
        speed *= step(t, -16, -14) * (1 - step(t, -3, 0))
        return -TAU * np.cumsum(speed) / speed.sum()
    start = -19 if roll else -29
    plane = blur(np.clip(angle, -TAU, 0), 6, mode="nearest")
    a = 0.72 * plane - 0.28 * TAU * step(t, start, -2)
    a = a * step(t, start, start + 5)
    return a + (-TAU - a) * step(t, -6, 0)


def pivot(q, W, t, phi, jump, roll):
    Y = rotation(UP, phi)
    H, B = W["Hips"]
    q["Hips"] = quat(tr(W["Root"][0]) @ Y @ H)
    if jump:
        return Y @ H
    # Plant the support foot near the projected centre. Draw the other
    # foot in, lift it through the turn and reach into the existing lunge.
    if roll:
        a, b, c, d = -21, -16, -5, 0
    else:
        a, b, c, d = -30, -24, -6, 0
    in_step = step(t, a, b)
    out_step = step(t, c, d)
    planted = in_step * (1 - out_step)
    center = B[np.argmin(abs(t - (b + c) * 0.5))].copy()
    center[1] = 0
    for side in ("Right", "Left"):
        u, lw, f = [side + n for n in ("UpperLeg", "LowerLeg", "Foot")]
        U, A = W[u]
        L, K = W[lw]
        F, P = W[f]
        if side == "Right":
            dest = np.broadcast_to(center, P.shape).copy()
            dest[:, 1] = P[:, 1]
            lift = 0.055 * (4 * in_step * (1 - in_step) + 4 * out_step * (1 - out_step))
            ankle = P + (dest - P) * planted[:, None]
            ankle[:, 1] += lift
        else:
            carried = B + mv(Y, P - B)
            target = B + Y @ np.array([0.21, 0.0, 0.115])
            target[:, 1] = np.maximum(P[:, 1], 0.247)
            airborne = step(t, a, b + 1) * (1 - step(t, c, d))
            ankle = carried + (target - carried) * airborne[:, None]
        socket = B + mv(Y, A - B)
        ray = unit(ankle - socket)
        length1, length2 = norm(K - A), norm(P - K)
        dist = norm(ankle - socket)
        reach = np.maximum(length1 + length2 - 0.001, norm(P - A))
        assert np.max(dist - reach) < 0.001, (side, (dist - reach).max())
        dist = np.minimum(dist, reach)
        along = (length1**2 - length2**2 + dist**2) / (2 * dist)
        knee = mv(swing(mv(Y, P - A), ray), mv(Y, K - A))
        pole = unit(knee - ray * dot(knee, ray)[:, None])
        knee = (
            ray * along[:, None]
            + pole * np.sqrt(np.maximum(0, length1**2 - along**2))[:, None]
        )
        thigh = swing(mv(Y, K - A), knee) @ Y @ U
        shin = swing(mv(Y, P - K), ray * dist[:, None] - knee) @ Y @ L
        q[u] = quat(tr(Y @ H) @ thigh)
        q[lw] = quat(tr(thigh) @ shin)
        q[f] = quat(tr(shin) @ Y @ F)
    return Y @ H
