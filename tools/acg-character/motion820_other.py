"""Refit defensive wrist bends on the original sockets, including dual sidearms."""

import numpy as np
from scipy.ndimage import gaussian_filter1d
from motion818_guards import world, mv, tr, norm, ease
from motion817_guards import wrist, dot, turn, swing, quat, unit

SIDES = ("Left", "Right")
DEFENSE = ("guard", "block", "parry")


def refit(q, W, side, w):
    upper, lower, hand = [side + i for i in ("UpperArm", "LowerArm", "Hand")]
    U, A = W[upper]
    L, E = W[lower]
    H, P = W[hand]
    n = unit(P - A)
    pole = unit(E - A - n * dot(E - A, n)[:, None])
    # Correct the elbow plane on its reach circle. Filter the angular choice
    # on the native 120 Hz keys, tapering to the original pose at both seams.
    f = H[:, :, 1]
    signed = -np.degrees(np.arctan2(dot(np.cross(pole, f), n), 1.07 - dot(f, pole)))
    steer = gaussian_filter1d(46 * np.tanh(signed / 46), 4)
    up = mv(turn(n, steer * w * ease(wrist(W, side), 18, 47)), E - A)
    U2 = swing(E - A, up) @ U
    L2 = swing(P - E, P - A - up) @ L
    for key, m in [
        (upper, tr(W[side + "Shoulder"][0]) @ U2),
        (lower, tr(U2) @ L2),
        (hand, tr(L2) @ H),
    ]:
        q[key][w > 0] = quat(m)[w > 0]


def apply(s):
    stems = (
        "ranged_arc_l",
        "ranged_arc_r",
        "ranged_cone_l",
        "ranged_cone_r",
        "dagger_wand_1h_ranged",
        "revolver_1h_line",
        "blowgun_shot",
        "harpoon_reel",
    )
    for k, r in s.menu.items():
        if r.get("mode") not in DEFENSE or r["stem"] not in stems:
            continue
        q = s.read(k)
        W = world(q, s.b)
        f = q["time"] * 30
        w = ease(f, 0, 6) * (1 - ease(f, f[-1] - 6, f[-1]))
        for side in SIDES:
            if wrist(W, side).max() >= 50:
                refit(q, W, side, w)
        changed = world(q, s.b)
        for side in SIDES:
            H, pos = W[side + "Hand"]
            new_H, new_pos = changed[side + "Hand"]
            assert np.max(abs(new_H - H)) < 1e-5 and norm(new_pos - pos).max() < 1e-6, k
        s.put(k, q)
