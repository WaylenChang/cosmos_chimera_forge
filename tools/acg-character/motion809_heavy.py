"""Reauthor fitted 808B heavy poses against the enlarged 809 head geometry."""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
import json
import base64
import numpy as np
from scipy.spatial.transform import Rotation as R
from scipy.spatial import ConvexHull
from scipy.ndimage import maximum_filter1d, gaussian_filter1d
import motion807_heavy as h
from motion807_heavy import fk, tr, mv, quat, rot, step, matrix, unit, SIDES, leg
from motion809_size import resize

BASE = h.FITTING / "motion808b"
OUT = h.ROOT.parent / "motion809/heavy"


def load():
    pins = json.loads((BASE / "808.json").read_bytes())["inputs"]
    for key, sha in [(h.m.MODEL, "c6dcc77e"), ("studio.js", "9aee373e")]:
        assert h.m.digest(BASE / key) == pins[key] and pins[key].startswith(sha)
    js = (BASE / "studio.js").read_text("utf8")
    _, doc, arr = h.m.read(BASE / h.m.MODEL)
    h.b = h.source.b = h.profile(doc, arr)
    h.source.d, h.source.a = doc, arr
    h.clips = h.source.clips = {c["name"]: c for c in doc["animations"]}
    h.menu = h.source.menu = json.JSONDecoder().raw_decode(
        js.split("const combat794=")[1]
    )[0]
    h.kit = h.source.kit = {
        tag: h.group(js, tag)[2]
        for tag in {g["camera"] for g in h.menu.values() if g["family"] == "heavy"}
    }
    previous = {
        r["clip"]: r
        for f in ["room807b", "room808b"]
        for r in json.loads((h.ROOT / f / "trial.json").read_bytes())
    }
    rows = {}
    for k, g in h.menu.items():
        if g["family"] != "heavy" or k.endswith(("_ranged", "_idle")):
            continue
        r = dict(previous.get(k, h.row(k)))
        c = h.clips[k]
        count = len(arr(c["samplers"][0]["input"]))
        assert count % 4 == 1 and len(c["channels"]) == 54
        r.update(folder="heavy", frames=(count - 1) // 4, file=k + ".npz")
        if k in ("chr_atk_spear_2h_front", "chr_atk_banner_2h_front"):
            # 516 did not export events. Use the original extension as a
            # diagnostic key without adding a gameplay event.
            r["event"] = 13
        assert r["events"] == c["extras"].get("events30", [])
        rows[k] = r
    return rows, doc, arr


def geometry(r):
    tag, w = r["camera"], r["held"]
    part = h.kit[tag]["parts"][w]
    raw = np.frombuffer(base64.b64decode(part["position"]), "<f4").reshape(-1, 3)
    v = resize(tag, w, raw.astype(float))
    return v[ConvexHull(v).vertices]


def point(r, v):
    j = 2 if r["held"] in ("hammer", "axe", "scythe") else 1
    return v[v[:, j] > v[:, j].max() - 0.001].mean(0)


def set_legs(q, c, blend):
    lower = h.solve_legs(c, h.b)
    length = len(blend)
    for key in ("Hips", "Root"):
        M = h.b[key][:3, :3] if key == "Hips" else np.eye(3)
        lower[key] = quat(np.broadcast_to(M, (length, 3, 3)))
    lower = {k: quat(h.slerp(matrix(q[k]), matrix(a), blend)) for k, a in lower.items()}
    lower["hip"] = h.interpolate(q["hip"], c["hip"], blend)
    h.transform(q, h.b, rot("x", 0 * blend), lower)


def lunge(q, r, repeat=False):
    t = q["time"] * 30
    dash = r["clip"].endswith("_dash")
    quick = r["frames"] == 25 or repeat
    z = 0 * t
    if dash:
        # Keep the run approach. Plant the braking foot before the lead
        # heel, then let the pelvis move forward over the planted stance.
        w = step(t, 22, 25) - step(t, 45, 54)
        plant = step(t, 24, 31)
        drive = step(t, 26, 32)
        hip = q["hip"].copy()
        hip[:, 1] = 0.729 - 0.139 * drive + 0.013 * step(t, 36, 44)
        hip[:, 2] = np.minimum(hip[:, 2], 1.05) + 0.046 * drive
        hip[:, 0] = 0.055 * drive
        c = dict(hip=hip, time=q["time"], roll=z)
        for s, side in [(1, "Left"), (-1, "Right")]:
            p = leg(q, side)[0].copy()
            if s == 1:
                p[:, 2] = 0.196 + 1.29 * plant
                p[:, 1] = 0.145 + 0.18 * (1 - plant)
            else:
                p[:, 2] = 0.716
                p[:, 1] = 0.145
            p[:, 0] = s * 0.157
            p[w == 0] = leg(q, side)[0][w == 0]
            c[str(s)] = p
            c["foot" + str(s)] = rot("y", z + (10 if s == 1 else -35))
    elif quick:
        finish = r["frames"]
        w = step(t, 0, 4) - step(t, finish - 4, finish)
        plant = step(t, 4, 12) - step(t, finish - 9, finish - 3)
        drive = step(t, 5, 13) - step(t, finish - 10, finish - 3)
        hip = q["hip"].copy()
        hip[:, 2] += 0.207 * drive
        hip[:, 1] -= 0.192 * drive
        c = dict(hip=hip, time=q["time"], roll=z)
        for s, side in [(1, "Left"), (-1, "Right")]:
            p = leg(q, side)[0].copy()
            if s == 1:
                p[:, 2] += 0.456 * plant
                p[:, 1] += 0.094 * 4 * plant * (1 - plant)
                p[:, 0] += 0.026 * plant
            c[str(s)] = p
            c["foot" + str(s)] = rot("y", z + (10 if s == 1 else -34))
    else:
        w = step(t, 1, 6) - step(t, 59, 64)
        drive = step(t, 14, 34) - step(t, 45, 57)
        hip = q["hip"].copy()
        hip[:, 2] += 0.081 * drive
        hip[:, 1] -= 0.011 * drive
        c = dict(hip=hip, time=q["time"], roll=z)
        for s, side in [(1, "Left"), (-1, "Right")]:
            p, axis = leg(q, side)
            # Keep the trailing foot near the starting line. Take a
            # visible half-metre step instead of splitting both feet back.
            gain = (
                step(t, 15, 28) - step(t, 46, 55)
                if s == 1
                else step(t, 4, 14) - step(t, 54, 63)
            )
            p[:, 2] += (0.204 if s == 1 else 0.124) * gain
            c[str(s)] = p
            c["foot" + str(s)] = axis @ h.b[side + "Foot"][:3, :3].T
    if quick or (r["held"] == "spear" and dash):
        # Keep the planted leg fixed while the pelvis and shoulders drive
        # the final part of the thrust. Unload into the recovery.
        for event in r["events"] or [r["event"]]:
            f = t - event
            if repeat:
                pulse = step(f, -1.4, 0) - step(f, 0.1, 4.1)
                c["hip"][:, 2] += 0.076 * pulse - 0.095 * (
                    step(f, -4, -1.3) - step(f, -1.3, 0)
                )
            else:
                load = step(f, -6, -1.5)
                surge = step(f, -1.65 if quick else -1.22, 0)
                c["hip"][:, 2] += (0.175 if quick else 0.106) * (surge - load)
    set_legs(q, c, w)


def arms(q):
    a = {}
    for s in SIDES:
        pose = fk(q, h.b, s)
        a[s] = [pose[s + j][1] for j in ("UpperArm", "LowerArm", "Hand")]
    return a


def fit(q, orientation, origin, cap=0.37145, slide=None):
    # Solve for one rigid handle inside both reach spheres before posing
    # either arm. Do not stretch limbs or separate the hand from its socket.
    change = orientation @ tr(q["rotation"])
    wrists = arms(q)
    offsets = {s: mv(change, w - q["origin"]) for s, (_, _, w) in wrists.items()}
    if slide is not None:
        for s in SIDES:
            offsets[s] += orientation[:, :, 1] * slide[s][:, None]
    for _ in range(25):
        for s in SIDES:
            start = wrists[s][0]
            d = origin + offsets[s] - start
            origin -= unit(d) * np.maximum(0, h.lengths(d) - cap)
    q["rotation"] = orientation
    q["origin"] = origin
    for s in SIDES:
        A, E, W = wrists[s]
        d = origin + offsets[s] - A
        u, v = h.lengths(E - A), h.lengths(W - E)
        length = h.lengths(d)
        assert np.min(u + v - length) > 0 and np.min(length - abs(u - v)) > 0, (
            s,
            length.min(),
            length.max(),
        )
        pole = mv(h.align(W - A, d), E - A)
        pole = unit(pole - unit(d) * (pole * unit(d)).sum(1, keepdims=True))
        reach = (u * u + length * length - v * v) / (2 * length)
        elbow = (
            A + reach * unit(d) + pole * np.sqrt(np.maximum(0, u * u - reach * reach))
        )
        pose = fk(q, h.b, s)
        C, U, F, H = [
            pose[s + j][0] for j in ("Shoulder", "UpperArm", "LowerArm", "Hand")
        ]
        turn = h.basis(elbow - A, A + d - elbow) @ tr(h.basis(E - A, W - E))
        fore = h.align(mv(turn, W - E), A + d - elbow) @ turn @ F
        q[s + "UpperArm"] = quat(tr(C) @ turn @ U)
        q[s + "LowerArm"] = quat(tr(turn @ U) @ fore)
        q[s + "Hand"] = quat(tr(fore) @ change @ H)
        assert abs(fk(q, h.b, s)[s + "Hand"][1] - A - d).max() < 1e-6


def drive(f, radius, thrust=False):
    """Integrate a normalised torque or force pulse up to the impact key.

    The arm and head expand their working radius while accelerating. Use
    accumulated angular impulse / inertia, or impulse / mass on a thrust.
    The unknown muscle scale is set by the authored angular excursion.
    """
    u = np.linspace(0, 1, 129)
    active = 0.11 + 0.89 * u**2.3
    moment = np.cumsum(active)
    arm = 0.22 + 0.15 * u
    inertia = 0.035 + (1 if thrust else (0.55 * radius + arm) ** 2)
    velocity = moment / inertia
    progress = np.cumsum(velocity)
    progress = (progress - progress[0]) / (progress[-1] - progress[0])
    return np.interp(np.clip(f, 0, 1), u, progress)


def rotate_toward(src, end, weight):
    # Use continuous relative quaternions when a winding pose turns beyond
    # 180 degrees during a blend.
    relative = R.from_matrix(end @ tr(src)).as_quat()
    q = h.source.quat(R.from_quat(relative).as_matrix())
    i = np.argmax(weight)
    if q[i, 3] < 0:
        q = -q
    rv = (
        unit(q[:, :3])
        * 2
        * np.arctan2(np.linalg.norm(q[:, :3], axis=1), q[:, 3])[:, None]
    )
    return R.from_rotvec(rv * weight[:, None]).as_matrix() @ src


def strike(q, r, v):
    t = q["time"] * 30
    k = r["clip"]
    sweep = k.endswith(("_sweep", "_dash")) and not (
        r["held"] == "spear" and k.endswith("_dash")
    )
    spin = k.endswith("_whirlwind")
    thrust = (
        not sweep
        and r["held"] in ("spear", "banner")
        and not k.endswith(("_jump", "_roll"))
    )
    if sweep or thrust:
        lunge(q, r, repeat=spin)
    fwd = "Left" if thrust else "Right"
    events = r["events"] or [r["event"]]
    pts = point(r, v)
    src = q["rotation"]
    origin = q["origin"]
    A, E, W = arms(q)[fwd]
    local = mv(tr(src), W - origin)
    slide = None
    if thrust:
        load = step(t, 0, 6 if not k.endswith("_dash") else 21) - step(
            t, t[-1] - (5 if not spin else 9), t[-1]
        )
        slide = {"Left": -0.537 * load, "Right": -0.355 * load}
        # With a fixed rear grip, let the planted leg drive the last impulse.
        # The heel of the shaft stays forward of the rib cage.
        local[:, 1] += slide[fwd]
    radius = np.linalg.norm(pts - local, axis=1)
    candidate = src.copy()
    offset = origin.copy()
    for e in events:
        i = 4 * e
        f = t - e
        z = np.zeros_like(t)
        short = spin and thrust
        if short:
            lead, tail = 4, 4
        elif spin:
            lead, tail = 6, 6
        elif thrust:
            lead, tail = 9, 10
        else:
            lead, tail = 11, 13
        # Support leads the upper chain and stays planted through the hit.
        blend = step(f, -lead, -lead * 0.45) - step(f, 1.25 if short else 2, tail)
        extend = drive(
            1
            + f
            / (
                4
                if short
                else 7
                if thrust
                else 7.65
                if sweep and r["held"] == "scythe"
                else 9
            ),
            radius[i],
            thrust,
        )
        if thrust:
            pre = 0 * z
            recoil = 0 * z
        elif spin:
            pre = -67 * (1 - extend)
            recoil = 8 * step(f, 0, 2) + 47 * step(f, 1, 6)
        elif sweep:
            pre = -95 * (1 - extend)
            recoil = 4 * step(f, 0, 1.5) + 79 * step(f, 1.2, 8.5)
        else:
            pre = -101 * (1 - extend)
            recoil = 2 * step(f, 0, 1.5) + 19 * step(f, 1.2, 7.5)
        angle = pre + recoil
        # Point the mounted working face, not the middle of a curved shaft.
        # The shoulder offset determines a small inward line to the target.
        side = np.clip(-A[i, 0] + q["hip"][i, 0], -0.17, 0.17)
        target = unit(np.array([[side, 0.0, radius[i] + 0.37145]]))[0]
        if thrust:
            target = unit(np.array([[side, -0.045, radius[i] + 0.37145]]))[0]
        base = src[i] @ unit(pts - local[i])
        M = h.align(base[None, :], target[None, :])[0] @ src[i]
        arc = rot("y" if sweep or spin else "x", angle)
        dest = arc @ M
        next_rot = rotate_toward(src, dest, blend)
        direction = unit(mv(dest, pts - local))
        # Reach is longest at impact. Retain a small physiological bend.
        retraction = step(f, 0.25 if short else 0.65, tail * 0.83)
        if thrust:
            length = 0.37145 - 0.129 * (1 - extend) ** 1.72 - 0.119 * retraction
        else:
            length = 0.37145 - 0.09745 * (1 - extend) ** 1.85 - 0.087 * retraction
        wrist = A + length[:, None] * direction
        if not thrust:
            # Lead with the hands, keeping the long pommel outside the chest
            # and the upper grip ahead of the face in preparation.
            away = np.clip(1 - direction[:, 2], 0, 1)
            wrist[:, 2] += away * (0.21 if sweep or spin else 0.274)
        if sweep:
            if r["held"] == "scythe":
                wrist[:, 0] += 0.159 * (step(f, -8, -5.0) - step(f, -2.75, 0))
            # The torso turns past the target. Follow its chest-space
            # recovery rather than reaching backwards across the ribs.
            blend = step(f, -lead, -lead * 0.45) - step(f, 1, 6.75)
            next_rot = rotate_toward(src, dest, blend)
        if spin and not thrust:
            # Preserve the continuous body turn. Apply the extension to the
            # existing rotating reach, not a counter-rotation of the shoulders.
            blend = step(f, -4.25, -0.5) - step(f, 0.3, 4)
            base_correction = M @ tr(src[i])
            lead_in = step(f, -3.75, -1.1) - step(f, -1.5, 0)
            dest = rot("y", -10.5 * lead_in) @ base_correction @ src
            next_rot = rotate_toward(src, dest, blend)
            projected = A + length[:, None] * unit(mv(dest, pts - local))
            wrist = h.interpolate(
                W, projected, step(f, -2.5, -0.05) - step(f, 0.2, 2.5)
            )
        if thrust:
            # The head engages on the outgoing impulse. Allow the forearm
            # to straighten smoothly while the torso completes the drive.
            blend = step(f, -lead, -lead * 0.4) - step(f, 0.6 if short else 1.6, tail)
            next_rot = rotate_toward(src, dest, blend)
        # Blend in wrist space to avoid cutting across the shaft when
        # reorienting a long weapon.
        wanted = h.interpolate(W, wrist, blend) - mv(next_rot, local)
        active = blend > 0
        candidate[active] = next_rot[active]
        offset[active] = wanted[active]
    if thrust:
        # Even during the preparation, keep the lead hand in place as it slides.
        offset[~active & np.all(candidate == src, axis=(1, 2))] = (W - mv(src, local))[
            ~active & np.all(candidate == src, axis=(1, 2))
        ]
    if sweep:
        f = t - r["event"]
        chest, center = fk(q, h.b)["UpperChest"]
        ahead = chest @ h.b["UpperChest"][:3, :3].T
        # Centre the support hand in the moving chest frame through release.
        rear = arms(q)["Left"][2]
        current = offset + mv(candidate, mv(tr(src), rear - origin))
        loc = mv(tr(ahead), current - center)
        weight = step(f, 1, 4) - step(f, 10, 16)
        correction = np.c_[
            np.maximum(0.016 - loc[:, 0], 0), 0 * f, np.maximum(0.195 - loc[:, 2], 0)
        ]
        offset += mv(ahead, correction) * weight[:, None]
    fit(q, candidate, offset, slide=slide)


def guard(q, r):
    t = q["time"] * 30
    z = t * 0
    mode = r["mode"]
    E = fk(q, h.b)
    chest = E["UpperChest"][1]
    reach = (
        0.276
        + 0.018 * step(t, 4, 11)
        - 0.061 * step(t, 12, 15)
        + 0.043 * step(t, 19, 32)
    )
    if mode == "guard":
        reach = 0.256 + 0.012 * step(t, 2, 10) - 0.012 * step(t, 35, 46)
    deflect = step(t, 7, 12) - step(t, 13, 20) if mode == "parry" else z
    # Put the gripping zone across the chest, between the incoming line
    # and the actor. Keep the curved blade above the shoulders.
    target = unit(np.c_[-0.92 + z, 0.36 + 0.13 * deflect, 0.16 + 0.30 * deflect])
    M = h.align(q["rotation"][:, :, 1], target) @ q["rotation"]
    wrists = arms(q)
    avg = sum(wrists[s][2] for s in SIDES) / 2
    loc = mv(tr(q["rotation"]), avg - q["origin"])
    center = chest + np.c_[-0.072 * deflect, z + 0.035, reach]
    fit(q, M, center - mv(M, loc))


def floor(q, r, v):
    # Pivot about the two-hand grip. A longer tip changes clearance at a
    # fixed angle even if every grip is unchanged.
    drag = r["held"] in ("sword", "blade") and r["clip"].endswith(("_walk", "_run"))
    for attempt in range(7):
        y = q["origin"][:, 1, None] + (q["rotation"][:, 1] @ v.T)
        minimum = y.min(1)
        if minimum.min() > 0.00012:
            break
        lowest = v[y.argmin(1)]
        arms_now = arms(q)
        pivot = sum(arms_now[s][2] for s in SIDES) / 2
        lever = q["origin"] + mv(q["rotation"], lowest) - pivot
        axis = unit(np.c_[-lever[:, 2], 0 * minimum, lever[:, 0]])
        shortfall = np.maximum(0.0007 - minimum, 0)
        span = np.hypot(lever[:, 0], lever[:, 2])
        angle = np.clip(shortfall / np.maximum(span, 0.23), 0, 0.39)
        if not drag:
            angle = gaussian_filter1d(maximum_filter1d(angle, 7), 2)
        A = R.from_rotvec(axis * angle[:, None]).as_matrix()
        fit(q, A @ q["rotation"], pivot + mv(A, q["origin"] - pivot))


def refine(q, r):
    k = r["clip"]
    v = geometry(r)
    if k.startswith("chr_atk_"):
        strike(q, r, v)
    elif k.startswith("chr_def_"):
        guard(q, r)
    else:
        # Heavier carries shift the hands slightly forward, keeping both
        # balance stations and the actor's original travel and timing.
        t = q["time"] * 30
        pitch = -3.5 if k.endswith(("_run", "_walk")) else -2.0
        A = rot("x", pitch + 0 * t)
        pivot = sum(arms(q)[s][2] for s in SIDES) / 2
        fit(
            q, A @ q["rotation"], pivot + mv(A, q["origin"] - pivot) + [0, 0.008, 0.013]
        )
    floor(q, r, v)
    return q


def audit(q, r, src):
    k = r["clip"]
    v = geometry(r)
    ear = arms(q)
    event = [int(e) for e in r["events"]] or [r["event"]]
    pts = point(r, v)
    head = q["origin"] + q["rotation"] @ pts
    speeds = np.linalg.norm(np.diff(head, axis=0), axis=1) * 120
    speed = speeds.reshape(-1, 4).mean(1)
    observed = []
    grip = 0.0
    origin = arms(src)
    for s in SIDES:
        a = mv(tr(src["rotation"]), origin[s][2] - src["origin"])
        z = mv(tr(q["rotation"]), ear[s][2] - q["origin"])
        if (
            r["held"] in ("spear", "banner")
            and k.startswith("chr_atk")
            and (
                "whirlwind" in k or k.endswith("_front") or k == "chr_atk_spear_2h_dash"
            )
        ):
            a[:, 1] = z[:, 1]
        grip = max(grip, float(np.max(np.linalg.norm(z - a, axis=1))))
    assert grip < 1e-5
    feet = [leg(q, s)[0] for s in SIDES]
    if k.startswith("chr_atk_"):
        for e in event:
            i = e * 4
            A, E, W = [
                a[i]
                for a in ear[
                    "Left"
                    if r["held"] in ("banner", "spear")
                    and (
                        "whirlwind" in k
                        or k.endswith("_front")
                        or k == "chr_atk_spear_2h_dash"
                    )
                    else "Right"
                ]
            ]

            def ang(a, b):
                return float(np.degrees(np.arccos(np.clip(unit(a) @ unit(b), -1, 1))))

            obs = dict(
                event=e,
                elbow=ang(A - E, W - E),
                axis=ang(W - A, head[i] - W),
                forward_angle=ang(head[i] - W, np.array([0, 0, 1.0])),
                reach_z=float(head[i, 2] - q["hip"][i, 2]),
                offset_x=float(head[i, 0] - q["hip"][i, 0]),
                hip_y=float(q["hip"][i, 1]),
                step_z=float(feet[0][i, 2] - feet[1][i, 2]),
                arrival=float(speed[e - 1]),
                after=float(speed[e]) if e < r["frames"] else None,
                peak_relative=int(np.argmax(speed[max(e - 5, 0) : e + 4]) - min(e, 5)),
                step_forward=float(feet[0][i, 2] - feet[0][max(0, i - 50), 2]),
            )
            observed.append(obs)
    if k.startswith("chr_def_"):
        t = 24 if r["mode"] == "guard" else 12
        delta = (ear["Left"][2] + ear["Right"][2]) * 0.5 - fk(q, h.b)["UpperChest"][1]
        observed.append(dict(chest_delta=delta[t * 4].tolist()))
    jumps = {}
    for bone, a in q.items():
        if bone[0].isupper():
            rot = R.from_quat(a)
            jumps[bone] = float(
                np.rad2deg((rot[1:] * rot[:-1].inv()).magnitude()).max()
            )
    j = max(jumps, key=jumps.get)
    return dict(
        clip=k,
        observed=observed,
        largest_angle=[j, jumps[j]],
        grip_mm=1000 * grip,
        low_mm=1000 * float(h.elevation(q, v).min()),
    )


def main(selected=()):
    rows, _, _ = load()
    OUT.mkdir(exist_ok=True, parents=True)
    outputs = {}
    report = {}
    for k, r in rows.items():
        if selected and k not in selected:
            continue
        src = h.readclip(k)
        key = k.split("_whirlwind_")[0] + "_whirlwind" if "_whirlwind_" in k else k
        if key != k:
            if key not in outputs:
                outputs[key] = refine(h.readclip(key), rows[key])
            q = outputs[key]
            boundaries = (
                [0, 28, 52, 76, 98]
                if r["held"] in ("spear", "banner")
                else [0, 54, 81, 108, 160]
            )
            a, b = {"start": (0, 1), "loop": (1, 2), "finish": (3, 4)}[
                k.rsplit("_", 1)[1]
            ]
            q = {
                name: arr[4 * boundaries[a] : 4 * boundaries[b] + 1].copy()
                for name, arr in q.items()
            }
            q["time"] = src["time"].copy()
        else:
            q = refine({name: a.copy() for name, a in src.items()}, r)
        outputs[k] = q
        check = report[k] = audit(q, r, src)
        print(
            k,
            round(check["low_mm"], 2),
            check["largest_angle"][0],
            round(check["largest_angle"][1], 1),
            np.round([x for x in check["observed"][-1].values()][1:5], 1)
            if k.startswith("chr_atk")
            else "",
            flush=True,
        )
        assert len(q["time"]) == r["frames"] * 4 + 1 and all(
            np.isfinite(a).all() for a in q.values()
        )
        dest = OUT / r["file"]
        np.savez(dest, **q)
        r["source"] = h.m.digest(dest)
    if not selected:
        h.write(OUT / "audit.json", report)
        h.write(OUT / "trial.json", list(rows.values()))


if __name__ == "__main__":
    import sys

    main(sys.argv[1:])
