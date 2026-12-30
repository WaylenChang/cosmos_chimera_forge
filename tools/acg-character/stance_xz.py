"""Horizontal no-slip fit on the existing native-rate vertical IK tracks."""

import numpy as np
from scipy.optimize import lsq_linear
from support_ik import SIDES, align, correct as vertical, floor, pose, require, unit

# Model-space travel per native 30 Hz interval. Rounded stance medians on
# the vertical control. Crouched motion travels backwards in this bank.
LATERAL = dict(chr_sneak_move=-0.0125, chr_run=0.0065)
TRAVEL = dict(
    chr_walk=0.040,
    chr_run=0.133,
    chr_sneak_move=0.025,
    chr_crouch_move=-0.0145,
    chr_jump=0.0,
)


def sample(get, surface, n, clip):
    step = np.zeros((n, 3))
    heights = floor(get, surface, step)
    step[:, 0] += LATERAL.get(clip, 0.0)
    step[:, 2] += TRAVEL[clip]
    return heights, step[:-1, [0, 2]]


def fit(ankle, height, velocity, clip):
    # Minimize contact velocity with a curvature penalty. The last gait key
    # shares its offset with the first, including the acceleration term.
    n = len(height)
    cyclic = clip != "chr_jump"
    basis = np.eye(n - int(cyclic))
    if cyclic:
        basis = np.vstack((basis, basis[0]))
    diff = np.diff(basis, axis=0)
    bend = np.diff(np.vstack((diff[-1], diff)) if cyclic else diff, axis=0)
    support = np.maximum(height[:-1], height[1:]) <= 0.005
    free = np.clip((0.040 - height) / 0.035, 0, 1)
    if not cyclic:
        free[10:22] = 0
        free[[0, -1]] = 0
    delta = np.zeros_like(ankle)
    for axis, vel in zip((0, 2), velocity.T):
        # Pin the extrema and constrain every key to the authored excursion.
        x = ankle[:, axis]
        lo = np.maximum(x.min() - x, -0.035 * free)
        hi = np.minimum(x.max() - x, 0.035 * free)
        if cyclic:
            lo[0] = max(lo[0], lo[-1])
            hi[0] = min(hi[0], hi[-1])
        active = np.flatnonzero(
            (lo[: basis.shape[1]] < -1e-8) & (hi[: basis.shape[1]] > 1e-8)
        )
        if len(active):
            mat = np.vstack((diff[support], 0.24 * bend, 0.055 * basis))
            rhs = np.zeros(len(mat))
            rhs[: support.sum()] = -vel[support]
            sol = lsq_linear(
                mat[:, active], rhs, bounds=(lo[active], hi[active]), method="bvls"
            )
            require(sol.success, clip)
            delta[:, axis] = basis[:, active] @ sol.x
    return delta, support


def apply(rig, data, side, delta, cyclic):
    get = pose(rig, data)
    upper, lower, foot = [side + x for x in ("UpperLeg", "LowerLeg", "Foot")]
    parent = get(rig.parents[upper])[0]
    thigh, h = get(upper)
    shin, k = get(lower)
    roll, a = get(foot)

    def length(x):
        return np.linalg.norm(x, axis=1, keepdims=True)

    u, v = length(k - h), length(a - k)
    # Shorten only the horizontal correction at reach limits, never raise the foot.
    radius = np.maximum(length(a - h), u + v - 0.0004)
    aa = length(delta) ** 2
    bb = ((a - h) * delta).sum(1, keepdims=True)
    slack = np.maximum(0, radius**2 - length(a - h) ** 2)
    fraction = np.clip((np.sqrt(bb**2 + aa * slack) - bb) / np.maximum(aa, 1e-20), 0, 1)
    fraction[aa < 1e-18] = 0
    if cyclic:
        fraction[[0, -1]] = min(fraction[0, 0], fraction[-1, 0])
    goal = a + fraction * delta
    axis = unit(goal - h)
    pole = unit(k - h - axis * ((k - h) * axis).sum(1, keepdims=True))
    r = length(goal - h)
    along = (u * u - v * v + r * r) / (2 * r)
    knee = h + axis * along + pole * np.sqrt(np.maximum(0, u * u - along**2))
    top = align(k - h, knee - h) * thigh
    bottom = align(a - k, goal - knee) * shin
    for name, rot in [
        (upper, parent.inv() * top),
        (lower, top.inv() * bottom),
        (foot, bottom.inv() * roll),
    ]:
        old = data[name, "rotation"]
        q = rot.as_quat()
        q[(q * old).sum(1) < 0] *= -1
        data[name, "rotation"] = np.where(length(goal - a) > 1e-7, q, old).astype("<f4")


