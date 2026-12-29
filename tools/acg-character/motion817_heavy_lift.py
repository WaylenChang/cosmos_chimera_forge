"""Second pass on 816C-derived downward recovery and rear support."""

from motion817_heavy import h, np, arms, grips, solve, phase, ease, AXES, hull
from motion816_heavy import bend
from motion814_heavy import rot
from motion817_heavy import load as first_pass, carry

RETURN_TICKS = 7


def downward(k):
    return k.startswith("chr_atk_") and k.endswith(
        ("_front", "_jump", "_roll", "_burst")
    )


def load(q, k, events, entry):
    """Return the expected station fraction for the second pass."""
    f = first_pass(q, k, events, entry)
    if downward(k):
        dt = phase(q) - events[0] - 8
        f = np.where(dt > 0, 1 - ease(dt, 0, RETURN_TICKS), f)
    return f


def lift(q, stem, k, e, v):
    pitch, speed, depth = (
        (43, RETURN_TICKS, 0.126)
        if k.endswith(("_front", "_burst"))
        else (34 if k.endswith("_jump") else 48, RETURN_TICKS, 0.135)
    )
    t = phase(q)
    dt = t - e - 8
    duration = min(16, t[-1] - e - 8)
    # Extend the interval of the low pitch. The shaft retracts between the
    # hands as the forward hand comes back under the head.
    old = ease(dt, 0, 5) * (1 - ease(dt, 7, 14))
    u = ease(dt, -0.25, 6.75) * (1 - ease(dt, speed + 1, duration))
    target = rot("x", pitch * u - 11 * old) @ q["rotation"]
    center = sum(x[-1] for x in arms(q).values()) * 0.5
    center -= np.array([0.032, -0.042, 0.036]) * old[:, None]
    center += np.array([0.032, -depth, 0.03]) * u[:, None]
    sockets = grips(q)
    f = 1 - ease(dt, 0, speed)

    for side, tail in (("Left", -0.28), ("Right", -0.144)):
        lead = carry(stem)[side]
        w = f + (0.36 * f * (1 - f) if side == "Left" else 0)
        sockets[side][0][:, 1] = (1 - w) * lead + w * tail
    solve(
        q,
        target,
        center,
        sockets,
        (dt > 0) & (dt < duration),
        v,
        cap=0.365 if k.endswith(("_jump", "_roll")) else 0.3714 - 0.006 * u[:, None],
    )
    if k.endswith(("_front", "_burst")):
        span = ease(t, 6, 13) * (1 - ease(t, 18, 25))
        pivot = sum(x[-1] for x in arms(q).values()) * 0.5
        solve(
            q,
            q["rotation"],
            pivot + span[:, None] * [0.08, 0.04, 0.11],
            grips(q),
            span > 0,
            v,
            cap=0.369,
        )
        bend(q, 4, 31, 0.25)
        if stem == "axe_hammer_2h":
            # The projecting hammer head needs room beside the forearm.
            # Keep the elbows from the windup solve and move the shaft as a unit.
            pivot = sum(x[-1] for x in arms(q).values()) * 0.5
            solve(
                q,
                q["rotation"],
                pivot + 0.04 * span[:, None] * q["rotation"][:, :, 1],
                grips(q),
                span > 0,
                v,
                cap=0.369,
            )
    return q


def apply(s):
    from motion816_clearance import adjust

    h.b = h.source.b = s.b
    for k, q in s.edits.items():
        stem = s.menu[k]["stem"]
        if stem not in AXES:
            continue
        if k == "chr_adv_axe_2h_roll_forward":
            adjust(q, stem, "roll_forward", 2)
        if downward(k):
            cam = s.menu[k]["camera"]
            v = hull(s.kit(cam)["parts"][s.track(k)["held"]])
            lift(q, stem, k, s.clips[k]["extras"]["events30"][0], v)
