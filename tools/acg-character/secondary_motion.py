"""V8 secondary-motion response and deformation measurements. Positions use metres."""
import math

import numpy as np


def damped_response(acceleration, *, fps, frequency_hz, damping_ratio, amplitude_m,
                    coupling, acceleration_limit, substeps=8, cycles=1):
    """Return a signed, bounded shape-key weight per frame for one driving axis.

    For a repeating clip, cycles > 1 warms the oscillator using identical cycles
    and returns only the last one. Reconstruct displacement as weight * amplitude_m.
    """
    values = np.asarray(acceleration, dtype=float)
    if values.ndim != 1 or not values.size or not np.isfinite(values).all():
        raise ValueError("Expected a nonempty finite acceleration trace in m/s²")
    parameters = (fps, frequency_hz, damping_ratio, amplitude_m, coupling, acceleration_limit)
    if not np.isfinite(parameters).all() or min(fps, frequency_hz, amplitude_m, acceleration_limit) <= 0:
        raise ValueError("Expected positive rate, frequency, amplitude and acceleration limit")
    if damping_ratio < 0 or min(substeps, cycles) < 1 or not all(isinstance(i, int) for i in (substeps, cycles)):
        raise ValueError("Invalid damping, integration steps or cycle count")
    omega = 2 * math.pi * frequency_hz
    dt = 1 / (fps * substeps)
    if (omega * dt)**2 + 4 * damping_ratio * omega * dt >= 4:
        raise ValueError("Increase substeps for stable semi-implicit integration")
    forces = -coupling * np.clip(values, -acceleration_limit, acceleration_limit)
    position = velocity = 0.0
    weights = np.empty_like(values)
    for _ in range(cycles):
        for index, force in enumerate(forces):
            for _ in range(substeps):
                velocity += dt * (force - 2 * damping_ratio * omega * velocity - omega**2 * position)
                position += dt * velocity
            weights[index] = np.tanh(position / amplitude_m)
    return weights


def points(values):
    array = np.asarray(values, dtype=float)
    if array.ndim != 2 or array.shape[1] != 3 or not len(array) or not np.isfinite(array).all():
        raise ValueError("Expected finite Nx3 coordinates")
    return array


def edge_stretch(rest, current, edges, *, limit_m, limit_ratio):
    """Measure absolute extension and count edges exceeding both limits."""
    rest, current = points(rest), points(current)
    edges = np.asarray(edges)
    if (current.shape != rest.shape or edges.ndim != 2 or edges.shape[1] != 2
            or not edges.size or edges.dtype.kind not in "iu" or edges.min() < 0 or edges.max() >= len(rest)):
        raise ValueError("Expected matching topology and valid edge indices")
    if min(limit_m, limit_ratio) < 0 or not np.isfinite([limit_m, limit_ratio]).all():
        raise ValueError("Expected finite nonnegative extension thresholds")
    i, j = edges.T
    length = np.linalg.norm(rest[i] - rest[j], axis=1)
    extension = np.linalg.norm(current[i] - current[j], axis=1) - length
    worst = int(np.argmax(extension))
    return dict(max_extension_m=max(0., float(extension[worst])), worst_edge=edges[worst].tolist(),
                over_both=int(np.count_nonzero((extension > limit_m) & (extension > limit_ratio * length))))


def attachment_drift(support_rest, support_now, detail_rest, detail_now):
    """Fit a proper rigid transform to corresponding support points, then measure residuals."""
    a, b, c, d = map(points, (support_rest, support_now, detail_rest, detail_now))
    if a.shape != b.shape or c.shape != d.shape:
        raise ValueError("Vertex correspondences changed")
    ac = a - a.mean(axis=0)
    bc = b - b.mean(axis=0)
    u, singular, vh = np.linalg.svd(ac.T @ bc)
    if singular[1] <= max(1e-20, singular[0] * 1e-12):
        raise ValueError("Support needs at least three non-collinear corresponding points")
    u[:, -1] *= np.linalg.det(u @ vh)
    rotation = u @ vh
    detail_predicted = (c - a.mean(axis=0)) @ rotation + b.mean(axis=0)
    return dict(support_residual_m=float(np.linalg.norm(ac @ rotation - bc, axis=1).max()),
                detail_residual_m=float(np.linalg.norm(detail_predicted - d, axis=1).max()))
