"""Only three cosmetic details of the right-hand 752 project mesh are recontoured."""

from functools import lru_cache
import numpy as np
from motion743_props import grip as original
from motion732_body import clone


def grip(m):
    """Adapt the existing 743 decoration to the 752 right-hand finger shape."""
    start = len(m.parts)
    original(m)
    assert len(m.parts) == start + 8
    for i in (4, 5, 7):
        p, c, f = m.parts[start + i]
        v = p.copy()
        if i == 7:
            # Shorten only the near end, retaining the joint at the far end.
            v[v[:, 2] < 0.050, 2] += 0.006
        else:
            v[:, 2] -= 0.0016
        m.parts[start + i] = (v, c, f)


@lru_cache(None)
def make(style):
    import motion752_prop as prop

    raw, marker = clone(prop.make.__wrapped__, grip=original)(style)
    candidate, tip = clone(prop.make.__wrapped__, grip=grip)(style)
    assert np.array_equal(marker, tip)
    assert np.array_equal(raw[1], candidate[1]) and np.array_equal(raw[2], candidate[2])
    return candidate, tip
