"""Lock the heavy rear glove at the butt and let only the guide hand slide."""

from motion816_heavy import (
    AXES,
    BONES,
    h,
    np,
    world,
    mv,
    grips,
    align_arm,
    arms,
    solve,
    chest,
)
from motion814_heavy import rot
from motion817_heavy_lift import downward
from motion817_heavy import carry as previous
from motion815_travel import phase, ease
from motion797_floor import hull


TAIL = -0.280


def carry(stem):
    return {"Left": TAIL, "Right": previous(stem)["Right"]}


def fit(q, k, e, v):
    t = phase(q)
    W = world(q, h.b)
    original = q["origin"].copy()
    axis = q["rotation"][:, :, 1]
    g = grips(q)
    shift = TAIL - g["Left"][0][:, 1]
    g["Left"][0][:, 1] = TAIL
    off = {d: mv(q["rotation"], g[d][0]) for d in h.SIDES}
    # Both reach spheres are expressed in the same handle-origin coordinates.
    A, B = [W[d + "UpperArm"][1] - off[d] for d in h.SIDES]
    mid = (A + B) * 0.5
    target = original - 0.5 * shift[:, None] * axis
    ground = -(q["rotation"][:, 1] @ v.T).min(1)
    target[:, 1] = np.maximum(target[:, 1], np.minimum(original[:, 1], ground + 0.009))
    if downward(k):
        dt = t - e[0]
        w = ease(dt, 4, 8) * (1 - ease(dt, 15, 22))
        target[:, 1] += (original[:, 1] - target[:, 1]) * w
    cap = 0.37155 - 0.012 * ease(abs(shift), 0, 0.32)
    # Clamp elevation to the common vertical interval before solving in XZ.
    X = [0, 2]
    width = np.linalg.norm(A[:, X] - B[:, X], axis=1)

    def radii(y):
        return [np.sqrt(np.maximum(0, cap**2 - (p[:, 1] - y) ** 2)) for p in (A, B)]

    lo = mid[:, 1]
    hi = target[:, 1]
    for _ in range(17):
        test = (lo + hi) / 2
        a, b = radii(test)
        inside = (a + b >= width + 0.001) & (a > 0) & (b > 0)
        lo, hi = np.where(inside, test, lo), np.where(inside, hi, test)
    a, b = radii(target[:, 1])
    y = np.where((a + b >= width + 0.001) & (a > 0) & (b > 0), target[:, 1], lo)
    target[:, 1] = y
    for _ in range(28):
        for pos, r in zip((A, B), radii(y)):
            ray = target[:, X] - pos[:, X]
            dist = np.linalg.norm(ray, axis=1)
            target[:, X] -= (
                ray * np.maximum(0, 1 - r / np.maximum(dist, 1e-10))[:, None]
            )
    mask = abs(shift) > 1e-6
    shrunk = {d: target + off[d] for d in h.SIDES}
    for d in h.SIDES:
        length = np.linalg.norm(shrunk[d] - W[d + "UpperArm"][1], axis=1)
        assert length.max() < 0.3721, (k, d, length.max())
        tmp = dict(q)
        align_arm(tmp, W, d, shrunk[d], np.broadcast_to(np.eye(3), q["rotation"].shape))
        for b in ("UpperArm", "LowerArm", "Hand"):
            q[d + b][mask] = tmp[d + b][mask]
    q["origin"][mask] = target[mask]
    return q


def roll(q, k, stem, v):
    # Carry the rear hand outboard of the folded knee. On the free
    # inversion pitch the working end clear of the leg after the tuck.
    t = phase(q)
    front = k in ("chr_adv_" + stem + "_roll_forward", "chr_atk_" + stem + "_roll")
    right = k.endswith("_roll_right")
    if not (front or right):
        return
    B = chest(q)[1]
    center = sum(x[-1] for x in arms(q).values()) * 0.5
    # The broad mallet needs its head outside the knees one tick earlier.
    # Its lateral roll only requires a short lift off the folded leg.
    hammer = stem == "axe_hammer_2h"
    if front:
        start, end = 22, 27 if hammer else 28
    else:
        start, end = (22, 27) if hammer else (28, 35)
    steer = ease(t, 13, 22) * (1 - ease(t, start, end))
    if hammer and front:
        # Preserve the measured knee clearance on the approach through 24.
        steer = ease(t, 13, 22) * (1 - ease(t, 22, 28))
    turn = (
        ease(t, 23, end) * (1 - ease(t, 28, 34))
        if k.endswith("_roll_forward")
        else 0 * t
    )
    carry_offset = [0.035, 0, -0.025] if right and hammer else [0.085, 0, -0.06]
    travel, pitch = (0.06, -10) if hammer else (0.04, -7)
    center += steer[:, None] * (B @ np.array(carry_offset))
    if hammer and front:
        baseline = (
            ease(t, 23, 28) * (1 - ease(t, 28, 34))
            if k.endswith("_roll_forward")
            else 0 * t
        )
        blend = ease(t, 24, 27)
        turn = baseline * (1 - blend) + turn * blend
        travel = 0.04 + 0.02 * blend
        pitch = -7 - 3 * blend
    center += (turn * travel)[:, None] * (B[:, :, 2] + q["rotation"][:, :, 1])
    solve(
        q,
        q["rotation"] @ rot("x", pitch * turn),
        center,
        grips(q),
        (turn + steer) > 0,
        v,
        cap=0.364,
    )


def apply(s):
    h.b = h.source.b = s.b
    for k, r in s.menu.items():
        stem = r.get("stem")
        if stem not in AXES or r["family"] != "heavy":
            continue
        q = s.read(k)
        v = hull(s.kit(r["camera"])["parts"][s.track(k)["held"]])
        fit(q, k, s.clips[k]["extras"]["events30"], v)
        roll(q, k, stem, v)
        s.put(k, q)
    for k, r in s.routes.items():
        if s.menu[k].get("stem") not in AXES:
            continue
        n, j = 4 * r["tick"] + 1, 4 * r["offset"]
        for bone in (*BONES, "origin", "rotation"):
            s.edits[k][bone][:n] = s.edits[r["from"]][bone][j : j + n]
