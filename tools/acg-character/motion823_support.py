"""Residual support IK. Match planted contacts without flattening recovery."""

import numpy as np
from scipy.ndimage import gaussian_filter1d, distance_transform_edt
from motion810_blades import swing, tr
from motion821_arms import ramp
from motion822_body import norm, unit, dot, runs, sole
from motion822_solve import quat, bounded

LEG = ("UpperLeg", "LowerLeg", "Foot")


def support(q, W, b, side, hz, mask, belt, locked):
    if not mask.any():
        return
    names = [side + n for n in LEG]
    (U, A), (L, K), (F, P) = [W[n] for n in names]
    f = sole(W, b, side) + belt[:, None, :]

    offset = np.zeros_like(P)
    for i, j in runs(mask):
        points = f[i:j].mean(axis=1)
        drift = norm((f[i:j] - f[i])[:, :, [0, 2]]).max()
        if drift < 0.014:
            continue
        # A long low lunge needs forward travel. Do not turn it into a
        # fixed stance. Reduce only the local departure from the anchor.
        goal = np.median(points, axis=0)
        if not i or locked[i] or i < 0.04 * hz:
            goal = points[0]
        elif j == len(P):
            goal = points[-1]
        move = goal - points
        move[:, 1] = 0.0
        offset[i:j] = bounded(move, 0.052)
    if not np.any(offset):
        return
    distance, idx = distance_transform_edt(~mask, return_indices=True)
    delta = offset[idx[0]] * (1 - ramp(distance / (0.112 * hz)))[:, None]
    delta = gaussian_filter1d(delta, max(0.48, 0.011 * hz), axis=0)
    delta *= ramp(distance_transform_edt(~locked) / (0.085 * hz))[:, None]
    # Preserve the original shoe height, yaw and roll. A reach-limited
    # support slides only along the floor, never through it.
    a, c = norm(K - A), norm(P - K)
    top = np.maximum(a + c - 0.003, norm(P - A))
    vector = P + delta - A
    radius = np.sqrt(np.maximum(0, top * top - vector[:, 1] ** 2))
    vector[:, [0, 2]] *= np.minimum(
        1, radius / np.maximum(norm(vector[:, [0, 2]]), 1e-8)
    )[:, None]
    target = A + vector
    d = norm(vector)
    ray = unit(vector)
    x = (a * a - c * c + d * d) / (2 * d)
    pole = unit(K - A - ray * dot(K - A, ray)[:, None])
    knee = A + x[:, None] * ray + np.sqrt(np.maximum(0, a * a - x * x))[:, None] * pole
    upper = swing(K - A, knee - A) @ U
    lower = swing(P - K, target - knee) @ L
    for n, rot in zip(
        names, (tr(W["Hips"][0]) @ upper, tr(upper) @ lower, tr(lower) @ F)
    ):
        q[n][~locked] = quat(rot)[~locked]


def stance(k, q, W, b, plan, belt, masks, before, stops, cut):
    from motion822_body import world, slip
    from motion822_check import increments
    from motion821_arms import ramp
    from scipy.spatial.transform import Rotation
    from motion810_blades import matrix

    hz = plan["hz"]
    step = hz // 30
    locked = np.zeros(len(belt), dtype=bool)
    locked[[0, -1]] = True
    if cut >= 0:
        locked[: cut + step + 1] = True
    for tick in stops:
        locked[(tick - 1) * step : (tick + 1) * step + 1] = True
    if plan["loop"]:
        locked[: step + 1] = locked[-step - 1 :] = True
    if (before["drift"] or 0) > 20:
        for side, mask in zip(("Left", "Right"), masks):
            support(q, W, b, side, hz, mask, belt, locked)
    if k == "chr_sprint":
        # The outgoing right knee stops short of the first pose. Distribute
        # the difference over the last airborne frames.
        for part in LEG:
            n = "Right" + part
            M = matrix(q[n])
            delta = Rotation.from_matrix(M[0] @ M[-1].T).as_rotvec()
            gain = 1 - ramp(np.arange(len(M))[::-1] / (hz * 0.16))
            q[n] = quat(Rotation.from_rotvec(gain[:, None] * delta).as_matrix() @ M)
    if (before["drift"] or 0) <= 20:
        return
    from motion822_body import ranges

    after = world(q, b)
    limits = ranges(after, b, hz)
    for side in ("Left", "Right"):
        names = [side + n for n in LEG]

        def residual(V):
            return max(
                [r[3] for r in slip(V, b, belt, masks, hz) if r[0] == side], default=0
            )

        def speed(X):
            v = increments(X[::step])
            return np.array(
                [
                    norm(v).max(),
                    norm(np.diff(v, axis=0)).max(),
                    norm(increments(X)).max(),
                ]
            )

        x = np.stack([q[n] for n in names], axis=1)
        y = np.stack(
            [
                quat(tr(W[side + p][0]) @ W[side + n][0])
                if p
                else quat(tr(W["Hips"][0]) @ W[side + n][0])
                for n, p in zip(LEG, ("", *LEG))
            ],
            axis=1,
        )
        if (
            (not before["limits"][side + "Ankle"][2] and limits[side + "Ankle"][2])
            or residual(after) > residual(W) + 0.001
            or np.any(
                speed(x)
                > np.maximum(
                    speed(y) + 0.0005, [44.8, 24.8, 19.8 if step > 1 else 44.8]
                )
            )
        ):
            for i, n in enumerate(names):
                q[n] = y[:, i]
