"""Actual project meshes and shaft grip fit on the 428 body."""

import numpy as np
import motion512_prop as pole
from motion543_prop import geometry as pair, spec as spec
from motion433_guard import unit


def geometry():
    return dict(spear=pole.geometry(), **pair())


def shaft_frame(heading, forward, s):
    # Thumb axes oppose one another. Both palms remain attached to the shaft.
    y = heading * s
    z = unit(np.cross(-s * forward, y))
    x = np.cross(y, z)
    return np.column_stack((x, y, z))
