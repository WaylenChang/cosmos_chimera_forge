"""Compose 815 strikes in the motion frame of the support, before cloth."""

import numpy as np
from motion797_travel import solve_legs, matrix, quat, tr, mv, rot
from motion810_blades import world
import motion815_mobile as mobile
import motion815_heavy as heavy


def ease(t, a, b):
    u = np.clip((t - a) / (b - a), 0, 1)
    return u * u * u * (10 + u * (6 * u - 15))


def phase(q):
    return np.arange(len(q["time"])) / 4


def select(q, idx):
    idx = np.clip(idx, 0, len(q["time"]) - 1).astype(int)
    return {k: v[idx] for k, v in q.items()}


def sample(q, t):
    r = select(q, np.rint(t * 4))
    r["time"] = np.arange(len(t)) / 120
    return r


def mix(a, b, w):
    # Shortest-arc, normalized local rotations. Preserve original knots outside the join.
    out = {}
    for k, x in a.items():
        y = b[k]
        if k == "time":
            out[k] = x.copy()
            continue
        m = k == "rotation"
        if m:
            x, y = quat(x), quat(y)
        if x.shape[1] == 4:
            y = np.where((x * y).sum(1)[:, None] < 0, -y, y)
        z = x + (y - x) * w[:, None]
        if x.shape[1] == 4:
            z /= np.linalg.norm(z, axis=1, keepdims=True)
        if m:
            z = matrix(z)
        z[w <= 0] = a[k][w <= 0]
        z[w >= 1] = b[k][w >= 1]
        out[k] = z
    return out


def shift(q, hip, turn=None):
    if "origin" in q:
        off = q["origin"] - q["hip"]
        q["origin"] = hip + (off if turn is None else mv(turn, off))
        if turn is not None:
            q["rotation"] = turn @ q["rotation"]
    if turn is not None:
        parent = matrix(q["Root"])
        q["Hips"] = quat(tr(parent) @ turn @ parent @ matrix(q["Hips"]))
    q["hip"] = hip
    return q


def upper(q, base, b):
    # Re-express spine, arms and prop about the spine root while the leg
    # chain and pelvis retain the entire trajectory of the traversal.
    A = matrix(q["Root"]) @ matrix(q["Hips"])
    B = matrix(base["Root"]) @ matrix(base["Hips"])
    x = b["Hips"][:3, :3].T @ (b["Spine"][:3, 3] - b["Hips"][:3, 3])
    q["Spine"] = quat(tr(B) @ A @ matrix(q["Spine"]))
    if "origin" in q:
        q["origin"] += base["hip"] - q["hip"] + (B - A) @ x
    for k in base:
        if k in ("Hips", "Root", "hip") or k.endswith(("Leg", "Foot", "Toes")):
            q[k] = base[k]
    return q


def fit(q, row, b, old=None, weight=None, mask=None):
    family = row["family"]
    if family not in ("mobile", "heavy"):
        return q
    if mask is None:
        mask = np.ones(len(q["time"]), bool)
    if not np.any(mask):
        return q
    part = {k: v[mask] for k, v in q.items()}
    if family == "heavy":
        target = None if old is None else {k: v[mask] for k, v in old.items()}
        heavy.apply_grip(
            part, row["stem"], b, target, None if weight is None else weight[mask]
        )
    elif old is None:
        mobile.lock(part, row, b)
    for k, v in part.items():
        q[k][mask] = v
    return q


def step_in(low, b):
    t = phase(low)
    # Two quiet steps at crouch height, rolling the foot onto the toe at lift.
    phase0 = 2 * np.pi * t / t[-1]
    h = low["hip"].copy()
    h[:, 0] = 0.043 * np.cos(phase0)
    h[:, 1] = 0.623 - 0.018 * np.cos(phase0 * 2)
    h[:, 2] = -0.052 + 0.008 * np.sin(phase0 * 2)
    shift(low, h)
    c = dict(time=t / 30, hip=h.copy(), roll=t * 0)
    for s in (-1, 1):
        v = (t / t[-1] + (0.25 if s == 1 else 0.75)) % 1
        u = np.clip((v - 0.56) / 0.44, 0, 1)
        swing = np.sin(u * np.pi) ** 2
        travel = 0.15 - 0.3 / 0.56 * (v - u * u * (3 - 2 * u))
        c[str(s)] = np.c_[s * (0.125 + 0.02 * swing), 0.145 + 0.042 * swing, travel]
        c["foot" + str(s)] = rot("y", s * (10 + swing * 4)) @ rot(
            "x", swing * (19 - 24 * u)
        )
    legs = solve_legs(c, b)
    shift(low, c["hip"])
    low.update(legs)
    return low


