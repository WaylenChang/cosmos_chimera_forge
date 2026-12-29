"""Recover support and landing through the 815F shared melee branches."""

import numpy as np
from motion797_travel import matrix, quat, tr, mv
from motion809_support import swing, unit
from motion815_travel import ease, phase, mix


def leg(q, b, side):
    """Hip frame, upper leg, knee and ankle in stage coordinates."""
    result = [(matrix(q["Root"]) @ matrix(q["Hips"]), q["hip"])]
    parent = "Hips"
    for part in ("UpperLeg", "LowerLeg", "Foot"):
        name = side + part
        frame, p = result[-1]
        d = b[parent][:3, :3].T @ (b[name][:3, 3] - b[parent][:3, 3])
        result.append((frame @ matrix(q[name]), p + frame @ d))
        parent = name
    return result


def move_ankle(q, b, side, shift, change):
    """Transport the knee plane and maintain the incoming shoe rotation."""
    (base, _), (up, hip), (lo, knee), (shoe, ankle) = leg(q, b, side)
    active = np.any(shift != 0, axis=1) | np.any(change != 0, axis=1)
    thigh, calf = knee - hip, ankle - knee
    vec = ankle - hip + change - shift
    line = unit(vec)

    def norm(a):
        return np.linalg.norm(a, axis=1)

    a, c, length = map(norm, (thigh, calf, vec))
    # Keep a small bend during airborne extension. Both planted intervals
    # are within physical reach and do not pass through this soft bound.
    threshold = a + c - 0.017
    length = np.minimum(length, threshold) + 0.015 * np.tanh(
        np.maximum(0, length - threshold) / 0.015
    )
    tilt = swing(ankle - hip, vec)
    pole = mv(tilt, thigh)
    pole = unit(pole - line * (line * pole).sum(1, keepdims=True))
    along = (length**2 + a**2 - c**2) / (2 * length)
    lifted = (
        line * along[:, None] + pole * np.sqrt(np.maximum(0, a**2 - along**2))[:, None]
    )
    lower = line * length[:, None] - lifted
    upper_rot = swing(mv(tilt, thigh), lifted) @ tilt @ up
    lower_rot = swing(mv(tilt, calf), lower) @ tilt @ lo
    for name, frame in zip(
        ("UpperLeg", "LowerLeg", "Foot"),
        (tr(base) @ upper_rot, tr(upper_rot) @ lower_rot, tr(lower_rot) @ shoe),
    ):
        q[side + name][active] = quat(frame)[active]


def lunge(q, b, mode, depth=0.15, after_tuck=False):
    """Load the landing foot without adding a step. Return world translation for props."""
    t = phase(q)
    assert mode in ("roll", "jump")
    is_roll = mode == "roll"
    assert t[-1] == (78 if is_roll else 68)
    if is_roll:
        # The advancing knee met the paired left forearm at tick 35.
        # Finish the tuck before placing the lead foot. Keep the rear support.
        spread = ease(t, 34, 44) if after_tuck else ease(t, 29, 39)
        lean = ease(t, 32, 52)
        sink = ease(t, 39, 53)
        collect = ease(t, 62, 75)
        unload = ease(t, 55, 69)
        lift = ease(t, 60, 77)
    else:
        spread = ease(t, 34, 43)
        lean = ease(t, 35, 45)
        # The jump already compresses deeply after touchdown.
        sink = 0.54 * ease(t, 36, 43) - 0.32 * ease(t, 43, 48)
        collect = ease(t, 52, 64)
        unload = ease(t, 47, 59)
        lift = ease(t, 50, 66)
    carry = lean * (1 - unload)
    bend = sink * (1 - unload)
    rear_load = 4 * collect * (1 - collect)
    delta = np.c_[0.051 * carry - 0.052 * rear_load, -depth * bend, 0.132 * carry]
    front = np.c_[
        0.025 * (spread - collect),
        0.089 * 4 * lift * (1 - lift),
        0.292 * (spread - collect),
    ]
    if is_roll and after_tuck:
        front[:, 1] += 0.043 * 4 * spread * (1 - spread)
    move_ankle(q, b, "Left", delta, front)
    move_ankle(q, b, "Right", delta, np.zeros_like(front))
    q["hip"] = q["hip"] + delta
    return delta


