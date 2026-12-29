"""Rig-space biomechanical diagnostics. Lengths in metres, times in seconds."""

import numpy as np
from scipy.spatial.transform import Rotation as R
from motion810_blades import matrix, mv, tr
from motion821_arms import SIDES

CHAIN = {
    "Hips": "Root",
    "Spine": "Hips",
    "Chest": "Spine",
    "UpperChest": "Chest",
    "Neck": "UpperChest",
    "Head": "Neck",
}
for side in SIDES:
    for start, links in (
        ("UpperChest", ("Shoulder", "UpperArm", "LowerArm", "Hand")),
        ("Hips", ("UpperLeg", "LowerLeg", "Foot", "Toes")),
    ):
        for part in links:
            CHAIN[side + part] = start
            start = side + part
BONES = ["Root", *CHAIN]
# Review envelopes, not clinical estimates. A composed bend can exceed 90 degrees.
LIMITS = dict(
    elbow=(0, 150),
    knee=(0, 155),
    radial=(-35, 22),
    flex=(-80, 90),
    shoulder=(0, 180),
    hip=(-40, 135),
    ankle=(-55, 35),
    neck=(0, 80),
)
GAITS = dict(
    chr_walk="walk",
    chr_run="run",
    chr_walk_bwd="back",
    chr_sprint="sprint",
    chr_strafe_left="left",
    chr_strafe_right="right",
    chr_sneak_move="sneak",
    chr_crouch_move="sneak",
)
NO_FLOOR = (
    "chr_fly",
    "chr_glide",
    "chr_swim",
    "chr_dive",
    "chr_ledge_hang",
    "chr_fall_freefall",
    "chr_climb",
    "chr_mount_",
    "chr_jump_loop",
)


def dot(a, b):
    return np.sum(a * b, axis=-1)


def norm(x):
    return np.linalg.norm(x, axis=-1)


def unit(x):
    return x / np.maximum(norm(x)[:, None], 1e-10)


def angle(a, b):
    return np.degrees(np.arccos(np.clip(dot(unit(a), unit(b)), -1, 1)))


def runs(mask):
    return np.flatnonzero(np.diff(np.r_[False, mask, False].astype(int))).reshape(-1, 2)


def read_pose(s, k):
    c = s.clips[k]
    t = s.a(c["samplers"][0]["input"]).ravel().astype(float)
    hz = round((len(t) - 1) / t[-1])
    assert hz in (30, 120, 240) and np.max(abs(t - np.arange(len(t)) / hz)) < 1e-5, k
    q = {"time": np.arange(len(t)) / hz, "root": np.zeros((len(t), 3))}
    for h in c["channels"]:
        n = s.d["nodes"][h["target"]["node"]]["name"]
        if n not in BONES:
            continue
        path = h["target"]["path"]
        if path == "translation":
            assert n in ("Hips", "Root", "LeftUpperLeg", "RightUpperLeg")
            n = {"Hips": "hip", "Root": "root"}.get(n, "offset" + n)
        else:
            assert path == "rotation"
        u = c["samplers"][h["sampler"]]
        assert (
            u["input"] == c["samplers"][0]["input"]
            and u.get("interpolation", "LINEAR") == "LINEAR"
        )
        q[n] = s.a(u["output"]).astype(float)
    assert (
        set(q) >= set(BONES + ["hip", "time", "root"])
        and np.isfinite(np.column_stack(list(q.values()))).all()
    ), k
    return q


def world(q, b):
    W = {"Root": (matrix(q["Root"]), q["root"])}
    for n, p in CHAIN.items():
        rot, pt = W[p]
        offset = b[p][:3, :3].T @ (b[n][:3, 3] - b[p][:3, 3])
        W[n] = (
            rot @ matrix(q[n]),
            pt
            + (
                mv(rot, q["hip"])
                if n == "Hips"
                else mv(rot, q["offset" + n])
                if "offset" + n in q
                else rot @ offset
            ),
        )
    return W


def sole(W, b, side):
    # Two points on the rigid foot in the bind ground plane. The toes can articulate separately.
    rot, pt = W[side + "Foot"]
    B = b[side + "Foot"]
    return np.stack(
        [pt + rot @ (B[:3, :3].T @ [0, -B[1, 3], z]) for z in (-0.045, 0.105)], axis=1
    )


def anatomy(W, b):
    chest = W["UpperChest"][0]
    hip = W["Hips"][0]
    res = {}
    for side, sign in zip(SIDES, (1, -1)):
        A, E, H, U, K, F = [
            W[side + n][1]
            for n in ("UpperArm", "LowerArm", "Hand", "UpperLeg", "LowerLeg", "Foot")
        ]
        # Hand +Y points along the palm. +X is radial on the left and ulnar on the right.
        x, y, z = mv(tr(W[side + "Hand"][0]), unit(H - E)).T
        thigh = mv(tr(hip), unit(K - U))
        rel = tr(W[side + "LowerLeg"][0]) @ W[side + "Foot"][0]
        flat = b[side + "LowerLeg"][:3, :3] @ rel @ b[side + "Foot"][:3, :3].T
        res[side] = dict(
            elbow=angle(E - A, H - E),
            knee=angle(K - U, F - K),
            radial=np.degrees(np.arcsin(np.clip(-sign * x, -1, 1))),
            flex=np.degrees(np.arctan2(-z, y)),
            shoulder=angle(E - A, -chest[:, :, 1]),
            hip=np.degrees(np.arctan2(thigh[:, 2], -thigh[:, 1])),
            ankle=np.degrees(np.arctan2(flat[:, 1, 2], flat[:, 2, 2])),
        )
    res["Center"] = dict(
        neck=np.degrees(R.from_matrix(tr(chest) @ W["Head"][0]).magnitude())
    )
    return res


