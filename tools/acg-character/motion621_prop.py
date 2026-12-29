"""Preview mesh in actor space. The mouth end is on +Y."""

import numpy as np
from motion505_prop import lathe

MOUTH = 0.092
TIP = -0.349
RIM = 0.005
OFFSET = np.array([0, 0.0225, 0.09770])


def geometry():
    dark = [0.06, 0.095, 0.14]
    jade = [0.05, 0.46, 0.42]
    gold = [0.88, 0.48, 0.13]
    body = lathe(
        [
            (TIP, 0.008, gold),
            (-0.336, 0.008, gold),
            (-0.335, 0.007, jade),
            (-0.081, 0.009, jade),
            (-0.073, 0.013, gold),
            (-0.064, 0.014, gold),
            (-0.059, 0.016, dark),
            (0.054, 0.016, dark),
            (0.059, 0.014, gold),
            (0.064, 0.011, jade),
            (0.074, 0.006, jade),
            (MOUTH, RIM, gold),
            (MOUTH, 0.003, dark),
            (0.059, 0.003, dark),
            (TIP, 0.003, dark),
            (TIP, 0.008, gold),
        ],
        16,
    )
    dart = lathe(
        [
            (-0.05, 0, gold),
            (-0.032, 0.0027, gold),
            (-0.026, 0.0019, dark),
            (0.021, 0.0019, jade),
            (0.027, 0.0028, gold),
            (0.03, 0.0028, gold),
            (0.03, 0, gold),
        ],
        10,
    )
    return {"tube": body, "dart": dart}
