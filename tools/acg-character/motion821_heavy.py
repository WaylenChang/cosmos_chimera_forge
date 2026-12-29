"""Two-hand 821 attacks. Preserve movement branches, carrier sockets and authored clocks."""

from motion816_heavy import (
    np,
    h,
    R,
    arms,
    grips,
    solve,
    phase,
    matrix,
    quat,
    ease,
    unit,
    bend,
)
from motion797_floor import hull
from motion815_travel import upper
from scipy.interpolate import CubicHermiteSpline


def owns(r):
    return r["family"] == "heavy"


def clock(dt, rise):
    # Compress the last part of the drive. At contact, consume less source
    # time, then give it back during follow-through without pausing or jumping.
    u = np.maximum(0, 1 - (dt / 8) ** 2) ** 3
    if rise:
        return u * (0.22 * dt - 0.18 * dt**2 * np.exp(-((dt / 3) ** 2)))
    # The inherited downstroke already has a strong brake. Broaden its
    # narrow pre-impact peak without moving the contact marker.
    return -0.095 * dt * u * np.exp(-((dt / 3.5) ** 2))


def retime(q, event, rise):
    t = phase(q)
    sample = t + clock(t - event, rise)
    active = sample != t
    assert np.all(np.diff(sample) > 0)
    base = {k: v[active] for k, v in q.items()}
    for name, data in q.items():
        if name == "time":
            continue
        value = quat(data) if name == "rotation" else data
        if value.shape[1] == 4:
            signs = np.sign((value[1:] * value[:-1]).sum(1))
            value = value * np.r_[1, np.cumprod(signs)][:, None]
        curve = CubicHermiteSpline(t, value, np.gradient(value, 0.25, axis=0))
        changed = curve(sample[active])
        if changed.shape[1] == 4:
            changed = unit(changed)
        data[active] = matrix(changed) if name == "rotation" else changed

    # Preserve foot support, jump height and the entire movement root.
    fitted = upper({k: v[active] for k, v in q.items()}, base, h.b)
    for name, data in q.items():
        data[active] = fitted[name]


def rising(q, stem, event, v):
    dt = phase(q) - event
    w = ease(dt, -13, -2) * (1 - ease(dt, 3, 14))
    # Roll the cutting edge toward the velocity across the shaft. A flag
    # and a blunt staff have no defined edge. Use the positive spear roll
    # because the shorter rotation folds the wrist back across the forearm.
    M = q["rotation"]
    point = q["origin"] + M[:, :, 1] * v[:, 1].max()
    i = event * 4
    x, _, z = M[i].T @ (point[i + 2] - point[i - 2])
    angle = np.arctan2(x, z)

    if stem in ("banner_2h", "staff_2h"):
        angle = 0
    roll = R.from_rotvec(w[:, None] * [0, angle, 0]).as_matrix()
    # Both palms follow one ascending arc through the event, while the
    # long head sweeps upwards beyond it. Keep the original axial stations.
    axis = np.cross(M[:, :, 1], [0, 1, 0])
    axis /= np.maximum(1e-9, np.linalg.norm(axis, axis=1, keepdims=True))
    pitch = np.deg2rad(9 * ease(dt, -2, 5) * (1 - ease(dt, 9, 17)))
    turn = R.from_rotvec(axis * pitch[:, None]).as_matrix()
    center = sum(x[-1] for x in arms(q).values()) * 0.5
    use = ((w > 0) & (angle != 0)) | (pitch > 0)
    reach = np.maximum.reduce(
        [np.linalg.norm(x[-1] - x[0], axis=1) for x in arms(q).values()]
    )
    solve(
        q,
        turn @ M @ roll,
        center,
        grips(q),
        use,
        v,
        cap=np.maximum(0.366, reach[:, None]),
    )

    if stem == "spear_2h":
        candidate = dict(q)
        bend(candidate, event - 13, event + 14, 0.52)
        for side in h.SIDES:
            for part in ("UpperArm", "Hand"):
                q[side + part][use] = candidate[side + part][use]