def ranges(W, b, hz):
    out = {}
    for side, row in anatomy(W, b).items():
        for key, x in row.items():
            lo, hi = LIMITS[key]
            over = np.maximum(lo - x, x - hi)
            out[side + key.title()] = [
                round(float(x.min()), 3),
                round(float(x.max()), 3),
                int((over > 0.001).sum()),
                round(float(over.argmax() * 30 / hz), 3),
            ]
    return out


def mode(k, r):
    if r.get("adventure") and r.get("mode") in ("walk", "run", "sneak"):
        return r["mode"]
    return GAITS.get(k)


def cyclic(k, r):
    return bool(
        mode(k, r)
        or (r.get("adventure") and r.get("mode") in ("idle", "crouch"))
        or k.endswith(("_loop", "_loop_short", "_idle"))
        or k
        in (
            "chr_idle_long",
            "chr_climb_move",
            "chr_swim_move",
            "chr_fly_move",
            "chr_dive_move",
            "chr_mount_run",
            "chr_fish_wait",
            "chr_fall_freefall",
        )
    )


def profile(k, r, q, W, b, source=None, route=None):
    t = q["time"]
    hz = round(1 / t[1])
    g = mode(k, r)
    p = W["Neck"][1] - W["Hips"][1]
    # Folded and rolling poses may pass through +/-180. Keep the full range.
    lean = np.degrees(np.arctan2(p[:, 2], p[:, 1]))
    feet = [sole(W, b, s) for s in SIDES]
    belt = np.zeros((len(t), 3))
    steps = 0
    cadence = length = 0.0
    speed = np.zeros(3)
    if g:
        delta = W["LeftFoot"][1] - W["RightFoot"][1]
        axis = 0 if g in ("left", "right") else 2
        steps = 2 * int(np.argmax(abs(np.fft.rfft(delta[:-1, axis]))[1:]) + 1)
        cadence = 60 * steps / t[-1]
        # Use robust velocity during the central, flat portion of support.
        rates = []
        for f in feet:
            y = f[:, :, 1].mean(1)
            v = np.gradient(f.mean(1), axis=0) * hz
            rates.extend(-v[y <= np.quantile(y, 0.28), axis])
        speed[axis] = np.median(rates)
        if g == "sprint":
            speed[axis] = np.median([a for a in rates if a > 0])
        length = abs(speed[axis]) * 60 / cadence
        belt = t[:, None] * speed
    elif source and source["steps"]:
        speed = np.array(source["beltMps"])
        # Prefix uses treadmill travel, then root motion takes over.
        end = route["tick"] / 30
        decel = 0.02 if route["tick"] == 6 else 0.1
        u = np.clip((t - end) / decel, 0, 1)
        belt = (np.minimum(t, end) + decel * (u - u * u / 2))[:, None] * speed
        length = source["stepM"]
        cadence = source["spm"]
        if source["kind"] == "run" and np.ptp(q["hip"][:, 2]) < 0.01:
            belt = t[:, None] * speed
            steps = source["steps"]
            g = "running attack"
    masks = []
    for f in feet:
        # Both ends close to floor. Neither the speed nor measured drift gates support.
        threshold = (
            0.006
            if g and k.startswith("chr_adv_") and not (g == "walk" and t[-1] < 1.5)
            else 0.018
        )
        ok = (np.max(abs(f[:, :, 1]), axis=1) < threshold) & (
            abs(f[:, 1, 1] - f[:, 0, 1]) < 0.026
        )
        if source and source["steps"]:
            end = (
                len(t) - 1 if g == "running attack" else round(route["tick"] * hz / 30)
            )
            ok[: end + 1] = np.max(abs(f[: end + 1, :, 1]), axis=1) < 0.006
        if k.startswith(NO_FLOOR):
            ok[:] = False
        for i, j in runs(ok):
            if j - i < max(2, round(0.06 * hz)):
                ok[i:j] = False
        masks.append(ok)
    flags = np.sum(masks, axis=0)
    info = dict(
        kind=g
        or (
            "entry"
            if cadence
            else "off-ground"
            if k.startswith(NO_FLOOR)
            else "nonperiodic"
        ),
        hz=hz,
        ticks=round(30 * t[-1]),
        steps=steps,
        spm=round(cadence, 4),
        stepM=round(length, 6),
        beltMps=speed.round(7).tolist(),
        leanDeg=np.round([np.median(lean), lean.min(), lean.max()], 3).tolist(),
        support=[runs(a).tolist() for a in masks],
        doublePct=round(100 * (flags == 2).mean(), 2),
        noFlatPct=round(100 * (flags == 0).mean(), 2),
        loop=cyclic(k, r),
    )
    return info, belt, masks


def slip(W, b, belt, masks, hz):
    out = []
    for side, mask in zip(SIDES, masks):
        f = sole(W, b, side) + belt[:, None, :]
        for i, j in runs(mask):
            x = f[i:j, :, [0, 2]]
            drift = norm(x - x[:1])
            step = norm(np.diff(x, axis=0))
            a, p = np.unravel_index(drift.argmax(), drift.shape)
            out.append(
                [
                    side,
                    round(i * 30 / hz, 3),
                    round((j - 1) * 30 / hz, 3),
                    round(float(drift.max() * 1000), 3),
                    round(float(step.max() * 1000 * hz / 30), 3),
                    round((i + a) * 30 / hz, 3),
                    ("heel", "ball")[p],
                ]
            )
    return out