def clearance(get, surfaces, style, side, clip, ankle, height, velocity):
    # Release dragging toes only during double contact when the other sole
    # carries the stride. A reversing sole alone is insufficient evidence.
    lift = np.zeros(len(ankle))
    if clip not in ("chr_walk", "chr_sneak_move", "chr_crouch_move"):
        return lift
    other = SIDES[1 - SIDES.index(side)]
    ground, opposite = sample(get, surfaces[style, other], len(ankle), clip)
    direction = np.sign(TRAVEL[clip])
    reverse = direction * (velocity[:, 1] - TRAVEL[clip]) > 0.002
    planted = direction * (opposite[:, 1] - TRAVEL[clip]) < -0.005
    phase = (reverse & planted).astype(float)
    load = np.maximum(phase, np.roll(phase, 1))
    smooth = 0.6 * load + 0.2 * (np.roll(load, 1) + np.roll(load, -1))
    desired = 0.013 * np.r_[smooth, smooth[0]]
    vertical = ankle[:, 1]
    lift = np.clip(desired - height, 0, np.maximum(0, vertical.max() - vertical))
    lift[(ground > 0.005) | (vertical <= vertical.min() + 1e-7)] = 0
    lift[[0, -1]] = min(lift[0], lift[-1])
    return lift


def correct(rig, surfaces, style, clip, data):
    base, _ = vertical(rig, surfaces, style, clip, data)
    out = base.copy()
    stats = {}
    for side in SIDES:
        before = pose(rig, base)
        foot = side + "Foot"
        rot, a = before(foot)
        surface = surfaces[style, side]
        y, vel = sample(before, surface, len(a), clip)
        lift = clearance(before, surfaces, style, side, clip, a, y, vel)
        delta, mask = fit(a, y, vel, clip)
        delta[:, 1] = lift
        # Reach clipping and changes in the lowest material point can increase
        # path length even when the quadratic objective decreases. Validate in skin space.
        for gain in (1.0, 0.75, 0.5, 0.25, 0.0):
            trial = out.copy()
            offset = delta.copy()
            offset[:, [0, 2]] *= gain
            apply(rig, trial, side, offset, clip != "chr_jump")
            after = pose(rig, trial)
            rot2, b = after(foot)
            z, final = sample(after, surface, len(a), clip)
            errors = np.array(
                [np.linalg.norm(v[mask], axis=1) * 1000 for v in (vel, final)]
            )
            if (
                errors[1].sum() <= errors[0].sum() + 0.001
                and errors[1].max(initial=0) <= errors[0].max(initial=0) + 0.01
            ):
                out = trial
                break
        span = np.max(abs(np.ptp(a, axis=0) - np.ptp(b, axis=0))) * 1000
        roll = np.max((rot.inv() * rot2).magnitude()) * 180 / np.pi
        drift = np.max(abs(z - y - lift)) * 1000
        kept = mask & (np.maximum(z[:-1], z[1:]) <= 0.005)
        stance = np.array(
            [np.linalg.norm(v[kept], axis=1) * 1000 for v in (vel, final)]
        )
        require(
            span < 0.01 and roll < 0.001 and drift < 0.05,
            (clip, side, span, roll, drift),
        )
        require(errors[1].sum() <= errors[0].sum() + 0.1, (clip, side, errors.sum(1)))
        stats[side] = dict(
            gain=gain,
            retained=int(kept.sum()),
            stance_mm=stance.sum(1),
            stance_peak=stance.max(1, initial=0),
            lift_mm=lift * 1000,
            steps=int(mask.sum()),
            travel_mps=[30 * LATERAL.get(clip, 0.0), 30 * TRAVEL[clip]],
            indices=np.flatnonzero(mask),
            slip_mm=errors.sum(1),
            peak_mm=errors.max(1, initial=0),
            floor_error_mm=drift,
            min_mm=z.min() * 1000,
            roll_deg=roll,
            span_error_mm=span,
            correction_mm=(b - a) * 1000,
            seam_mm=np.linalg.norm((b - a)[-1] - (b - a)[0]) * 1000,
        )
    return out, stats
