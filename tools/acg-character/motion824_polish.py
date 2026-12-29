"""Take deep wrist loads into the clavicle, then fair the independent twists."""

from motion823_arms import PARTS, project
from motion823_polish import frames
from motion822_solve import bounded, quat
from motion822_body import unit, dot, norm
from motion810_blades import tr, swing
from motion821_arms import ramp, soften_crossing, rotation, mv
from scipy.ndimage import gaussian_filter1d as smooth
import numpy as np


def release(q, W, side, hz, cut):
    V = frames(q, W, side)
    names = [side + n for n in PARTS]
    (S, C), (U, A), (L, E), (H, P) = [V[n] for n in names]
    lengths = norm(A - C), norm(E - A), norm(P - E)
    up = V["UpperChest"][0][:, :, 1]
    t = np.arange(len(A))
    safe = ramp(np.minimum(t - max(cut, 0), t[::-1]) / (hz * 0.22))
    X, Y = A, E
    palm = H[:, :, 1]
    for _ in range(22):
        fore = unit(P - Y)
        force = np.maximum(0, -0.23 - dot(fore, palm))
        bias = unit(-palm + fore * dot(fore, palm)[:, None])
        dx = smooth((X - A) * 0.98, hz * 0.022, axis=0)
        dy = smooth(
            (Y - E) * 0.99 + bias * np.minimum(0.018, 0.09 * force)[:, None],
            hz * 0.022,
            axis=0,
        )
        X = A + bounded(dx, 0.041) * safe[:, None]
        Y = E + bounded(dy, 0.105) * safe[:, None]
        for j in range(4):
            n = unit(P - X)
            pole = Y - X - n * dot(Y - X, n)[:, None]
            Y = Y - up * np.maximum(0, dot(pole, up) + 0.009)[:, None] * safe[:, None]
            X = (
                X
                + unit(X - P)
                * np.maximum(0, 0.105 - norm(P - X))[:, None]
                * safe[:, None]
            )
            X, Y = project(C, X, Y, P, lengths, 0.6)
    for _ in range(12):
        X, Y = project(C, X, Y, P, lengths)
    assert abs(norm(Y - X) - lengths[1]).max() < 1e-7
    B = swing(A - C, X - C) @ S
    D = swing(E - A, Y - X) @ U
    F = swing(P - E, P - Y) @ L
    for n, M, K in zip(names, (W["UpperChest"][0], B, D, F), (B, D, F, H)):
        q[n][safe > 0] = quat(tr(M) @ K)[safe > 0]


def crossing(q, W, side, hz, cut):
    if hz != 120:
        return
    V = frames(q, W, side)
    (S, C), (U, A), (L, E), (H, P) = [V[side + n] for n in PARTS]
    n = unit(P - A)
    center = n * dot(E - A, n)[:, None]
    radial = E - A - center
    turn = soften_crossing(
        q["time"] * 30, max(0, cut / 4), n, center, radial, np.zeros(len(P))
    )
    if not turn.any():
        return
    G = A + center + mv(rotation(n, turn), radial)
    D = swing(E - A, G - A) @ U
    F = swing(P - E, P - G) @ L
    for name, M, K in zip(PARTS[1:], (S, D, F), (D, F, H)):
        q[side + name] = quat(tr(M) @ K)
