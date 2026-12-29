"""Constrained motion edits for 821E. All operations act on native keys."""

import numpy as np
from scipy.ndimage import gaussian_filter1d as blur, distance_transform_edt
from scipy.spatial.transform import Rotation as R
from motion810_blades import swing, mv, tr, matrix
from motion821_arms import ramp, rotation, SIDES, apply_arm
from motion822_body import unit, norm, dot, angle, runs, LIMITS, GAITS, sole, world
from scipy.ndimage import maximum_filter1d


def quat(m):
    return R.from_matrix(m).as_quat()


def scaled(m, w):
    return R.from_rotvec(w[:, None] * R.from_matrix(m).as_rotvec()).as_matrix()


def delay(x, frames):
    return x[np.maximum(0, np.arange(len(x)) - frames)]


def bounded(x, maximum):
    return x * np.minimum(1, maximum / np.maximum(1e-9, norm(x)))[:, None]


def pin(q, W, b, side, mask, belt, gait, w, hz):
    upper, lower, foot = [side + n for n in ("UpperLeg", "LowerLeg", "Foot")]
    U, A = W[upper]
    L, K = W[lower]
    F, P = W[foot]
    offset = np.zeros_like(P)
    f = sole(W, b, side)
    track = f.mean(1) + belt
    rotvec = np.zeros_like(P)
    for i, j in runs(mask):
        # Keep the stance centroid fixed in the travelling frame. Preserve
        # the first/last anchor when contact straddles the periodic seam.
        center = i if i == 0 else j - 1 if j == len(P) else (i + j) // 2
        correction = track[center] - track[i:j]
        correction[:, 1] = 0
        axis = R.from_matrix(F[center] @ tr(F[i:j])).as_rotvec()
        offset[i:j] = bounded(correction, 0.064 if gait else 0.036)
        rotvec[i:j] = bounded(axis, 0.095)
    if mask.any():
        dist, idx = distance_transform_edt(~mask, return_indices=True)
        weight = (1 - ramp(dist / (0.115 * hz))) * w
        mid = f.mean(1) - P
        D = R.from_rotvec(
            blur(rotvec[idx[0]] * weight[:, None], 0.014 * hz, axis=0)
        ).as_matrix()
        shift = (
            blur(offset[idx[0]] * weight[:, None], 0.014 * hz, axis=0)
            + mid
            - mv(D, mid)
        )
        target = P + shift
        # Clamp the target before full extension, preserving the original
        # knee plane and any straighter authored pose. Never stretch a bone.
        a, c = norm(K - A), norm(P - K)
        d = norm(target - A)
        ray = unit(target - A)
        reach = np.maximum(a + c - 0.0016, norm(P - A))
        d = np.clip(d, abs(a - c) + 1e-5, reach)
        along = (a * a - c * c + d * d) / (2 * d)
        pole = unit(K - A - ray * dot(K - A, ray)[:, None])
        knee = (
            A
            + ray * along[:, None]
            + pole * np.sqrt(np.maximum(0, a * a - along**2))[:, None]
        )
        thigh = swing(K - A, knee - A) @ U
        shin = swing(P - K, A + ray * d[:, None] - knee) @ L
        # Limit rapid plane changes close to the knee singularity.
        move = np.maximum(
            R.from_matrix(thigh @ tr(U)).magnitude(),
            R.from_matrix(shin @ tr(L)).magnitude(),
        )
        scale = np.minimum(1, 0.185 / np.maximum(1e-8, move))
        thigh = scaled(thigh @ tr(U), scale) @ U
        shin = scaled(shin @ tr(L), scale) @ L
        F = scaled(D, scale) @ F
    else:
        thigh, shin = U, L
    if gait and mask.any():
        # Swing FK. Hip flexion leads the lower leg, then extension
        # collects the foot before contact. No IK target in mid-swing.
        air = np.maximum(0, np.min(f[:, :, 1], axis=1))
        rise = ramp((air - 0.006) / 0.066) * ramp((dist / hz - 0.045) / 0.09)
        axis = W["Hips"][0][:, :, 0]
        lift = rotation(axis, -0.047 * w * rise)
        trail = rotation(
            axis, 0.066 * w * delay(rise, round(hz * 0.035)) * ramp(dist / (hz * 0.1))
        )
        thigh = lift @ thigh
        shin = lift @ trail @ shin
        F = lift @ trail @ F
    q[upper] = quat(tr(W["Hips"][0]) @ thigh)
    q[lower] = quat(tr(thigh) @ shin)
    q[foot] = quat(tr(shin) @ F)