def apply(s):
    h.b = h.source.b = s.b
    for k, r in s.menu.items():
        if not owns(r) or not k.startswith("chr_atk_"):
            continue
        if r["stem"] == "staff_2h" and k.endswith(("_arc", "_line", "_cone")):
            staff(s, k)
            continue
        events = s.clips[k]["extras"].get("events30", [])
        # Cyclic actions own a shared phase at the contact seam.
        if (
            len(events) != 1
            or "whirlwind" in k
            or ("burst" in k and k != "chr_atk_melee_burst")
        ):
            continue
        event = events[0]
        rise = k.endswith(("_rise", "_jump_backward", "_roll_backward"))
        if event - (13 if rise else 8) < s.routes.get(k, {}).get("tick", 0):
            continue
        q = s.read(k)
        if phase(q)[-1] - event < (17 if rise else 8):
            continue
        retime(q, event, rise)
        if r["stem"] in ("axe_2h", "axe_hammer_2h") and k.endswith(
            ("_front", "_jump", "_roll", "_burst")
        ):
            release(q, event)
        if rise:
            v = hull(s.kit(r["camera"])["parts"][s.track(k)["held"]])
            rising(q, r["stem"], event, v)
        s.put(k, q)


def staff(s, k):
    """Keep the two travelling stations in order throughout each cast."""
    from motion816_heavy import BONES, chest, mv, tr

    q = s.read(k)
    t = phase(q)
    start = s.routes[k]["tick"]
    i = start * 4
    active = t > start
    C, B = chest(q)
    socket = grips(q)
    center = sum(x[-1] for x in arms(q).values()) * 0.5
    local = B[i].T @ (center[i] - C[i])
    base = B @ (B[i].T @ q["rotation"][i])
    # The trunk already drives the fan sideways and the straight cast
    # forward. Lift the working end from that moving shoulder plane.
    arc = k.endswith("_arc")
    cone = k.endswith("_cone")
    peak = 18 if arc else 16
    gather = ease(t, start, peak - 6) * (1 - ease(t, peak - 6, peak))
    cast = ease(t, peak - 10, peak + 1) * (1 - ease(t, peak + 3, t[-1]))
    lift = (0.20 if arc else 0.14) * cast + 0.07 * gather
    reach = (0.09 if arc else 0.14) * cast + 0.025 * gather
    location = C + mv(B, local + np.c_[0.055 * cast, lift, reach])
    yaw = (24 if arc else 32 if cone else 30) * cast - 4 * gather
    pitch = (46 if arc else 19) * cast + 11 * gather
    sweep = R.from_rotvec(np.deg2rad(yaw)[:, None] * [0, 1, 0]).as_matrix()
    tilt = R.from_rotvec(np.deg2rad(pitch)[:, None] * [0, 0, -1]).as_matrix()
    M = B @ sweep @ tilt @ tr(B) @ base
    for name in BONES:
        q[name][active] = q[name][i]
    for p, F in socket.values():
        p[active] = p[i]
        F[active] = F[i]
    v = hull(s.kit(s.menu[k]["camera"])["parts"][s.track(k)["held"]])
    solve(q, M, location, socket, active, v, cap=0.367)
    s.put(k, q)


def release(q, event):
    """Ease out of maximum reach as the guide hand slides back towards balance."""
    from scipy.ndimage import gaussian_filter1d
    from motion816_heavy import world, align_arm

    dt = phase(q) - event
    w = ease(dt, 5, 9) * (1 - ease(dt, 13, 19))
    W = world(q, h.b)
    reach = W["RightHand"][1] - W["RightUpperArm"][1]
    length = np.linalg.norm(reach, axis=1)
    smooth = gaussian_filter1d(length, 3.2)
    cap = 0.357 - 0.005 * np.logaddexp(0, (0.357 - smooth) / 0.005)
    # Move both grips together in the horizontal plane. Preserve ground
    # contact, guide slide, and the orientation of the head exactly.
    flat = reach.copy()
    flat[:, 1] = 0
    radius = np.linalg.norm(flat, axis=1)
    wanted = np.sqrt(np.maximum(0, cap**2 - reach[:, 1] ** 2))
    shift = flat * (w * (wanted / np.maximum(1e-8, radius) - 1))[:, None]
    mask = w > 0
    q["origin"] += shift
    for d in h.SIDES:
        G = W[d + "Hand"]
        tmp = dict(q)
        align_arm(tmp, W, d, G[1] + shift, np.broadcast_to(np.eye(3), G[0].shape))
        for part in ("UpperArm", "LowerArm", "Hand"):
            q[d + part][mask] = tmp[d + part][mask]
