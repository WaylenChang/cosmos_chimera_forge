"""Fit a moving shoulder girdle and elbow to the original two palm frames.

Solve in world coordinates, with three inextensible links from clavicle
to palm. The hand targets are immutable, including the strike and follow-through.
Only the displacement field is filtered. Never filter the hand trajectory.
"""

import numpy as np
from scipy.ndimage import gaussian_filter1d
from motion810_blades import swing, mv, tr
from motion821_arms import ramp
from motion822_body import dot, norm, unit, LIMITS
from motion822_solve import quat, bounded

PARTS = ("Shoulder", "UpperArm", "LowerArm", "Hand")


def project(C, A, E, P, lengths, h=0.24):
    # Weighted Newton projection of two free points onto three length
    # constraints. Eliminate the outer rows of J W J^T analytically.
    x, y, z = A - C, E - A, P - E
    i, j, k = norm(x), norm(y), norm(z)
    x, y, z = x / i[:, None], y / j[:, None], z / k[:, None]
    a, b, c = dot(x, y), dot(y, z), lengths
    u, v, w = i - c[0], j - c[1], k - c[2]
    mid = (v + a * u + b * w) / np.maximum(1 + h - h * a * a - b * b, 1.0e-7)
    return (
        A - x * (u + h * a * mid)[:, None] + y * (h * mid)[:, None],
        E + z * (w + b * mid)[:, None] - y * mid[:, None],
    )


def excess(x, kind, margin=0.0):
    lo, hi = np.radians(LIMITS[kind])
    return np.maximum(0, x - hi + margin) - np.maximum(0, lo + margin - x)


def load(direction, H, sign):
    x, y, z = mv(tr(H), direction).T
    return np.arcsin(np.clip(-sign * x, -1, 1)), np.arctan2(-z, y)


def fit(W, side, hz, loop, prefix=None, strength=1.0):
    names = [side + n for n in PARTS]
    (S, C), (U, A0), (L, E0), (H, P) = [W[n] for n in names]
    sign = 1 if side == "Left" else -1
    chest = W["UpperChest"][0]
    lengths = (norm(A0 - C), norm(E0 - A0), norm(P - E0))
    _, a, b = lengths
    # A bent arm can unload the wrist by moving around its reach line.
    # A nearly straight arm needs small protraction as well.
    want = np.sqrt(
        a * a + b * b + 2 * a * b * np.cos(np.radians(LIMITS["elbow"][1] - 1.7))
    )
    r0, f0 = load(unit(P - E0), H, sign)
    problem = np.any(abs(excess(r0, "radial")) > 1e-5) or np.any(
        abs(excess(f0, "flex")) > 1e-5
    )
    folded = norm(P - A0) < np.sqrt(
        a * a + b * b + 2 * a * b * np.cos(np.radians(LIMITS["elbow"][1]))
    )
    if (
        not problem
        and not folded.any()
        and (prefix is None or norm(prefix[1]) + norm(prefix[2]) < 1e-6)
    ):
        return {}
    periodic = loop and norm(E0[0] - E0[-1]) < 0.008 and prefix is None

    def fair(d, sigma):
        local = mv(tr(chest), d)
        if periodic:
            t = gaussian_filter1d(local[:-1], sigma, axis=0, mode="wrap")
            return mv(chest, np.vstack((t, t[:1])))
        return mv(chest, gaussian_filter1d(local, sigma, axis=0, mode="nearest"))

    if prefix is not None:
        n, da, de = prefix
        fixed = 1 - ramp((np.arange(len(P)) - n) / (0.14 * hz))
        carry = [chest @ (tr(chest)[n] @ d) for d in (da, de)]
    # Prevent an instant reversal through a straight arm. Preserve the
    # signed side of the bend pole, including near-extension keys.
    ray = unit(P - A0)
    pole = unit(E0 - A0 - ray * dot(ray, E0 - A0)[:, None])
    safe = norm(E0 - A0 - ray * dot(ray, E0 - A0)[:, None])
    spare = lengths[0] + a + b - norm(P - C)
    drive = 0.32 + 0.68 * ramp((spare - 0.001) / 0.035)
    A, E = A0, E0
    for j in range(17):
        d = unit(P - E)
        radial, flex = load(d, H, sign)
        normal = unit(-sign * H[:, :, 0] - d * np.sin(radial)[:, None])
        azimuth = (
            np.sin(flex)[:, None] * H[:, :, 1] + np.cos(flex)[:, None] * H[:, :, 2]
        )
        # Smooth effort inside the buffer. Do not prescribe a joint pose.
        er = excess(radial, "radial", 0.075)
        ef = excess(flex, "flex", 0.065)
        push = b[:, None] * (
            normal * er[:, None] - azimuth * (0.86 * np.cos(radial) * ef)[:, None]
        )
        da, de = A - A0, E - E0
        u = da * 0.95
        v = de * 0.987 + bounded(push * 0.87, 0.019) * drive[:, None]
        # Balance reach between clavicle and elbow. Caps are on additional
        # displacement, independent of original speed and sweep amplitude.
        u = bounded(u, 0.040 * strength)
        v = bounded(v, 0.116 * strength)
        sigma = (0.018 if j < 13 else 0.024) * hz
        u, v = fair(u, sigma), fair(v, sigma)
        if prefix is not None:
            u = u + (carry[0] - u) * fixed[:, None]
            v = v + (carry[1] - v) * fixed[:, None]
        A, E = A0 + u, E0 + v
        for it in range(3):
            # Keep overfold and shoulder-height boundaries independent of
            # the wrist preference. Never pull a raised strike down.
            gap = np.maximum(0, want - norm(P - A))
            A = A + 1.1 * gap[:, None] * unit(A - P)
            dist = dot(E - A, pole) - dot(P - A, pole) * dot(E - A, ray) / np.maximum(
                norm(P - A), 1e-6
            )
            E = E + pole * np.maximum(0, np.minimum(0.008, safe * 0.8) - dist)[:, None]
            end = np.minimum(np.arange(len(P)), np.arange(len(P))[::-1])
            bound = np.maximum(-0.006, (E0 - A0)[:, 1] - 0.004) + 0.12 * ramp(
                end / (0.22 * hz)
            )
            E[:, 1] -= np.maximum(0, (E - A)[:, 1] - bound)
            A, E = project(C, A, E, P, lengths)
    for _ in range(9):
        A, E = project(C, A, E, P, lengths)
        if (
            max(
                abs(norm(A - C) - lengths[0]).max(),
                abs(norm(E - A) - a).max(),
                abs(norm(P - E) - b).max(),
            )
            < 1e-10
        ):
            break
    else:
        raise ValueError("Arm projection failed")
    T = swing(A0 - C, A - C) @ S
    V = swing(E0 - A0, E - A) @ U
    F = swing(P - E0, P - E) @ L
    return dict(
        zip(names, [quat(tr(X) @ Y) for X, Y in zip((chest, T, V, F), (T, V, F, H))])
    )