def posture(q, W, b, w, gait):
    # Twist on each segment's own child axis. The upper chest and
    # both shoulder anchors remain in the authored world frame.
    H, S, C, T = [W[n][0] for n in ("Hips", "Spine", "Chest", "UpperChest")]
    left = W["LeftFoot"][1] - W["RightFoot"][1]
    phase = np.clip(dot(left, H[:, :, 2]) / 0.55, -1, 1)
    gain = {"run": 0.076, "walk": 0.059, "sneak": 0.035, "sprint": 0.078}.get(
        gait, 0.022
    )
    yaw = -gain * w * phase

    def axis(n, p):
        return unit(W[n][1] - W[p][1])

    D = rotation(axis("Spine", "Hips"), yaw)
    hips = D @ H
    spine = rotation(axis("Chest", "Spine"), -0.48 * yaw) @ S
    chest = rotation(axis("UpperChest", "Chest"), -0.94 * yaw) @ C
    q["Hips"] = quat(tr(W["Root"][0]) @ hips)
    q["Spine"] = quat(tr(hips) @ spine)
    q["Chest"] = quat(tr(spine) @ chest)
    q["UpperChest"] = quat(tr(chest) @ T)
    for side in SIDES:
        name = side + "UpperLeg"
        q[name] = quat(tr(hips) @ H @ matrix(q[name]))
    if gait:
        head = W["Head"][0]
        # Attenuate stride oscillation while retaining the intended heading.
        ref = R.from_matrix(head).mean().as_matrix()
        correction = scaled(ref @ tr(head), w * 0.36)
        q["Head"] = quat(tr(W["Neck"][0]) @ correction @ head)


def arm(q, W, side, w, hz, free):
    upper, lower, hand = [side + n for n in ("UpperArm", "LowerArm", "Hand")]
    if free:
        for n, ms in ((lower, 0.025), (hand, 0.05)):
            m = matrix(q[n])
            q[n] = quat(scaled(delay(m, round(ms * hz)) @ tr(m), w * 0.7) @ m)
        return
    U, A = W[upper]
    L, E = W[lower]
    H, P = W[hand]
    ray = unit(P - A)
    arm = E - A
    circ = arm - ray * dot(arm, ray)[:, None]
    # A grip constrains the palm. Move the elbow on its reach circle.
    # The lagged bend plane and forearm twist supply independent timing.
    follow = delay(circ, max(1, round(0.024 * hz)))
    lag = np.arctan2(dot(ray, np.cross(circ, follow)), dot(circ, follow))
    radius = ramp(norm(circ) / 0.042)
    sign = 1 if side == "Left" else -1

    def cost(theta):
        forearm = unit(P - E + circ - mv(rotation(ray, theta), circ))
        x, y, z = mv(tr(H), forearm).T
        dev = np.degrees(np.arcsin(np.clip(-sign * x, -1, 1)))
        flex = np.degrees(np.arctan2(-z, y))

        def loss(x, name):
            return (x - np.clip(x, *LIMITS[name])) ** 2

        return loss(dev, "radial") + loss(flex, "flex") + theta**2 * 48

    theta = np.clip(0.4 * lag, -0.11, 0.11)
    # Bracket on both sides. A finite, smooth swivel avoids flipping the elbow.
    best = cost(theta)
    choice = theta.copy()
    for step in (0.10, -0.10, 0.22, -0.22, 0.34, -0.34):
        trial = theta + step
        err = cost(trial)
        choice = np.where(err < best, trial, choice)
        best = np.minimum(best, err)
    theta = w * radius * blur(choice, 0.093 * hz)
    elbow = E - circ + mv(rotation(ray, theta), circ)
    # Keep the loaded palm's absolute orientation. Delay only roll around
    # the actual elbow-to-hand axis, compensating on the wrist channel.
    d = unit(P - E)
    lagged = delay(L, max(1, round(0.045 * hz))) @ tr(L)
    roll = np.clip(dot(d, R.from_matrix(lagged).as_rotvec()), -0.24, 0.24)
    twist = rotation(d, w * 0.36 * blur(roll, 0.036 * hz))
    apply_arm(q, W, side, elbow, P, w > 0, (U, twist @ L))


