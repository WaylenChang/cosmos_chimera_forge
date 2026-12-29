"""Complete the downward stroke on the post-hit arc of the greatsword."""

from motion815_heavy import h, np, rot, mv, ease
from motion814_heavy import arms
from motion815_heavy_roll import geometry, fit
from motion815_travel import phase


def contact(q, event, v):
    """Pitch the blade around the shared grip. Keep the forward contact unchanged."""
    t = phase(q) - event
    R = q["rotation"]
    pivot = sum(p[-1] for p in arms(q).values()) * 0.5
    offset = q["origin"] - pivot
    from scipy.interpolate import PchipInterpolator

    w = ease(t, 0.25, 1.75) * (1 - ease(t, 10, 13))
    y = h.elevation(q, v)
    down = y[t == 1].item()
    up = y[t == 11].item()
    knots = [0, 1, 2.5, 4, 5.5, 7, 8.5, 10, 11, 12, 13]
    heights = [
        y[t == 0].item(),
        down,
        down * 0.68,
        down * 0.46,
        down * 0.19,
        0.00075,
        up * 0.28,
        up * 0.79,
        up,
        y[t == 12].item(),
        y[t == 13].item(),
    ]
    target = y + w * (PchipInterpolator(knots, heights)(t) - y)
    active = w > 0
    part = {k: x[active] for k, x in q.items()}
    lo, hi = -12, 20
    for trial in range(16):
        pitch = (lo + hi) * 0.5
        change = rot("x", np.broadcast_to(pitch, t[active].shape))
        out = {k: x.copy() for k, x in part.items()}
        fit(out, change @ R[active], pivot[active] + mv(change, offset[active]))
        high = h.elevation(out, v) > target[active]
        lo = np.where(high, pitch, lo)
        hi = np.where(high, hi, pitch)
    for k, x in out.items():
        q[k][active] = x
    from motion816_heavy import bend

    bend(q, event + 0.25, event + 13, 0.62)


def strike(s):
    v = geometry()["sword_2h"]
    for suffix in ("front", "jump", "roll"):
        key = "chr_atk_sword_2h_" + suffix
        q = s.edits[key] if key in s.edits else s.read(key)
        (event,) = s.clips[key]["extras"]["events30"]
        contact(q, event, v)
        assert 0.0004 < h.elevation(q, v).min() < 0.0009, key
        if key not in s.edits:
            s.put(key, q)