def punch(q, run, b, smooth=False):
    """Continue the stride through the six-tick cut and load the right fist."""
    t = phase(q)
    assert t[-1] == 21
    # The 815 source has no contact marker. Preserve its peak extension at
    # native tick 9, now reached at tick 13 instead of a one-tick pose snap.
    from scipy.interpolate import PchipInterpolator
    from scipy.spatial.transform import Rotation, Slerp

    sample = PchipInterpolator([0, 7, 13, 21], [7, 7, 9, 21])(t)
    dest = {}
    for name, x in q.items():
        if name == "time":
            dest[name] = x
        elif name == "hip":
            dest[name] = PchipInterpolator(t, x)(sample)
        else:
            dest[name] = Slerp(t, Rotation.from_quat(x))(sample).as_quat()
    stride = {k: v[: len(t)] for k, v in run.items()}
    out = mix(stride, dest, ease(t, 6, 13))
    if smooth:
        # The in-place running forearm has a native spike at 8.25 ticks.
        # Smooth only the blend, with zero influence at transfer and contact.
        from scipy.ndimage import gaussian_filter1d

        bone = "RightLowerArm"
        v = quat(matrix(out[bone]))
        filtered = gaussian_filter1d(v, 3, axis=0, mode="nearest")
        weight = ease(t, 6, 8) - ease(t, 10, 13)
        out[bone] = mix({bone: v}, {bone: quat(matrix(filtered))}, weight)[bone]
        out[bone][:25] = run[bone][:25]
    # The earlier run is in place. Only apply forward travel after the cut.
    out["hip"][:, 2] += 0.57 * ease(t, 6, 14)
    out["hip"][:, 1] -= 0.072 * (ease(t, 6, 12) - ease(t, 14, 19))
    out["hip"][:, 2] += 0.165 * ease(t, 14, 21)
    for side in ("Left", "Right"):
        ankle = leg(out, b, side)[-1][1]
        if side == "Left":
            weight = ease(t, 6, 7)
            step = np.clip((t - 6) / 7, 0, 1)
            travel = 0.5 * (1 - np.cos(np.pi * step))
            # A compact swing from toe-off to the opposing plant.
            target = ankle[24] + travel[:, None] * (
                np.array([0.154, 0.145, 0.867]) - ankle[24]
            )
            target[:, 1] += 0.120 * 4 * travel * (1 - travel)
        else:
            weight = ease(t, 6, 7) - ease(t, 18, 21)
            u = ease(t, 15, 21)
            target = np.tile([-0.126, 0.145, 0.354], (len(t), 1))
            target += u[:, None] * (ankle[-1] - target)
            target[:, 1] += 0.084 * 4 * u * (1 - u)
        move_ankle(
            out, b, side, np.zeros_like(ankle), weight[:, None] * (target - ankle)
        )
    return out


def landing(q, donor, b):
    """Give both paired hands the same low landing support as the single cut."""
    t = phase(q)
    w = ease(t, 26, 42) * (1 - ease(t, 46, 56))
    keys = [k for k in q if k.endswith(("Leg", "Foot", "Toes"))]
    # The two clips have the same timing, pelvis translation and heading
    # at impact to within authoring offsets. Transfer just the supporting legs.
    q.update(mix({k: q[k] for k in keys}, {k: donor[k] for k in keys}, w))
    ankle = leg(q, b, "Left")[-1][1]
    u = ease(t, 51, 62)
    plant = np.tile(ankle[4 * 43], (len(t), 1))
    plant[:, 1] = 0.145
    target = plant + u[:, None] * (ankle[-1] - plant)
    target[:, 1] += 0.055 * 4 * u * (1 - u)
    move_ankle(
        q,
        b,
        "Left",
        np.zeros_like(ankle),
        (target - ankle) * (ease(t, 42, 43) - ease(t, 62, 66))[:, None],
    )


def standing(q, b, fist):
    """Bring the front foot through instead of sliding out of armed idle."""
    t = phase(q)
    e = 13 if fist else 16
    take = ease(t, 4, e - 1)
    release = ease(t, e + 5, t[-1] - 2)
    drive = ease(t, 4, e + 1) - ease(t, e + 5, t[-1])
    shift = np.c_[
        0.024 * drive, (-0.155 if fist else 0) * drive, (0.125 if fist else 0) * drive
    ]
    for side in ("Left", "Right"):
        ankle = leg(q, b, side)[-1][1]
        target = np.tile(ankle[16], (len(t), 1))
        if side == "Left":
            target += (take - release)[:, None] * [0.036, 0, 0.326]
            target[:, 1] += 0.076 * 4 * (take * (1 - take) + release * (1 - release))
        move_ankle(q, b, side, shift, (target - ankle) * ease(t, 4, 6)[:, None])
    q["hip"] += shift


def soles(q, b, sneak=False):
    # The 815 planted targets passed a world rotation into an offset slot.
    # Preserve the loaded shoe frame. Carry the sneak to the supporting foot
    # as the free foot lands rather than pulling both feet back to the origin.
    t = phase(q)
    if sneak:
        support = leg(q, b, "Right")[-1][1]
        q["hip"] += ease(t, 4, 7)[:, None] * (support[16] - support)
    for side in ("Left", "Right"):
        w = leg(q, b, side)
        parent = w[-2][0]
        planted = w[-1][0][16]
        q[side + "Foot"][17:] = quat(tr(parent) @ planted)[17:]
        q[side + "Toes"][17:] = q[side + "Toes"][16]


def apply(s):
    from motion816_stage import TAG

    for k, r in s.menu.items():
        family = r["family"]
        if family not in ("dual", "unarmed", "shield") or not k.startswith("chr_atk_"):
            continue
        mode = r.get("mode")
        if mode in ("roll", "jump") and r.get("direction") in ("left", "right"):
            q = s.read(k)
            lunge(q, s.b, mode, after_tuck=TAG != "816")
        elif family == "dual" and mode == "jump" and r.get("direction") == "forward":
            q = s.read(k)
            landing(q, s.read("chr_atk_sword_1h_jump"), s.b)
        elif mode in ("sweep_l", "sweep_r") and family in ("dual", "unarmed"):
            q = s.read(k)
            standing(q, s.b, family == "unarmed")
            soles(q, s.b)
        elif mode == "rise":
            q = s.read(k)
            soles(q, s.b, "sneak" in k)
        elif k == "chr_atk_unarmed_fist_dash":
            q = punch(s.read(k), s.read(s.routes[k]["from"]), s.b, smooth=TAG != "816")
        else:
            continue
        tick = s.routes[k]["tick"]
        before = s.read(k)
        for key in q:
            assert np.array_equal(
                q[key][: 4 * tick + 1], before[key][: 4 * tick + 1]
            ), (k, key)
        s.put(k, q)