def smooth(q, n, w, hz):
    m = matrix(q[n])
    v = R.from_matrix(m[1:] @ tr(m[:-1])).as_rotvec()
    mag = norm(np.diff(v, axis=0))
    if not np.any(mag > np.deg2rad(10) * 30 / hz):
        return
    avg = blur(m, 0.034 * hz, axis=0, mode="nearest")
    target = R.from_matrix(avg).as_matrix()
    q[n] = quat(scaled(target @ tr(m), w * 0.85) @ m)


def relax_elbow(q, W, side, w, hz):
    # Open an overfolded elbow by moving the clavicle on its own sphere.
    # Both palm transforms and the two link lengths remain constrained.
    shoulder, u, lower_name, h = [
        side + n for n in ("Shoulder", "UpperArm", "LowerArm", "Hand")
    ]
    T, C = W[shoulder]
    U, A = W[u]
    L, E = W[lower_name]
    H, P = W[h]
    a = norm(E - A)
    b = norm(P - E)
    want = np.sqrt(
        a * a + b * b + 2 * a * b * np.cos(np.deg2rad(LIMITS["elbow"][1] - 0.6))
    )
    if np.all(norm(P - A) >= want):
        return
    axis = unit(np.cross(A - C, C - P))
    x = norm(A - C)
    y = norm(P - C)
    target = np.arccos(np.clip((x * x + y * y - want * want) / (2 * x * y), -1, 1))
    need = np.maximum(0, target - np.deg2rad(angle(A - C, P - C)))
    sigma = 0.032 * hz
    turn = w * np.minimum(
        0.32, blur(maximum_filter1d(need, 2 * round(2 * sigma) + 1), sigma) * 1.05
    )
    D = rotation(axis, turn)
    B = C + mv(D, A - C)
    d = norm(P - B)
    ray = unit(P - B)
    valid = (d < a + b - 0.00001) & (d > abs(a - b) + 0.00001) & (turn > 1e-7)
    pole = unit(E - B - ray * dot(E - B, ray)[:, None])
    along = (a * a - b * b + d * d) / (2 * np.maximum(1e-7, d))
    elbow = (
        B
        + ray * along[:, None]
        + pole * np.sqrt(np.maximum(0, a * a - along**2))[:, None]
    )
    thigh = swing(E - A, elbow - B) @ U
    fore = swing(P - E, P - elbow) @ L
    for n, M in (
        (shoulder, tr(W["UpperChest"][0]) @ D @ T),
        (u, tr(D @ T) @ thigh),
        (lower_name, tr(thigh) @ fore),
        (h, tr(fore) @ H),
    ):
        q[n] = q[n].copy()
        q[n][valid] = quat(M)[valid]


