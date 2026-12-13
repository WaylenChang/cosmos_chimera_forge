"""Redistribute twist through a three-joint chain without moving the end effector.

Use with rigid local rotations and fixed offsets. Results are diagnostic candidates.
A feasible rotation branch says nothing about anatomy, collisions or visual quality.
"""
import numpy as np


def _multiply(a, b):
    a, b = np.broadcast_arrays(a, b)
    w = a[:, :1] * b[:, :1] - (a[:, 1:] * b[:, 1:]).sum(1, keepdims=True)
    xyz = a[:, :1] * b[:, 1:] + b[:, :1] * a[:, 1:] + np.cross(a[:, 1:], b[:, 1:])
    return np.concatenate([w, xyz], axis=1)


def redistribute(rotations, axes, times, *, width=3., margin=.036):
    """Return continuous local WXYZ rotations and the two axial offsets in radians.

    rotations has shape (samples, 3, 4). Each consecutive pair in axes (4, 3)
    is a unit segment direction expressed in its parent and child rest frames.
    For rest transform M = parent_rest^-1 @ child_rest, supply normalized M.t
    and M.R.T applied to that direction. The inverse roll in the child cancels
    parent roll about the segment. width is in timeline units. margin is the
    desired minimum quaternion scalar, relaxed for fixed endpoints.
    """
    q = np.array(rotations, dtype=float, copy=True)
    axes = np.asarray(axes, dtype=float)
    t = np.asarray(times, dtype=float)
    if (t.ndim != 1 or len(t) < 2 or q.shape != (len(t), 3, 4)
            or axes.shape != (4, 3) or not np.isfinite(t).all()
            or not np.all(np.diff(t) > 0) or not np.isfinite(width) or width <= 0
            or not 1e-5 < margin < 1):
        raise ValueError("invalid three-joint timeline or correction parameters")
    norms = np.linalg.norm(q, axis=2, keepdims=True)
    if (not np.allclose(np.linalg.norm(axes, axis=1), 1., atol=1e-6)
            or not np.isfinite(norms).all() or np.any(norms < 1e-8)):
        raise ValueError("expected unit segment directions and nonzero finite quaternions")
    q /= norms
    adjacent = (q[1:] * q[:-1]).sum(2)
    if np.any(abs(adjacent) < 1e-7):
        raise ValueError("ambiguous half-turn between samples, sample more densely")
    q[1:] *= np.cumprod(np.sign(adjacent), axis=0)[:, :, None]
    q *= np.where(q[0, :, 0] < 0, -1, 1)[None, :, None]
    endpoints = np.minimum(q[0, :, 0], q[-1, :, 0])
    if np.min(endpoints) <= 1e-5:
        raise ValueError("fixed endpoints cannot share a continuous positive branch")

    # The basis terms are constant across iterations. Solve only the scalar parts.
    u, e, h = q.transpose(1, 0, 2)
    x, a, y, b = np.pad(axes, ((0, 0), (1, 0)))
    ux = _multiply(u, x)
    ae = _multiply(-a, e)
    ey = _multiply(e, y)
    aey = _multiply(ae, y)
    bh = _multiply(-b, h)
    goal = np.minimum(endpoints * .85, margin)
    edge = np.minimum(t - t[0], t[-1] - t)
    half = np.zeros((len(t), 2))
    for step in range(140):
        c, d = np.cos(half).T
        s, r = np.sin(half).T
        left = e[:, 0] * c + ae[:, 0] * s
        right = ey[:, 0] * c + aey[:, 0] * s
        scalars = np.array([u[:, 0] * c + ux[:, 0] * s, left * d + right * r,
                            h[:, 0] * d + bh[:, 0] * r])
        deficit = goal[:, None] - scalars
        bone, i = np.unravel_index(deficit.argmax(), deficit.shape)
        if deficit[bone, i] < 1e-6:
            break
        if bone == 0:
            gradient = np.array([ux[i, 0] * c[i] - u[i, 0] * s[i], 0.])
        elif bone == 2:
            gradient = np.array([0., bh[i, 0] * d[i] - h[i, 0] * r[i]])
        else:
            gradient = np.array([
                (ae[i, 0] * c[i] - e[i, 0] * s[i]) * d[i]
                + (aey[i, 0] * c[i] - ey[i, 0] * s[i]) * r[i],
                right[i] * d[i] - left[i] * r[i]])
        # First spread roll over neighboring frames, then resolve local conflicts.
        radius = width * (1. if step < 30 else .45 if step < 60 else .15)
        mask = np.exp(-.5 * ((t - t[i]) / radius) ** 2)
        mask *= np.sin(np.pi / 2 * np.minimum(edge / min(edge[i], radius), 1)) ** 2
        length = np.linalg.norm(gradient)
        if length < 1e-8:
            raise ValueError("singular twist adjustment")
        scale = min(.32 / length, 1.045 * deficit[bone, i] / (gradient @ gradient))
        half += mask[:, None] * gradient * scale
    else:
        raise ValueError("no feasible roll found within the iteration limit")

    c, d, s, r = [v[:, None] for v in (c, d, s, r)]
    result = np.stack([u*c + ux*s, (e*c + ae*s)*d + (ey*c + aey*s)*r, h*d + bh*r], 1)
    if np.any((result[1:] * result[:-1]).sum(2) <= 0):
        raise ValueError("correction introduced an ambiguous interpolation branch")
    return result, half * 2
