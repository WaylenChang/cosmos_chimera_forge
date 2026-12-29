"""Dedicated 740 elbow circle optimizer derived from 711 with a downward pole."""

import numpy as np
from scipy.spatial.transform import Rotation as R
from scipy.ndimage import gaussian_filter1d
from motion711_body import dot, norm, unit, prop, angle


def solve_arm(side, w, origin, M, B, drop):
    s = 1 if side == "Left" else -1
    sh, up, lo, ha = [side + v for v in ("Shoulder", "UpperArm", "LowerArm", "Hand")]

    def pt(b):
        return w[b][:, :3, 3]

    def off(b, parent):
        return B[b][:3, 3] - B[parent][:3, 3]

    A = pt(up)
    L1, L2 = norm(off(lo, up)), norm(off(ha, lo))
    station = s * (0.145 if s > 0 else 0.201)
    orig_elbow = A + np.column_stack(
        [s * np.full(len(A), 0.132), -drop, np.full(len(A), 0.015)]
    )
    T = origin + M[:, :, 1] * station
    palmoff, hand = prop.palm(s)
    palmoff[1] = 0
    radial = unit(off(ha, lo))

    def evaluate(i, heading, roll, bend):
        y = M[i, :, 1] * heading
        direction = unit(T[i] - A[i])
        z = unit(np.cross(-s * direction, y))
        x = np.cross(y, z)
        X = np.cos(roll)[..., None] * x - np.sin(roll)[..., None] * z
        Z = np.cross(X, y)
        Y = np.broadcast_to(y, Z.shape)
        H = np.stack([X, Y, Z], axis=-1)
        W = T[i] + H @ palmoff
        H = H @ hand
        axis = unit(W - A[i])
        reach = norm(W - A[i])
        along = (reach**2 + L1 * L1 - L2 * L2) / (2 * reach)
        ref = orig_elbow[i] - A[i]
        pole = unit(ref - dot(ref, axis)[..., None] * axis)
        swivel = np.cos(bend)[..., None] * pole + np.sin(bend)[..., None] * np.cross(
            axis, pole
        )
        E = (
            A[i]
            + along[..., None] * axis
            + np.sqrt(np.maximum(0, L1 * L1 - along**2))[..., None] * swivel
        )
        u = unit(E - A[i])
        f = unit(W - E)
        X = u * s
        Y = unit(np.cross(f, X))
        U = np.stack([X, Y, np.cross(X, Y)], axis=-1)
        aim = H @ radial
        v = np.cross(aim, f)
        # Minimal swing maps hand axis to the forearm without introducing wrist twist.
        b = H[..., 2]
        thumb = (
            b
            + np.cross(v, b)
            + np.cross(v, np.cross(v, b)) / (1 + dot(aim, f))[..., None]
        )
        plane = (
            np.degrees(
                np.arctan2(
                    dot(np.cross(-u, thumb), f),
                    dot(-u, thumb) + dot(u, f) * dot(thumb, f),
                )
            )
            * s
        )
        wrist = angle(aim, f)
        abduction = np.abs(np.degrees(np.arcsin(dot(b, f).clip(-1, 1))))
        outside = s * E[..., 0]
        distance = norm(np.cross(E - T[i], y))

        def rel(v):
            return np.maximum(v, 0)

        cost = (
            (plane / 67) ** 2
            + (wrist / 24) ** 2
            + (abduction / 16) ** 2
            + (norm(E - orig_elbow[i]) / 0.125) ** 2
        )
        cost += (
            (rel(abs(plane) - 83) / 1.6) ** 2
            + (rel(wrist - 40) / 2) ** 2
            + (rel(abduction - 22) / 2.8) ** 2
        )
        cost += (
            (rel(0.14 - outside) / 0.012) ** 2
            + (rel(0.085 - distance) / 0.009) ** 2
            + (rel(reach - L1 - L2 + 0.015) / 0.002) ** 2
        )
        cost += (
            (rel(E[..., 1] - A[i][..., 1] + drop[i]) / (0.007 if s < 0 else 0.035)) ** 2
            + (rel(wrist - 29) / 5) ** 2
            + (rel(0.19 - reach) / 0.01) ** 2
        )
        return cost, plane, wrist, abduction, U, f, H, E, W

    grid = np.arange(0, len(origin), 4)[:, None]
    rr, ee = np.meshgrid(
        np.radians(np.arange(-85, 86, 5)), np.radians(np.arange(-130, 131, 5))
    )
    r, b = rr.ravel(), ee.ravel()
    tests = []
    for heading in (1,) if s < 0 else (-1,):
        v = evaluate(grid, heading, r, b)
        pick = v[0].argmin(axis=1)
        mini = v[0].min(axis=1)
        tests.append((np.mean(mini) + np.max(mini), heading, r[pick], b[pick]))
    cost, heading, r, b = min(tests, key=lambda t: t[0])
    ii = np.arange(len(origin))

    def interp(u):
        return gaussian_filter1d(np.interp(ii, grid[:, 0], u), 3, mode="nearest")

    r, b = interp(r), interp(b)
    for width in [4, 1.5, 0.5]:
        dr, db = np.meshgrid(*([np.radians(np.arange(-3, 4) * width)] * 2))
        rr = r[:, None] + dr.ravel()
        bb = b[:, None] + db.ravel()
        pick = evaluate(ii[:, None], heading, rr, bb)[0].argmin(axis=1)
        r, b = [gaussian_filter1d(v[ii, pick], 2.2, mode="nearest") for v in (rr, bb)]
    c, plane, wrist, lat, U, f, H, E, W = evaluate(ii, heading, r, b)
    aim = H @ radial
    F = (
        R.from_quat(np.column_stack([np.cross(aim, f), 1 + dot(aim, f)])).as_matrix()
        @ H
    )
    patch = {}
    previous = w[sh][:, :3, :3]
    for key, delta in ((up, U), (lo, F), (ha, H)):
        G = delta @ B[key][:3, :3]
        local = R.from_matrix(previous.swapaxes(1, 2) @ G)
        quat = local.as_quat()
        quat[1:] *= np.cumprod(np.where(dot(quat[1:], quat[:-1]) < 0, -1, 1))[:, None]
        patch[key] = quat
        previous = G
    print(
        "740",
        side,
        "heading",
        heading,
        "cost/plane/bend/lat/swivel/roll",
        *[
            np.round([v.min(), v.max()], 1)
            for v in [c, plane, wrist, lat, np.degrees(b), np.degrees(r)]
        ],
        flush=True,
    )
    return patch