def unsafe(q, W, side, hz):
    step = hz // 30
    p = (W[side + "LowerArm"][1] - W[side + "UpperArm"][1])[::step]
    v = np.diff(p, axis=0) * 30
    cross = np.diff(p[:, 1] > 0)
    if np.any((dot(v[1:], v[:-1]) < -0.04) & (cross[1:] | cross[:-1])):
        return True
    for n in ("UpperArm", "LowerArm", "Hand"):
        x = matrix(q[side + n][::step])
        u = R.from_matrix(x[1:] @ tr(x[:-1])).as_rotvec()
        if np.max(norm(u)) > np.deg2rad(59.8) or np.max(
            norm(np.diff(u, axis=0))
        ) > np.deg2rad(24.9):
            return True
    return False


def cycle(q, n, hz):
    # Preserve the start knot. Match derivatives across the virtual seam.
    x = matrix(q[n])
    step = hz // 30
    if R.from_matrix(x[-1] @ x[0].T).magnitude() > 0.065:
        return
    v = R.from_matrix(x[step] @ x[0].T).as_rotvec()
    u = R.from_matrix(x[-1] @ x[-1 - step].T).as_rotvec()
    diff = (v - u) / 2
    for j in range(1, step * 3):
        a = j / step
        phi = -diff * a * (1 - ramp((a - 1) / 2))
        D = R.from_rotvec(phi).as_matrix()
        x[j] = D @ x[j]
        x[-1 - j] = D @ x[-1 - j]
    q[n] = quat(x)


def contact_finish(q, b, side, mask, belt, hz, w):
    # A second, position-only ankle correction after trajectory filtering.
    # Dampen around full extension, where small distances cause large knee turns.
    if not mask.any():
        return
    W = world(q, b)
    u, lower_name, f = [side + n for n in ("UpperLeg", "LowerLeg", "Foot")]
    U, A = W[u]
    L, K = W[lower_name]
    F, P = W[f]
    track = sole(W, b, side).mean(1) + belt
    delta = np.zeros_like(track)
    for i, j in runs(mask):
        median = np.median(track[i:j], axis=0)
        # Split the residual with the touchdown instead of overreaching.
        anchor = 0.54 * median + 0.46 * track[i]
        if i == 0:
            anchor = track[0]
        if j == len(track):
            anchor = track[-1]
        delta[i:j] = anchor - track[i:j]
        delta[i:j, 1] = 0.001 - track[i:j, 1]
    dist, idx = distance_transform_edt(~mask, return_indices=True)
    shift = bounded(delta[idx[0]], 0.04)
    shift = blur(shift, 0.009 * hz, axis=0)
    gain = 0.91 * w * (1 - ramp(dist / (0.063 * hz)))
    tgt = P + gain[:, None] * shift
    a, c = norm(K - A), norm(P - K)
    ray = unit(tgt - A)

    # Avoid abrupt extension on touchdown. Filter only the change of
    # bend angle, preserving the direction of the ankle target.
    def bend(d):
        return np.arccos(np.clip((d * d - a * a - c * c) / (2 * a * c), -1, 1))

    old = bend(norm(P - A))
    delta_angle = bend(np.minimum(norm(tgt - A), a + c - 0.003)) - old
    bend_angle = old + blur(delta_angle, 0.029 * hz) * w
    d = np.sqrt(a * a + c * c + 2 * a * c * np.cos(bend_angle))
    x = (a * a - c * c + d * d) / (2 * d)
    knee = (
        A
        + x[:, None] * ray
        + unit(K - A - ray * dot(K - A, ray)[:, None])
        * np.sqrt(np.maximum(0, a * a - x * x))[:, None]
    )
    dU = swing(K - A, knee - A)
    dL = swing(P - K, A + ray * d[:, None] - knee)
    angle = np.maximum(R.from_matrix(dU).magnitude(), R.from_matrix(dL).magnitude())
    fade = np.minimum(1, 0.073 / np.maximum(1e-9, angle))
    upper = scaled(dU, fade) @ U
    lower = scaled(dL, fade) @ L
    q[u] = quat(tr(W["Hips"][0]) @ upper)
    q[lower_name] = quat(tr(upper) @ lower)
    q[f] = quat(tr(lower) @ F)


