"""807 shared treadmill strides. Short blades and free hands share the same sprint."""

import numpy as np
from motion803_dual_gait import gait as base_gait
from motion495_body import rot


def gait(mode, short=False):
    if mode != "run" or not short:
        c = base_gait(mode, short)
        c["lean"] += 2 if mode == "walk" else 3
        return c

    period, support, stride = 18, 6.5, 0.102
    t = np.arange(4 * period * 3 + 1) / 4
    phase = 2 * np.pi * (t - 1) / period
    double = np.cos(2 * phase)
    c = dict(
        time=t / 30,
        hip=np.c_[0.027 * np.cos(phase), 0.746 - 0.043 * double, 0 * t],
        roll=t * 0,
        lean=38 + 2.2 * double,
        phase=phase,
        speed=stride * 30,
    )
    for s in (1, -1):
        h = (t - 1 - (0 if s == 1 else period / 2) + support / 2) % period
        u = ((h - support) / (period - support)).clip(0, 1)
        # Plant at constant belt velocity and recover with a smooth return.
        z = stride * (support / 2 - h + period * u**2 * (3 - 2 * u))
        swing = np.sin(np.pi * u) ** 2
        lift = (0.18 + 0.09 * np.cos(np.pi * u)) * swing
        pitch = (35 + 31 * np.cos(np.pi * u)) * swing
        c[str(s)] = np.c_[s * (0.102 + 0.024 * swing), 0.145 + lift, z]
        c["foot" + str(s)] = rot("y", s * 6 + 0 * t) @ rot("x", pitch)
    return c
