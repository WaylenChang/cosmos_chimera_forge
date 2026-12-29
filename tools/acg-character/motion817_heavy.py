"""Balance and strike stations for Amemori's mounted hammer and double axe."""

from motion816_heavy import h, np, solve, grips, AXES, BONES, arms
from motion815_travel import phase, ease
from motion816_heavy import pulse, release_elbow
from motion797_floor import hull
from scipy.ndimage import gaussian_filter1d


def carry(stem):
    # 742 shell estimates on 816C yield axial centres of 560 and 546 mm.
    # Both lie beyond the first head geometry. Reserve 55 mm for the glove.
    front = dict(axe_hammer_2h=0.415, axe_2h=0.410)[stem]
    return {"Left": front - 0.294, "Right": front}


def load(q, k, events, entry):
    """Fraction of travel from balance to rear. Keep the grip through follow-through."""
    t = phase(q)
    if not k.startswith("chr_atk_"):
        return t * 0
    if k.endswith("_loop"):
        return t * 0 + 1
    first, last = events[0], events[-1]
    spin = "_whirlwind" in k
    if k.endswith("_finish"):
        out = t * 0 + 1
    else:
        # The opening turn starts long before its first contact marker.
        a, b = (15, 34) if spin else (max(entry, first - 12), first - 0.75)
        speed = np.linalg.norm(np.gradient(q["rotation"][:, :, 1], axis=0), axis=1)
        # Use smoothed angular load as a timing cue. No hand force is inferred.
        pressure = gaussian_filter1d(speed**2, 9, mode="nearest")
        weight = np.maximum(0, (t - a) * (b - t))
        flow = weight * (0.3 + pressure / max(pressure[weight > 0].max(), 1e-8))
        out = np.cumsum(flow)
        out /= out[-1]
    if k.endswith("_start"):
        return out
    down = k.endswith(("_front", "_burst", "_jump", "_roll"))
    recover = last + (8 if down else 4)
    return out * (1 - ease(t, recover, recover + (10 if down else 13)))


def retarget(q, stem, k, events, entry, v):
    t = phase(q)
    f = load(q, k, events, entry)
    sockets = grips(q)
    active = f < 1 - 1e-8
    for side, tail in (("Left", -0.28), ("Right", -0.144)):
        # The anchoring hand leads by a short interval without opening a wide split.
        u = f + (0.36 * f * (1 - f) if side == "Left" else 0)
        target = (1 - u) * carry(stem)[side] + u * tail
        active |= abs(sockets[side][0][:, 1] - target) > 2e-6
        sockets[side][0][:, 1] = target
    center = sum(x[-1] for x in arms(q).values()) * 0.5
    rotation = q["rotation"]
    if k.startswith("chr_atk_") and k.endswith(("_front", "_burst", "_jump", "_roll")):
        # Allow the front hand to come back onto the load before the head
        # rises. Delay the pitch and draw the hands down as the shaft shortens.
        from motion814_heavy import rot

        dt = t - events[0] - 8
        u = ease(dt, 0, 5) * (1 - ease(dt, 7, 14))
        rotation = rot("x", 11 * u) @ rotation
        center += np.array([0.032, -0.042, 0.036]) * u[:, None]
    # Guide the trailing butt around the body without moving the hands off
    # their stations. Leave both the common segment and impact unchanged.
    if k.endswith("_rise") and stem == "axe_hammer_2h":
        center += rotation[:, :, 1] * (0.034 * pulse(t, 53, 7))[:, None]
    if k == "chr_atk_axe_2h_roll":
        center += rotation[:, :, 1] * (0.034 * pulse(t, 38, 6))[:, None]
    solve(q, rotation, center, sockets, active, v, cap=0.3714)
    if k.endswith("_rise") and stem == "axe_2h":
        release_elbow(q, "Left", 27, -10)
    return q


def apply(s):
    h.b = h.source.b = s.b
    vertices = {}
    for k, row in s.menu.items():
        stem = row.get("stem")
        if stem not in AXES or row["family"] != "heavy" or k.endswith("_loop"):
            continue
        q = s.read(k)
        held = s.track(k)["held"]
        cam = row["camera"]
        if (cam, held) not in vertices:
            vertices[cam, held] = hull(s.kit(cam)["parts"][held])
        v = vertices[cam, held]
        events = s.clips[k]["extras"]["events30"]
        entry = s.routes.get(k, {}).get("tick", 0)
        retarget(q, stem, k, events, entry, v)
        s.put(k, q)
    for k, r in s.routes.items():
        if s.menu[k].get("stem") not in AXES:
            continue
        n, j = 4 * r["tick"] + 1, 4 * r["offset"]
        for b in (*BONES, "origin", "rotation"):
            s.edits[k][b][:n] = s.edits[r["from"]][b][j : j + n]