def directional_jump(src, d):
    t = phase(src)
    q = sample(src, t)
    # Keep both supports stationary outside the 19 airborne ticks.
    u = np.clip((t - 24) / 19, 0, 1)
    lateral = {"left": 1, "right": -1, "backward": 0}[d]
    hip = q["hip"].copy()
    hip[:, 0] += 0.63 * lateral * u
    hip[:, 2] -= (0.51 if lateral else 1.08) * u
    turn = rot("z", -6 * lateral * np.sin(np.pi * u) ** 2) @ rot(
        "y", 12 * lateral * np.sin(np.pi * u) ** 2
    )
    return shift(q, hip, turn)


def right_roll(src):
    t = phase(src)
    q = sample(src, t)
    h = q["hip"].copy()
    h[:, 0] *= -1
    # Reverse the spin in the body's moving frame without swapping hands.
    world = matrix(src["Root"]) @ matrix(src["Hips"])
    spin = np.unwrap(
        np.arctan2((world @ tr(world[:1]))[:, 1, 0], (world @ tr(world[:1]))[:, 0, 0])
    )
    assert abs(spin[-1]) > 5
    return shift(q, h, rot("z", -2 * np.rad2deg(spin)))


def forward(side, attack, r, b):
    t = phase(side)
    # The existing strike already includes a tuck and shoulder inversion.
    # Recover onto the traversal support trajectory with both hands occupied.
    front = sample(attack, t)
    src = sample(side, t)
    A = matrix(src["Root"]) @ matrix(src["Hips"])
    B = matrix(front["Root"]) @ matrix(front["Hips"])
    h = front["hip"].copy()
    v = ease(t, 32, 48)
    h[:, 0] *= 1 - v
    h[:, 2] += (front["hip"][-1, 2] - h[:, 2]) * v
    h[:, 1] += (side["hip"][:, 1] - h[:, 1]) * v
    shift(src, h, B @ tr(A))
    w = ease(t, 24, 41)
    q = mix(front, src, w)
    fit(q, r, b, front, 1 - w, (w > 0) & (w < 1))
    return q


def backward(roll, ready, r, b):
    # Reverse only the inversion, then plant before countering. Reversing
    # the entire forward recovery would put contact at the inverted apex.
    t = phase(roll)
    q = sample(roll, 48 - t)
    before = sample(ready, t)
    after = sample(ready, t + 5)
    for dst, anchor in ((before, roll["hip"][48 * 4]), (after, roll["hip"][0])):
        h = dst["hip"].copy()
        h[:, [0, 2]] += anchor[[0, 2]] - h[0, [0, 2]]
        shift(dst, h)
    a = ease(t, 0, 10)
    bweight = ease(t, 38, 54)
    out = mix(mix(before, q, a), after, bweight)
    w = a * (1 - bweight)
    return fit(out, r, b, q, w, (w > 0) & (w < 1))


def moving_strike(base, strike, event, mode, r, b):
    t = phase(base)
    contact = 36 if mode == "jump" else 52
    cut = round(t[-1] * 0.27)
    old = sample(strike, t - contact + event)
    upper(old, base, b)
    # Complete the shoulder roll before the lateral cut gains full weight.
    gain = ease(t, cut, contact - 4)
    if mode == "roll":
        # Keep the tool tucked for the shoulder contact even while the
        # counter starts to load. Reach full speed on the planted foot.
        gain = 0.065 * gain + 0.935 * ease(t, 34, contact - 4)
    w = gain * (1 - ease(t, contact + 8, t[-1] - 2))
    q = mix(base, old, w)
    fit(q, r, b, mask=(w > 0) & (w < 1))
    return q, contact, cut


def original(start, old, cut, end, r, b):
    t = phase(old)
    pre = sample(start, t)
    w = ease(t, cut, end)
    q = mix(pre, old, w)
    fit(q, r, b, old, w, (w > 0) & (w < 1))
    return q, w


def remount(track, old, q, row, b, w, carry):
    """Transfer pre-release weapon poses with the authored hand. Leave flight intact."""
    from copy import deepcopy
    from motion797_travel import mount

    t = deepcopy(track)
    side = mobile.primary(row)

    def motion(s):
        A, p = world(q, b)[s + "Hand"]
        U, x = world(old, b)[s + "Hand"]
        M = A @ tr(U)
        return dict(
            idx=np.arange(len(A)), time=q["time"], frame=M, delta=p - mv(M, x), rate=1
        )

    r = dict(row, source_frames=round(phase(q)[-1]), events=[], event=0)
    if r["camera"] == 627:
        parts = t.pop("parts")
    t = mount(t, motion(side), r)
    if r["camera"] == 627:
        t.update(mount(dict(parts=parts), motion("Left"), r))

    def stitch(out, source, prefix):
        if isinstance(out, list):
            for i in range(len(out)):
                x = w[4 * i] if row["camera"] == 446 else w[i]
                if x == 0:
                    out[i] = prefix[i]
                if x == 1:
                    out[i] = source[i]
            return
        for k in ("pose", "nodes", "show"):
            if k in out:
                stitch(out[k], source[k], prefix[k])
        if "parts" in out:
            for key, o in out["parts"].items():
                stitch(o, source["parts"][key], prefix["parts"][key])

    stitch(t, track, carry)
    return t
