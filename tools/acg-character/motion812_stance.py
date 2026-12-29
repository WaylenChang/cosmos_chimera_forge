"""Planted ready and crouching cycles in the equipped walk's grip frame."""

import numpy as np
from motion797_floor import fk, hull
from motion797_travel import equip, solve_legs, mount, rot, quat, tr
from motion810_grips import tool
from motion809_heavy import h, floor
from motion794_stage import edit_track


def ease(x):
    x = np.clip(x, 0, 1)
    return x**3 * (10 + x * (6 * x - 15))


def make(walk, track, r, b, group, js):
    # The relaxed and loaded beats share stationary ankles. Hips move through
    # the support polygon. Bend the knees instead of wrapping a walking stride.
    t = np.arange(r["frames"] * 4 + 1) / 120
    phase = 2 * np.pi * t / t[-1]
    heavy = r["family"] == "heavy"
    low = r["mode"] == "crouch"
    down = ease((t - 0.22) / 0.52) * ease((t[-1] - t - 0.22) / 0.58) if low else 0 * t
    breathe = (1 - np.cos(phase)) * 0.5
    side = -1 if r["stem"].endswith("_l") else 1
    x = side * (0.008 + (0.012 if heavy else 0.019) * np.sin(phase) - 0.012 * down)
    y = 0.792 + 0.006 * breathe - 0.185 * down
    z = 0.012 - 0.012 * breathe - 0.072 * down
    f = fk(walk, b)
    neck = f["Neck"][1][0] - walk["hip"][0]
    forward = np.degrees(np.arctan2(neck[2], neck[1]))
    tilt = (9 if heavy else 4) - forward + (8 if heavy else 12) * down - 1.35 * breathe
    c = dict(hip=np.c_[x, y, z], time=t, roll=t * 0, lean=tilt)
    for s in [1, -1]:
        c[str(s)] = np.tile(
            [s * (0.147 if heavy else 0.132), 0.145, s * side * 0.092], (len(t), 1)
        )
        c["foot" + str(s)] = rot("y", t * 0 + s * 12)
    legs = solve_legs(c, b)
    if heavy:
        tool(walk, track)
    # Nonattack transfer only reads the provided carrier and source frame zero.
    q = equip("run", b, r, c, legs, walk, False)
    # Face level as the trunk relaxes. Eyes and head settle after inhalation.
    old = f["Neck"][0][0]
    now = fk(q, b)["UpperChest"][0]
    gaze = (
        rot("y", side * (1.9 if heavy else 3.4) * breathe)
        @ rot("x", 2.2 * down - 0.68 * np.sin(phase))
        @ old
    )
    q["Neck"] = quat(tr(now) @ gaze)
    if heavy:
        h.b = h.source.b = b
        v = hull(group["parts"][r["held"]])
        floor(q, r, v)
        lowpoint = (q["origin"][:, 1, None] + q["rotation"][:, 1] @ v.T).min()
        r["floor_mm"] = float(lowpoint * 1000)
        assert lowpoint >= -1e-4, (r["clip"], lowpoint)
        track = edit_track(r, track, q, js)
    else:
        track = mount(track, q, r)
    for k, v in q.items():
        if k[0].isupper() or k == "hip":
            assert np.isfinite(v).all()
            assert np.max(abs(v[0] - v[-1])) < 1e-5, (k, r["clip"], v[0], v[-1])
    return q, track


def row(k, meta, t, mode, types, walk):
    name = k.replace("_walk", "_" + mode)
    title = types[meta["stem"]]["label"] + (
        "・負重待機" if mode == "idle" else "・持武蹲起"
    )
    a = dict(meta, mode=mode, label=title)
    if "baseClip" in a:
        a["baseClip"] = a["baseClip"].replace("_walk", "_" + mode)
    r = dict(
        a,
        clip=name,
        template=k,
        frames=90 if mode == "idle" else 72,
        source_frames=round(walk["time"][-1] * 30),
        events=[],
        event=0,
        held="bow" if meta["camera"] == 446 else t.get("held", "prop"),
    )
    return r, a