def ankle(q, b, side, mask, w, hz):
    n = side + "Foot"
    leg = b[side + "LowerLeg"][:3, :3]
    foot = b[n][:3, :3]
    flat = leg @ matrix(q[n]) @ foot.T
    pitch = np.degrees(np.arctan2(flat[:, 1, 2], flat[:, 2, 2]))
    err = pitch - np.clip(pitch, *LIMITS["ankle"])
    # Avoid levering a planted heel off the floor during deep flexion.
    free = (
        ramp(distance_transform_edt(~mask) / (0.14 * hz))
        if mask.any()
        else np.ones(len(w))
    )
    limit = 1.95 + free * 17
    phi = blur(np.clip(err * 1.25, -limit, limit), 0.026 * hz)
    phi = np.where(
        abs(err) > 0,
        np.sign(err)
        * np.minimum(abs(err) + 0.04, np.maximum(abs(phi), np.minimum(abs(err), 1.88))),
        0,
    )
    rot = R.from_euler("x", (w * phi)[:, None], degrees=True).as_matrix()
    q[n] = quat(leg.T @ rot @ flat @ foot)


def solve(k, r, src, W, b, profile, belt, masks, route):
    q = {n: v.copy() for n, v in src.items()}
    hz = profile["hz"]
    t = q["time"]
    g = profile["kind"] if profile["steps"] else None
    cut = route["tick"] / 30 if route else 0.0
    w = ramp((t - cut) / 0.15) * ramp((t[-1] - t) / 0.15)
    equipped = r and r.get("family") != "unarmed"
    free = r.get("family") == "unarmed" or k in GAITS
    for side, mask in zip(SIDES, masks):
        if mask.any() or g:
            pin(q, W, b, side, mask, belt, g, w, hz)
        if equipped or free:
            arm(q, W, side, w, hz, free)
            if equipped:
                current = world(q, b)
                relax_elbow(q, current, side, w, hz)
                if unsafe(q, world(q, b), side, hz):
                    for part in ("Shoulder", "UpperArm", "LowerArm", "Hand"):
                        q[side + part] = src[side + part].copy()
                    relax_elbow(q, W, side, w, hz)
                    if unsafe(q, world(q, b), side, hz) and not unsafe(
                        src, W, side, hz
                    ):
                        for part in ("Shoulder", "UpperArm", "LowerArm", "Hand"):
                            q[side + part] = src[side + part].copy()
            elif g:
                for part in ("UpperArm", "LowerArm", "Hand"):
                    smooth(q, side + part, w, hz)
    if g or (r and profile["kind"] == "entry"):
        posture(q, W, b, w, g)
    for side in SIDES:
        if g:
            for n in ("UpperLeg", "LowerLeg", "Foot"):
                smooth(q, side + n, w, hz)
                if profile["loop"]:
                    cycle(q, side + n, hz)
            if free and profile["loop"]:
                for n in ("UpperArm", "LowerArm", "Hand"):
                    cycle(q, side + n, hz)
        if g and k.startswith(("chr_adv_", "chr_atk_")):
            contact_finish(q, b, side, masks[SIDES.index(side)], belt, hz, w)
        elif not g and not masks[SIDES.index(side)].any():
            for n in ("UpperLeg", "LowerLeg", "Foot"):
                smooth(q, side + n, w, hz)
        if r or g or k.startswith("chr_jump"):
            mask = masks[SIDES.index(side)]
            anchor = sole(W, b, side) + belt[:, None, :]
            locked = np.zeros_like(mask)
            for i, j in runs(mask):
                if norm((anchor[i:j] - anchor[i])[:, :, [0, 2]]).max() < 0.002:
                    locked[i:j] = True
            support = (
                ramp(distance_transform_edt(~locked) / (0.085 * hz))
                if locked.any()
                else 1.0
            )
            ankle(q, b, side, mask, w * support, hz)
    return q
