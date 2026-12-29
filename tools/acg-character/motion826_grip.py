"""Turn the hand frames on the shaft without changing palm order or reach."""

import numpy as np
from scipy.ndimage import gaussian_filter1d as blur, minimum_filter1d
from motion822_body import SIDES, norm, mv, tr
from motion821_arms import rotation
from motion810_blades import align_arm


def settle(q, W, b, t, D, P, M, shift, phase, start, held):
    ref = mv(tr(D), shift)
    reach = []
    for side in SIDES:
        A, E, H = [W[side + n][1] for n in ("UpperArm", "LowerArm", "Hand")]
        reach.append(
            (A, H, np.maximum(norm(H - A) + 1e-8, norm(E - A) + norm(H - E) - 0.003))
        )

    def roll(w):
        # Roll within the palm for large rotations of a cylindrical handle.
        # Transport the fingers with the palm over the available wrist arc.
        return rotation(M[:, :, 1], w * 0.43 * np.tanh(phase / 0.57))

    w = np.ones(len(t))
    for _ in range(14):
        J = roll(w)
        for A, H, available in reach:
            d = norm(P + mv(J, H - P) + ref * w[:, None] - A) - available
            w[d > 0] *= 0.64
    w[w < 0.003] = 0
    w = np.minimum(w, blur(minimum_filter1d(w, 13), 3.5))
    if start == -12.75 and held == "axe":
        from motion826_turn import step

        w *= 1 - step(t, 3, 7) * (1 - step(t, 10, 14))
    J = roll(w)
    for side in SIDES:
        target = P + mv(J, W[side + "Hand"][1] - P) + ref * w[:, None]
        align_arm(q, W, side, target, J)
    return shift * w[:, None]
