"""Target local residuals after fitting. All targets are measured on 822D."""

import numpy as np
from scipy.ndimage import gaussian_filter1d, maximum_filter1d
from motion810_blades import matrix, mv, tr, swing
from motion821_arms import ramp, rotation, soften_crossing
from motion822_body import norm, unit, dot
from motion822_solve import quat, relax_elbow
from motion823_arms import PARTS, load, excess, project


def frames(q, W, side):
    current = dict(W)
    prev = "UpperChest"
    for part in PARTS:
        n = side + part
        M, B = current[prev]
        pt = B + mv(M, mv(tr(W[prev][0]), W[n][1] - W[prev][1]))
        current[n] = M @ matrix(q[n]), pt
        prev = n
    return current


def heal(q, W, side, hz, loop, cut, anchors=()):
    keys = [side + n for n in PARTS]
    V = frames(q, W, side)
    (S, C), (U, A), (L, E), (H, P) = [V[n] for n in keys]
    _, A0 = W[keys[1]]
    _, E0 = W[keys[2]]
    sign = 1 if side == "Left" else -1
    step = hz // 30
    t = np.arange(len(P)) / step
    weight = ramp((t - cut / step) / 3) if cut >= 0 else np.ones(len(P))
    length = (norm(A - C), norm(E - A), norm(P - E))
    r, f = load(unit(P - E), H, sign)
    prior, _ = load(unit(P - E0), H, sign)
    X, Y = A, E
    oldPeak = abs(excess(prior, "radial")).max()
    # Distribute the adjustment on both sides of a radial peak, with
    # a constant bend side for nearly straight spinning attacks.
    if oldPeak > 1e-5 and abs(excess(r, "radial")).max() > oldPeak * 0.82:
        for j in range(8):
            d = unit(P - Y)
            val, _ = load(d, H, sign)
            err = excess(val, "radial")
            strength = np.maximum(0, abs(err) - 0.81 * oldPeak)
            if strength.max() < 0.0008:
                break
            direction = unit(-sign * H[:, :, 0] - d * np.sin(val)[:, None])
            drive = direction * np.sign(err[:, None])
            value = gaussian_filter1d(np.minimum(strength * 0.15, 0.004), 0.48 * step)
            push = drive * (value * weight)[:, None]
            # Near the signed deviation pole a direction can change between
            # adjacent keys. Keep its impulse local and preserve elbow side.
            shift = 0.62 * push + 0.38 * gaussian_filter1d(push, 0.51 * step, axis=0)
            oldX, oldY = X, Y
            Y = Y + shift * weight[:, None]
            for _ in range(5):
                X, Y = project(C, X, Y, P, length)
            oldAxis = unit(P - A0)
            pole = unit(E0 - A0 - oldAxis * dot(oldAxis, E0 - A0)[:, None])
            newAxis = unit(P - X)
            arm = Y - X
            inv = dot(arm - newAxis * dot(newAxis, arm)[:, None], pole) < 0
            if inv.any():
                # Preserve the old pole locally at full extension.
                w = gaussian_filter1d(
                    maximum_filter1d(inv.astype(float), size=step + 1), step * 0.45
                )
                X = X + (oldX - X) * w[:, None]
                Y = Y + (oldY - Y) * w[:, None]
        for _ in range(9):
            X, Y = project(C, X, Y, P, length)
        assert abs(norm(Y - X) - length[1]).max() < 1e-7
        S = swing(A - C, X - C) @ S
        U = swing(E - A, Y - X) @ U
        L = swing(P - E, P - Y) @ L
        A, E = X, Y
    # At maximum reach the swivel vanishes. Transport a tiny lateral
    # bend through the peak instead of flipping the pole by half a turn.
    v, _ = load(unit(P - E), H, sign)
    severity = abs(excess(v, "radial"))
    if oldPeak > 0.1 and severity.max() >= oldPeak * 0.99:
        t0 = t[severity.argmax()]
        mix = (1 - ramp(np.maximum(0, abs(t - t0) - 1) / 4)) * weight
        axis0 = unit(P - A0)
        pole = unit(E0 - A0 - axis0 * dot(axis0, E0 - A0)[:, None])
        lateral = unit(np.cross(axis0, pole))
        push = lateral * 0.009
        d = unit(P - E0)
        wanted = unit(-sign * H[:, :, 0] - d * np.sin(prior)[:, None]) * np.sign(
            prior[:, None]
        )
        if dot(lateral, wanted)[severity.argmax()] < 0:
            push = -push
        X = A + (A0 - A) * mix[:, None]
        Y = E + (E0 - E) * mix[:, None]
        for j in range(5):
            Y = Y + (push * 0.20 + wanted * 0.0018) * mix[:, None]
            for _ in range(4):
                X, Y = project(C, X, Y, P, length)
        rr, _ = load(unit(P - Y), H, sign)
        if abs(excess(rr, "radial")).max() < severity.max():
            S = swing(A - C, X - C) @ S
            U = swing(E - A, Y - X) @ U
            L = swing(P - E, P - Y) @ L
            A, E = X, Y
    axis = unit(P - A)
    center = axis * dot(axis, E - A)[:, None]
    radial = E - A - center
    turn = np.zeros(len(P))
    # Lower a boundary elbow using the free swivel only. The cartesian
    # path of the hand, the blade and the elbow bend are unchanged.
    for j in (0, -1, *[step * i for i in anchors]):
        if j == 0 and cut >= 0 or (E - A)[j, 1] < -0.0002 or (E0 - A0)[j, 1] > 0:
            continue
        y = radial[j, 1]
        z = np.cross(axis[j], radial[j])[1]
        best = np.arctan2(z, y)
        target = np.arccos(
            np.clip((-0.002 - center[j, 1]) / max(np.hypot(y, z), 1e-9), -1, 1)
        )
        phi = best - np.copysign(max(abs(best), target), best)
        turn += (1 - ramp(abs(t - t[j]) / 6)) * phi
    if hz == 120:
        turn = soften_crossing(t, max(cut / step, 0), axis, center, radial, turn)
    dst = A + center + mv(rotation(axis, turn), radial)
    U = swing(E - A, dst - A) @ U
    L = swing(P - E, P - dst) @ L
    for n, M, K in zip(keys, (W["UpperChest"][0], S, U, L), (S, U, L, H)):
        q[n][cut + 1 :] = quat(tr(M) @ K)[cut + 1 :]
    if np.min(dot(unit(dst - A), unit(P - dst))) < np.cos(np.radians(150)):
        relax_elbow(q, frames(q, W, side), side, weight, hz)


def sweep(q, W):
    # During the rightward greatsword pass the support wrist goes through
    # the radial pole around tick 11. Move the two links on one reach circle
    # through the fast interval, preserving the elbow bend and cutting edge.
    V = frames(q, W, "Left")
    S = V["LeftShoulder"][0]
    U, A = V["LeftUpperArm"]
    L, _ = V["LeftLowerArm"]
    H, P = V["LeftHand"]
    phase = np.maximum(0, abs(q["time"] * 30 - 11) - 2) / 5
    D = rotation(unit(P - A), -0.43 * (1 - ramp(phase)))
    q["LeftUpperArm"] = quat(tr(S) @ D @ U)
    q["LeftHand"] = quat(tr(D @ L) @ H)
