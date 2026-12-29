"""Smooth impulses in the arm chain's remaining degrees of freedom.

The four joint rotations have six instantaneous freedoms after palm
position and orientation are fixed. Project the proposed angular changes
into that null space, then correct second-order length error exactly.
"""

import numpy as np
from scipy.spatial.transform import Rotation
from scipy.ndimage import gaussian_filter1d, maximum_filter1d
from motion810_blades import swing, tr, matrix
from motion822_body import norm
from motion823_arms import PARTS, project
from motion822_solve import quat


def free_turn(delta, joints):
    # Subtract a common rotation and the least-squares rotational field
    # about the centroid. The remainder has zero net twist and moment.
    r = joints.mean(axis=1, keepdims=True) - joints
    x = delta - delta.mean(axis=1, keepdims=True)
    inertia = r.swapaxes(1, 2) @ r
    eye = np.eye(3)[None]
    gram = (inertia.trace(axis1=1, axis2=2) + 1e-9)[:, None, None] * eye - inertia
    load = np.cross(x, r).sum(axis=1)
    spin = np.linalg.solve(gram, load[..., None])[..., 0]
    return x - np.cross(r, spin[:, None, :])


def relax(q, W, side, hz, loop, cut, scale=1.0):
    keys = [side + n for n in PARTS]
    (S, C), (U, A), (L, E), (H, P) = [W[n] for n in keys]
    start = W["UpperChest"][0]
    length = (norm(A - C), norm(E - A), norm(P - E))
    offsets = [
        (tr(M) @ v[..., None])[:, :, 0] for M, v in [(S, A - C), (U, E - A), (L, P - E)]
    ]
    step = hz // 30
    N = len(C)
    periodic = loop and norm(E[0] - E[-1]) < 0.008 and cut < 0
    d = step
    t = np.arange(N)
    # Detect abrupt changes on the native grid, including keys between
    # 30 Hz samples. No re-timing of peaks or reduction of hand excursions.
    left, right = [
        ((t + j) % (N - 1) if periodic else np.clip(t + j, 0, N - 1)) for j in (-d, d)
    ]

    def forces(R):
        before = R[left] @ R.swapaxes(-2, -1)
        after = R[right] @ R.swapaxes(-2, -1)
        x = (
            Rotation.from_matrix(np.concatenate([before, after]).reshape(-1, 3, 3))
            .as_rotvec()
            .reshape(2, N, 4, 3)
        )
        return x[0] + x[1], norm(x).max(axis=(0, 2))

    local = np.stack([matrix(q[n]) for n in keys], axis=1)
    accel, peak = forces(local)
    abrupt = norm(accel).max(axis=1)
    if not periodic:
        abrupt[:step] = abrupt[-step:] = 0
    field = np.maximum((abrupt - 0.19) / 0.17, (peak - 0.52) / 0.2)
    if np.max(field) < 0.02:
        return
    gain = gaussian_filter1d(
        maximum_filter1d(np.clip(field, 0, 1), size=2 * d + 1), d * 0.66
    )
    if periodic:
        gain[[0, -1]] = max(gain[0], gain[-1])
    else:
        gain *= np.minimum(1, np.minimum(t - max(0, cut), N - 1 - t).clip(0) / d)
    gain[t <= cut] = 0
    if cut >= 0:
        from motion821_arms import ramp

        gain *= ramp((t - cut - step * 0.8) / (1.95 * step))
    # Alternate full-tick and shorter offsets to avoid a comb of residuals.
    X = local
    for radius in (1, 0.55, 1, 0.75, 1, 0.5, 1, 0.5):
        d = max(1, round(step * radius))
        left, right = [
            ((t + j) % (N - 1) if periodic else np.clip(t + j, 0, N - 1))
            for j in (-d, d)
        ]
        acc, _ = forces(X)
        w = gain * 0.305 * scale
        if not periodic:
            w = w.copy()
            w[:d] = w[-d:] = 0.0
        T = start @ X[:, 0]
        V = T @ X[:, 1]
        F = V @ X[:, 2]
        B = C + (T @ offsets[0][..., None])[..., 0]
        D = B + (V @ offsets[1][..., None])[..., 0]
        frames = np.stack([start, T, V, F], axis=1)
        inc = (frames @ acc[..., None])[..., 0]
        turn = free_turn(inc, np.stack([C, B, D, P], axis=1)) * w[:, None, None]
        rot = Rotation.from_rotvec(turn.reshape(-1, 3)).as_matrix().reshape(X.shape)
        X = frames.swapaxes(-2, -1) @ rot @ frames @ X
    T = start @ X[:, 0]
    V = T @ X[:, 1]
    F = V @ X[:, 2]
    B = C + (T @ offsets[0][..., None])[..., 0]
    D = B + (V @ offsets[1][..., None])[..., 0]
    old = (F @ offsets[2][..., None])[..., 0]
    Y, Z = B, D
    for j in range(12):
        Y, Z = project(C, Y, Z, P, length)
        if (
            max(
                abs(norm(Y - C) - length[0]).max(),
                abs(norm(Z - Y) - length[1]).max(),
                abs(norm(P - Z) - length[2]).max(),
            )
            < 1e-10
        ):
            break
    else:
        raise ValueError("Angular projection failed")
    T = swing(B - C, Y - C) @ T
    V = swing(D - B, Z - Y) @ V
    F = swing(old, P - Z) @ F
    for n, M, K in zip(keys, (start, T, V, F), (T, V, F, H)):
        use = gain > 1e-6
        q[n][use] = quat(tr(M) @ K)[use]
