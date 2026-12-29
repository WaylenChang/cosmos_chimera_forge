"""Dual and shared 803 treadmill carriers, in the 797 lower-body convention."""

import numpy as np
from motion495_body import rot


def gait(mode, short=False):
    # Use a whole number of full strides. Support is linear in world travel.
    if mode == "walk":
        period, count, support, stride = 36, 2, 21, 0.039
    elif mode == "run":
        period, count, support, stride = (
            (20, 3, 7.25, 0.092) if short else (22, 3, 8, 0.077)
        )
    else:
        raise ValueError(mode)
    t = np.arange(4 * period * count + 1) / 4
    phase = 2 * np.pi * (t - 1) / period
    double = np.cos(2 * phase)
    walk = mode == "walk"
    y = 0.771 + 0.015 * double if walk else 0.746 - 0.043 * double
    sway = 0.041 if walk else 0.027
    lean = (
        (15 if short else 10) - 1.2 * double
        if walk
        else (32 if short else 19) + 2.2 * double
    )
    c = dict(
        time=t / 30,
        hip=np.c_[sway * np.cos(phase), y, 0 * t],
        roll=t * 0,
        lean=lean,
        phase=phase,
        speed=stride * 30,
    )
    for s in (1, -1):
        h = (t - 1 - (0 if s == 1 else period / 2) + support / 2) % period
        u = ((h - support) / (period - support)).clip(0, 1)
        z = stride * (support / 2 - h + period * u**2 * (3 - 2 * u))
        swing = np.sin(np.pi * u) ** 2
        lift = 0.076 * swing if walk else (0.18 + 0.09 * np.cos(np.pi * u)) * swing
        pitch = 15 * swing if walk else (35 + 31 * np.cos(np.pi * u)) * swing
        c[str(s)] = np.c_[s * (0.102 + 0.024 * swing), 0.145 + lift, z]
        c["foot" + str(s)] = rot("y", s * 6 + 0 * t) @ rot("x", pitch)
    return c
