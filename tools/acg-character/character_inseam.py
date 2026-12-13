"""Offline clearance trials on two skinned garment panels in a common space."""
from __future__ import annotations

import numpy as np


def separate_panels(left, right, axis, *, clearance, width, left_share):
    """Return vertex offsets in input units. Positive axis points toward the left.

    The projected gap is sufficient, not necessary, for disjoint surfaces.
    An affine taper preserves the order of vertices along the separation axis.
    Test against the body and adjacent garments before accepting either offset.
    """
    panels = tuple(np.asarray(p, dtype=float) for p in (left, right))
    if any(p.ndim != 2 or p.shape[1] != 3 or not len(p) or not np.isfinite(p).all()
           for p in panels):
        raise ValueError("expected two finite, nonempty vertex arrays of shape (n, 3)")
    axis = np.asarray(axis, dtype=float)
    length = np.linalg.norm(axis)
    if axis.shape != (3,) or not np.isfinite(length) or length == 0:
        raise ValueError("expected a nonzero finite three-dimensional axis")
    if (not np.isfinite([clearance, width, left_share]).all()
            or clearance < 0 or width <= 0 or not 0 <= left_share <= 1):
        raise ValueError("invalid clearance, taper width or displacement share")
    axis = axis / length
    directions = (axis, -axis)
    coords = [(p - panels[0][0]) @ vector for p, vector in zip(panels, directions)]
    missing = max(0., clearance - sum(x.min() for x in coords))
    shifts = (missing * left_share, missing * (1 - left_share))
    if max(shifts) >= width:
        raise ValueError("taper would collapse or invert the fabric")
    return tuple(
        np.maximum(0., 1 - (x - x.min()) / width)[:, None] * shift * vector
        for x, shift, vector in zip(coords, shifts, directions)
    )


def choose_sequence(frames, *, smoothness=1., blocked=()):
    """Minimize total squared displacement plus change between uniform samples.

    Supply only feasible candidates at each time. Each candidate holds the
    offsets of the same vertices in the same order in a common coordinate frame.
    Split discontinuous clips before calling. Each blocked (frame, a, b)
    excludes a transition from option a on frame-1 to option b on frame,
    e.g. after testing the interpolated pose.
    """
    if not np.isfinite(smoothness) or smoothness < 0:
        raise ValueError("smoothness must be finite and nonnegative")
    parents = []
    forbidden = {}
    for frame, a, b in blocked:
        if not all(isinstance(n, (int, np.integer)) for n in (frame, a, b)):
            raise ValueError("expected integer transition indices")
        forbidden.setdefault(frame, []).append((a, b))
    previous = None
    for index, options in enumerate(frames):
        options = np.asarray(options, dtype=float)
        if (options.ndim < 2 or not options.size or not np.isfinite(options).all()
                or previous is not None and previous.shape[1:] != options.shape[1:]):
            raise ValueError(f"invalid or missing candidates at sample {index}")
        costs = np.sum(options.reshape(len(options), -1) ** 2, axis=1)
        if previous is not None:
            allowed = np.ones((len(previous), len(options)), dtype=bool)
            for a, b in forbidden.pop(index, ()):
                if not (0 <= a < len(previous) and 0 <= b < len(options)):
                    raise ValueError("transition index outside candidate set")
                allowed[a, b] = False
            links = []
            for i, choice in enumerate(options):
                delta = (previous - choice).reshape(len(previous), -1)
                paths = totals + smoothness * np.sum(delta ** 2, axis=1)
                paths[~allowed[:, i]] = np.inf
                best = int(np.argmin(paths))
                links.append(best)
                costs[i] += paths[best]
            if not np.any(np.isfinite(costs)):
                raise ValueError(f"no feasible sequence at sample {index}")
            parents.append(links)
        previous, totals = options, costs
    if previous is None:
        raise ValueError("expected at least one sample")
    if forbidden:
        raise ValueError("transition outside sample range")
    result = [int(np.argmin(totals))]
    for links in reversed(parents):
        result.append(links[result[-1]])
    return result[::-1]
