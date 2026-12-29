"""Guide a loaded elbow along its free circle with the palm and shaft fixed."""

import numpy as np
from motion822_body import world, unit, mv, tr
from motion810_blades import swing
from motion822_solve import quat
from motion821_arms import rotation
from motion826_turn import step


def swivel(q, b, side, time, window, degrees, *, leg=False):
    a, b0, c, d = window
    angle = np.radians(degrees) * step(time, a, b0) * (1 - step(time, c, d))
    W = world(q, b)
    parts = (
        ("UpperLeg", "LowerLeg", "Foot") if leg else ("UpperArm", "LowerArm", "Hand")
    )
    parent = "Hips" if leg else side + "Shoulder"
    u, lw, h = [side + n for n in parts]
    U, A = W[u]
    L, E = W[lw]
    H, P = W[h]
    ray = unit(P - A)
    G = A + mv(rotation(ray, angle), E - A)
    upper = swing(E - A, G - A) @ U
    lower = swing(P - E, P - G) @ L
    for name, value in [
        (u, tr(W[parent][0]) @ upper),
        (lw, tr(upper) @ lower),
        (h, tr(lower) @ H),
    ]:
        q[name][angle != 0] = quat(value)[angle != 0]


def clear(q, b, k, held, t):
    if k == "chr_atk_sword_2h_sweep":
        swivel(q, b, "Right", t, (5, 9, 11, 18), -16)
    if k.endswith("_sweep_r") and held in ("axe", "hammer"):
        swivel(q, b, "Left", t, (17, 24, 28, 33), 32 if held == "axe" else 24)
    if k == "chr_atk_scythe_roll_right":
        swivel(q, b, "Left", t, (31, 34, 37, 43), -24, leg=True)
    if k.endswith("_dash") and held in ("blade", "scythe", "staff"):
        swivel(q, b, "Right", t, (18, 20.9, 23, 29), -28)
        if held == "blade":
            swivel(q, b, "Left", t, (20, 22, 24, 30), 14)
