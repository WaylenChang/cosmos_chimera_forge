"""Physical interface shared with 746."""

from functools import lru_cache
from motion746_compact import geometry as compact
from motion746_prop import (
    RIGHT as RIGHT,
    LEFT as LEFT,
    palm as palm,
    shape as shape,
    model as model,
)

LENGTH = 0.270


@lru_cache(None)
def geometry(k):
    return compact(k, LENGTH)


def mark(k):
    p = geometry(k)[0]
    rim = p[p[:, 2] > p[:, 2].max() - 0.0001]
    return (rim.min(0) + rim.max(0)) / 2
