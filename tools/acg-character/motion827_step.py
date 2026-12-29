"""Drive the hips off the support foot and catch the swing in a forward lunge."""

import numpy as np
from scipy.ndimage import gaussian_filter1d, minimum_filter1d
from motion826_turn import step
from motion825_arc import UP
from motion822_body import norm, unit, dot, mv, tr, matrix, SIDES
from motion810_blades import swing
from motion821_arms import rotation
from motion822_solve import quat
from motion824_clock import _sample


def pulse(t, a, b, c, d):
    return step(t, a, b) * (1 - step(t, c, d))


def lead(q, t, plan, roll, jump):
    # Start the hip turn before the torso unwinds. The ankle rotates on
    # the ball of the foot and the stride opens before the trailing hand.
    right = plan["right"]
    begin = -15.75 if jump else -18 if roll else -29.75
    ix = np.arange(len(t), dtype=float)
    if right:
        advance = 0.46 if jump else 0.68 if roll else 1.18
        w = pulse(t, begin, begin + 5, -5, 0)
        hip = _sample(q["Hips"], ix + 4 * advance * w, True)
        foot = _sample(q["Hips"], ix + 4 * (advance + 0.85) * w, True)
        add = -7 * pulse(t, -9, -5, -3, 1)
    else:
        hip = foot = q["Hips"]
        add = 12 * pulse(t, -8, -4, -3, 1)
    H = matrix(q["Hips"])
    Y = rotation(UP, np.radians(add))
    return Y @ matrix(hip) @ tr(H), Y @ matrix(foot) @ tr(H)


def legs(q, W, t, k, plan):
    roll = "_roll_" in k
    jump = "_jump_" in k
    dash = k.endswith("_dash")
    right = plan["right"]
    stand = not (roll or jump or dash)
    event = plan["event"]
    root = W["Root"][0]
    H, B = W["Hips"]
    local, shoe = lead(q, t, plan, roll, jump)
    # Hip and ankle yaw are relative to the root.
    Y = root @ local @ tr(root)
    turn = root @ shoe @ tr(root)
    G = Y @ H
    q["Hips"] = quat(tr(root) @ G)
    pivot = B + mv(Y, W["Spine"][1] - B)
    delta = pivot - W["Spine"][1]
    # Aim to put the front knee above the toes. Preserve the original
    # airborne strike and catch the landing with the same staggered base.
    land = 8 if jump else 0
    push = pulse(
        t,
        2.5 if jump else -4.75 if dash else -9,
        9.5 if jump else -2.6,
        10 if jump else 7.5,
        22 if jump else 21,
    )
    advance = np.zeros_like(B)
    distance = 0.127 if jump else 0.052 if dash else 0.16
    if stand:
        distance = 0.175 if right else 0.208 if k.endswith("_l") else 0.17
    advance[:, 2] = push * distance
    # Keep the shoulder pivot at its original height when the pelvis twists.
    advance[:, 1] = -delta[:, 1]
    dest = {}
    scale = np.ones(len(t))
    for side in SIDES:
        u, low, f = [side + n for n in ("UpperLeg", "LowerLeg", "Foot")]
        U, A = W[u]
        L, K = W[low]
        F, P = W[f]
        foot = P.copy()
        spin = turn
        if side == "Left":
            # The foot sets before the hands get to the target. Keep that
            # contact fixed while the weapon is low.
            amt = 0.08 if jump else 0.12
            start = -4 if jump or dash else -9 if right else -15
            done = 7.75 if jump else -0.6 if dash else -1.8
            j = 4 * (event + land)
            target = P[j].copy()
            target[2] += (0.159 if right else 0.18) if stand else amt
            frac = pulse(t, start, done, 12 if jump else 11, 21)
            if dash:
                foot[:, 2] += 0.018 * pulse(t, -5, -1.5, 12, 20)
            else:
                foot += frac[:, None] * (target - P)
            if not jump and not dash:
                foot[:, 1] += 0.048 * 4 * frac * (1 - frac) * (1 - step(t, -2, 3))
            spin = Y
        elif right and not jump:
            # One support point for the turn. Do not lift the pivot foot
            # again while the stepping foot is still in the air.
            start = -21 if roll else -30
            target = P[event * 4].copy()
            target[2] -= 0.046 if roll else 0.075
            frac = pulse(t, start, start + 5, 12, 21)
            foot += frac[:, None] * (target - P)
        elif jump or roll:
            frac = pulse(t, -2 if jump else -11, 7.5 if jump else -5, 12, 21)
            foot[:, 2] -= frac * (0.04 if jump else 0.085)
        if stand and side == "Right":
            # Keep the support foot planted as the free knee advances.
            # A slight turn out makes room for the rear knee.
            spin = rotation(UP, np.radians(-24 * pulse(t, -10, -3, 10, 19))) @ spin
        socket = B + mv(Y, A - B)
        l1, l2 = norm(A - K), norm(P - K)
        safety = np.maximum(norm(P - A), l1 + l2 - 0.006)
        # Fade the extension near the reach limit of an airborne leg.
        for _ in range(18):
            proposed = P - socket + scale[:, None] * (foot - P - advance)
            scale[norm(proposed) > safety + 1e-7] *= 0.82
        dest[side] = (u, low, f, U, A, L, K, F, P, foot, socket, l1, l2, spin)
    scale = np.minimum(scale, gaussian_filter1d(minimum_filter1d(scale, 7), 3))
    advance *= scale[:, None]
    q["hip"] += mv(tr(root), advance)
    for side, (u, low, f, U, A, L, K, F, P, foot, socket, l1, l2, spin) in dest.items():
        ankle = P + scale[:, None] * (foot - P)
        v = ankle - socket - advance
        d = norm(v)
        ray = unit(v)
        # Transport the original knee arc without flipping the bend pole.
        along = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
        pole = mv(swing(mv(Y, P - A), ray), mv(Y, K - A))
        pole = unit(pole - ray * dot(pole, ray)[:, None])
        bend = unit(
            np.stack(
                [
                    np.full(len(t), 0.22 if side == "Left" else -0.5),
                    np.zeros(len(t)),
                    np.ones(len(t)),
                ],
                axis=1,
            )
        )
        bend = unit(bend - ray * dot(ray, bend)[:, None])
        weight = pulse(t, -1 if jump else -6, 8 if jump else -0.5, 11, 19)
        if stand and side == "Right":
            guide = np.broadcast_to(np.array([-1.0, 0.0, 0.55]), pole.shape)
            bend = unit(guide - ray * dot(ray, guide)[:, None])
        pole = unit(pole + (bend - pole) * (0.46 * weight)[:, None])
        knee = (
            ray * along[:, None]
            + pole * np.sqrt(np.maximum(0, l1 * l1 - along**2))[:, None]
        )
        thigh = swing(mv(Y, K - A), knee) @ Y @ U
        shin = swing(mv(Y, P - K), v - knee) @ Y @ L
        q[u] = quat(tr(G) @ thigh)
        q[low] = quat(tr(thigh) @ shin)
        q[f] = quat(tr(shin) @ spin @ F)
    return G, delta + advance
