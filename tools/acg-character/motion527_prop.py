"""Open draught flask. Longitudinal +Y runs from base to drinking edge."""

import numpy as np
from motion505_prop import lathe

MOUTH = 0.122
RIM = 0.005
RELATIVE = -54.0
# Mouth center measured in the 428 Head frame. The flared lip clears the nose.
OFFSET = np.array([0, 0.0225, 0.09672])


def geometry():
    jade = [0.083, 0.603, 0.542]
    deep = [0.036, 0.249, 0.299]
    blue = [0.084, 0.411, 0.492]
    gold = [0.971, 0.626, 0.205]
    brass = [0.693, 0.296, 0.085]
    lining = [0.042, 0.119, 0.116]
    shine = [0.527, 0.921, 0.817]
    # The 465 neck is narrowed 0.8 mm radially within the grip. A long upper neck and
    # recessed cavity align the lip with the face while clearing both thumbs.
    return {
        "bottle": lathe(
            [
                (-0.145, 0, deep),
                (-0.145, 0.031, deep),
                (-0.142, 0.038, brass),
                (-0.136, 0.039, gold),
                (-0.132, 0.038, deep),
                (-0.126, 0.041, blue),
                (-0.109, 0.044, jade),
                (-0.101, 0.044, jade),
                (-0.098, 0.044, gold),
                (-0.090, 0.043, brass),
                (-0.088, 0.042, jade),
                (-0.076, 0.034, jade),
                (-0.067, 0.024, blue),
                (-0.057, 0.0158, deep),
                (0.057, 0.0176, deep),
                (0.063, 0.0186, gold),
                (0.069, 0.0188, brass),
                (0.071, 0.018, jade),
                (0.081, 0.0115, jade),
                (0.096, 0.0075, blue),
                (0.108, 0.0055, shine),
                (0.114, 0.0048, brass),
                (0.118, 0.005, gold),
                (0.121, 0.005, shine),
                (MOUTH, RIM, shine),
                (MOUTH, 0.0036, deep),
                (0.119, 0.0035, lining),
                (0.107, 0.0034, lining),
                (0.106, 0, lining),
            ],
            36,
        )
    }
