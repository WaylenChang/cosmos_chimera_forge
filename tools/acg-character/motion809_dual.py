"""809 paired attacks from the 808B control, with 120 Hz authored arm paths."""

from motion808_dual import ART, SOURCE, HANDS, read, write, m, np, fk
from motion807_dual import (
    SEGMENTS,
    FULL,
    SPIN,
    profile,
    rot,
    quat,
    matrix,
    rig,
    ramp,
    solve_legs,
)
from scipy.spatial.transform import Rotation as R
from motion809_size import resize
from motion807_dual import parts
from scipy.interpolate import PchipInterpolator as Pchip

STAGE = ART / "astraArt18/fitting/motion808b"
OUT = ART / "motion809/dual"
ROOT = ART / "motion797"
SIGNS = {"Right": -1, "Left": 1}
GRIPS = read(rig.OUT / "fit.json")["grips"]["dual"]
ARMS = ("UpperArm", "LowerArm", "Hand")
SIDES = (("Right", -1), ("Left", 1))


def T(x):
    return np.swapaxes(x, -2, -1)


def load():
    pins = read(STAGE / "808.json")["inputs"]
    for name, tag in ((m.MODEL, "c6dcc77e"), ("studio.js", "9aee373e")):
        assert pins[name].startswith(tag) and m.digest(STAGE / name) == pins[name]
    _, doc, a = m.read(STAGE / m.MODEL)
    return doc, a


def source_rows():
    rows = {}
    for version, room in (("807", "807b"), ("808", "808b")):
        for r in read(ROOT / ("room" + room) / "trial.json"):
            if r.get("stem") == "dual" and r["clip"].startswith(
                ("chr_atk_", "chr_def_")
            ):
                path = ART / ("motion" + version) / r["folder"] / r["file"]
                assert m.digest(path) == r["source"], r
                rows[r["clip"]] = r, path
    assert len(rows) == 33
    return rows


def curve(f, d):
    keys = sorted(d)
    return Pchip(keys, [d[k] for k in keys])(f.clip(keys[0], keys[-1]))


def mix(a, b, w):
    diff = R.from_matrix(T(a) @ b).as_rotvec()
    return a @ R.from_rotvec(w[:, None] * diff).as_matrix()


def local(q, key, parent, world, b, w):
    target = T(parent) @ world @ b[key][:3, :3]
    q[key] = quat(mix(matrix(q[key]), target, w))


def blade_lengths():
    return {
        k: float(resize(613, "right", parts.joint(g["left"])[0])[:, 1].max())
        for k, g in read(SOURCE / "parts.json").items()
    }


LENGTHS = blade_lengths()


def strike_phase(t, variant):
    # d(I*omega)/dt = external torque. Relative inertia includes the arm,
    # the changing projected radius of the blade and a fixed shoulder term.
    # The muscle impulse grows into contact, then the target absorbs it.
    x = np.linspace(0, 1, 33)
    projected = 0.53 + 0.47 * x * x * (3 - 2 * x)
    reach = LENGTHS.get(
        {"short": "twin", "medium": "hammer", "dagger": "dagger"}.get(variant, "sword")
    )
    inertia = (
        0.16
        + 0.12 * projected**2
        + 0.40 * (0.372 * projected + 0.5 * reach * projected) ** 2
    )
    momentum = 0.09 + (0.95 + reach * 0.3) * x**3.35
    speed = momentum / inertia
    angle = np.r_[0, np.cumsum(speed[:-1] + speed[1:])]
    return Pchip(x, angle / angle[-1])(np.clip(1 + t / 8, 0, 1))


def arm(q, b, shoulder, side, axis, elevation, bend, twist, push, w, frame=None):
    # Keep a nonzero elbow plane and preserve the hand-local socket.
    sign = SIGNS[side]
    basis = rot("y", axis) @ rot("x", -elevation)
    if frame is not None:
        basis = frame @ basis
    high = basis @ rot("x", bend * 0.5)
    low = basis @ rot("x", -bend * 0.5)
    h = low @ rot("z", twist * sign) @ rot("x", push) @ np.array(GRIPS[side]["frame"])
    da = np.stack([sign * high[:, :, 2], sign * high[:, :, 0], high[:, :, 1]], 2)
    fore = low[:, :, 2]
    delta = b[side + "Hand"][:3, 3] - b[side + "LowerArm"][:3, 3]
    aim = h @ (delta / np.linalg.norm(delta))
    cross = np.cross(aim, fore)
    angle = np.arctan2(np.linalg.norm(cross, axis=1), (aim * fore).sum(1))
    dl = R.from_rotvec(rig.unit(cross) * angle[:, None]).as_matrix() @ h
    for key, d in zip(ARMS, (da, dl, h)):
        local(q, side + key, shoulder, d, b, w)
        shoulder = d @ b[side + key][:3, :3]


def strike(q, b, nodes, r, side, e, mode):
    f = q["time"] * 30
    s = SIGNS[side]
    t = f - e
    p = strike_phase(t, r.get("variant"))
    # Resist through contact, then let the blade travel on before gathering.
    tail = curve(t, {0: 0, 1: 0.044, 2: 0.15, 4: 1, 6: 1.12})
    w = ramp(t, -11, -7) * (1 - ramp(t, 4, 10))
    straight = curve(t, {-8: 0, -5: 0.23, -2: 0.84, 0: 1, 1: 0.99, 4: 0.43, 7: 0})
    bend = 4 + (1 - straight) * 47
    push = 84 - (1 - straight) * 46
    if mode == "sweep":
        yaw = s * (96 * (1 - p) - 4.3 - 28 * tail)
        height = -5 - (1 - straight) * 10 - 4 * tail
        twist = -17 - 32 * (1 - straight)
    else:
        # Split the two cuts vertically at the X. Both hands stay clear at
        # the simultaneous event and the full length of each weapon is used.
        paired = mode in ("cross", "overhead", "finish")
        yaw = s * (25 * (1 - p) - 4)
        height = 81 * (1 - p) - 5 - 16 * tail
        twist = -5 + 7 * (1 - straight)
        if paired:
            # Spread hands before the cut. The projected X uses staggered
            # heights and near-parallel handles under load.
            yaw = s * (32 * (1 - p) + 4 + 6 * tail)
            twist = -17 + 4 * (1 - straight)
            push = 84 - 16 * (1 - straight)
            bend = 4 + 25 * (1 - straight)
            if mode == "cross":
                offset = (6 + 9 * tail) * s
                yaw = s * (48 * (1 - p) + 2 - 4 * tail)
                w = ramp(t, -16, -10) * (1 - ramp(t, 12, 22))
                height = 54 * (1 - p) - 6 + offset - 13 * tail
                yaw += s * curve(t, {2: 0, 5: 0, 9: 22, 16: 22})
                # The two edges cross in projection only after they have
                # cleared each other vertically.
                twist += 33 * tail
                push -= 12 * tail
                bend += 10 * tail
            else:
                height = 67 * (1 - p) - 5 - 12 * tail
            if mode == "finish":
                w = ramp(t, -8, -4)
                w *= 1 - ramp(t, 5, 13)
            elif mode == "overhead":
                w = ramp(t, -12, -7) * (1 - ramp(t, 7, 15))
    arm(
        q,
        b,
        nodes[side + "Shoulder"][:, :3, :3],
        side,
        yaw,
        height,
        bend,
        twist,
        push,
        w,
    )


def defend(q, b, nodes, r):
    f = q["time"] * 30
    guard = r["mode"] == "guard"
    parry = r["mode"] == "parry"
    w = (ramp(f, 0, 7) - ramp(f, 31, 40)) if guard else np.ones_like(f)
    brace = (ramp(f, 4, 10) - ramp(f, 11, 15)) if not guard else f * 0
    recoil = (ramp(f, 11, 15) - ramp(f, 16, 25)) if not guard else f * 0
    parry_yaw = (
        curve(f, {0: 0, 7: -12, 11: 0, 14: 18, 23: 0, 34: 0}) if parry else f * 0
    )
    for side, s in SIDES:
        arm(
            q,
            b,
            nodes[side + "Shoulder"][:, :3, :3],
            side,
            s * (6 - brace * 3 + recoil * 4) + parry_yaw,
            -12 + brace * 3 + recoil * 9,
            67 - brace * 9 + recoil * 17,
            -14 + brace * 5,
            29 + brace * 2,
            w,
        )


def adjust_lunge(q, r, nodes, b):
    f = q["time"] * 30
    lead = r["sides"][0]
    first, last = r["events"][0], r["events"][-1]

    # Start with the original support cycle, then plant farther downrange.
    a = ramp(f, first - 10, first) - ramp(f, last + 6, last + 15)
    press = ramp(f, first - 8, first) - ramp(f, last + 4, last + 14)
    hip = q["hip"].copy()
    hip[:, 1] -= 0.036 * press
    hip[:, 2] += 0.055 * press
    c = dict(hip=hip, time=q["time"], roll=f * 0)
    for side, s in SIDES:
        point = nodes[side + "Foot"][:, :3, 3].copy()
        if side == lead:
            point[:, 2] += 0.079 * a
        c[str(s)] = point
        c["foot" + str(s)] = (
            nodes[side + "Foot"][:, :3, :3] @ b[side + "Foot"][:3, :3].T
        )
    # Transfer the two leg chains under a neutral pelvis during the lunge.
    # Preserve the original world trunk, including the approach and the exit.
    blend = ramp(f, first - 12, first - 9) - ramp(f, last + 12, last + 17)
    legs = solve_legs(c, b)
    prev = matrix(q["Hips"])
    new = mix(prev, np.tile(b["Hips"][:3, :3], (len(f), 1, 1)), blend)
    q["Spine"] = quat(T(new) @ prev @ matrix(q["Spine"]))
    q["Hips"] = quat(new)
    q["hip"] += blend[:, None] * (hip - q["hip"])
    for k, v in legs.items():
        q[k] = quat(mix(matrix(q[k]), matrix(v), blend))


def spin(q, b):
    f = q["time"] * 30
    # Lunge, release into a half-turn, and land on the opposite lead.
    heading = curve(
        f,
        {
            0: 0,
            13: -22,
            20: 2,
            27: 34,
            30: 58,
            31: 70,
            32: 90,
            33: 93,
            34: 100,
            38: 176,
            40: 234,
            41: 270,
            42: 273,
            44: 294,
            51: 367,
            58: 360,
            67: 360,
        },
    )
    y = rot("y", heading)
    crouch = curve(
        f,
        {0: 0, 15: 0.5, 23: 0.45, 31: 1, 33: 1, 37: 0.35, 41: 1, 43: 1, 52: 0.4, 64: 0},
    )
    fly = ramp(f, 33, 37) - ramp(f, 37, 41)
    press = ramp(f, 17, 31) - ramp(f, 45, 59)
    h = np.c_[f * 0, 0.78 - 0.18 * crouch + 0.06 * fly, 0.29 * press]
    c = dict(time=q["time"], hip=h.copy(), roll=f * 0)
    footyaw = curve(
        f, {0: 0, 16: 0, 31: 90, 33: 90, 41: 270, 44: 270, 58: 360, 67: 360}
    )
    for side, s in SIDES:
        step = ramp(f, 16 if s < 0 else 21, 28 if s < 0 else 31)
        recover = ramp(f, 44 if s < 0 else 49, 54 if s < 0 else 59)
        stance = step - recover
        p = np.c_[
            s * (0.15 + 0.19 * stance),
            0.145 + 0.144 * fly + 0.095 * np.sin(np.pi * stance),
            -s * 0.114 + stance * 0.114 * s,
        ]
        world = np.einsum("nij,nj->ni", rot("y", footyaw), p)
        world[:, 2] += 0.29 * stance
        c[str(s)] = np.einsum("nij,nj->ni", T(y), world - h) + h
        c["foot" + str(s)] = rot("y", footyaw - heading + s * (17 + 35 * stance))
    q.update(solve_legs(c, b))
    q["hip"] = c["hip"]
    q["Hips"] = quat(y @ b["Hips"][:3, :3])
    for n in (
        "Spine",
        "Chest",
        "UpperChest",
        "LeftShoulder",
        "RightShoulder",
        "Neck",
        "Head",
    ):
        parent = {
            "Spine": "Hips",
            "Chest": "Spine",
            "UpperChest": "Chest",
            "Neck": "UpperChest",
            "Head": "Neck",
        }.get(n, "UpperChest")
        q[n] = quat(
            mix(
                matrix(q[n]),
                np.tile(b[parent][:3, :3].T @ b[n][:3, :3], (len(f), 1, 1)),
                press,
            )
        )
    gaze = curve(f, {14: 0, 22: 0, 32: -52, 36: -28, 38: 0, 41: 52, 45: 12, 55: 0})
    for joint, parent, weight in (("Neck", "UpperChest", 0.55), ("Head", "Neck", 0.45)):
        q[joint] = quat(
            mix(
                matrix(q[joint]),
                b[parent][:3, :3].T @ rot("y", weight * gaze) @ b[joint][:3, :3],
                press,
            )
        )
    for side, s in SIDES:
        w = ramp(f, 17, 27) - ramp(f, 46, 56)
        z = f * 0
        arm(
            q,
            b,
            y @ b[side + "Shoulder"][:3, :3],
            side,
            90 * s + z,
            -5 + z,
            4 + z,
            z,
            84 + z,
            w,
            y,
        )


def wheel(q, b):
    f = q["time"] * 30
    # Keep the axle along actor X. Local up becomes X and the shoulders line
    # up with opposite radii. A positive X rotation sends +Y toward +Z.
    pos = curve(
        f,
        {
            12: -65,
            19: -23,
            21: 0,
            22: 14,
            23: 34,
            24: 59,
            25: 90,
            26: 98,
            27: 119,
            28: 149,
            29: 180,
            30: 194,
            31: 214,
            32: 239,
            33: 270,
            34: 278,
            35: 299,
            36: 329,
            37: 360,
            39: 390,
            44: 360,
        },
    )
    w = ramp(f, 12, 21) - ramp(f, 37, 44)
    axle = rot("x", pos) @ rot("z", -90 * w)
    q["Root"] = quat(np.tile(b["Root"][:3, :3], (len(f), 1, 1)))
    direction = rot(
        "x",
        pos * (f < 21) * ramp(f, 12, 21)
        + pos * ((f >= 21) & (f <= 37))
        + (pos - 360) * (f > 37) * (1 - ramp(f, 37, 44)),
    ) @ rot("z", -90 * w)
    q["Hips"] = quat(direction @ b["Hips"][:3, :3])
    # Unfold both legs and align the whole spine with the transverse axis.
    for side, s in SIDES:
        parent = "Hips"
        for suffix in ("UpperLeg", "LowerLeg", "Foot", "Toes"):
            child = side + suffix
            pure = b[parent][:3, :3].T @ b[child][:3, :3]
            q[child] = quat(mix(matrix(q[child]), np.tile(pure, (len(f), 1, 1)), w))
            parent = child
    for n in (
        "Spine",
        "Chest",
        "UpperChest",
        "LeftShoulder",
        "RightShoulder",
        "Neck",
        "Head",
    ):
        parent = {
            "Spine": "Hips",
            "Chest": "Spine",
            "UpperChest": "Chest",
            "Neck": "UpperChest",
            "Head": "Neck",
        }.get(n, "UpperChest")
        q[n] = quat(
            mix(
                matrix(q[n]),
                np.tile(b[parent][:3, :3].T @ b[n][:3, :3], (len(f), 1, 1)),
                w,
            )
        )
    for side, s in SIDES:
        z = f * 0
        arm(
            q,
            b,
            axle @ b[side + "Shoulder"][:3, :3],
            side,
            90 * s + z,
            -4 + z,
            3 + z,
            z,
            85 + z,
            w,
            axle,
        )
    # A longer ballistic arc clears the longest member of each loadout.
    start, end = 13, 45
    flight = ((f - start) / (end - start)).clip(0, 1)
    y = curve(
        f,
        {
            0: 0.784,
            8: 0.638,
            13: 0.81,
            45: 0.81,
            47: 0.619,
            52: 0.651,
            60: 0.76,
            71: 0.784,
        },
    )
    q["hip"][:, 1] = y + 4.905 * ((end - start) / 30) ** 2 * flight * (1 - flight)
    q["hip"][:, 2] = 0.99 * flight
    # Start and finish on fixed soles. Unfold both legs towards the axle.
    h = q["hip"].copy()
    h[:, 1] = y
    c = dict(hip=h, time=q["time"], roll=f * 0)
    for side, s in SIDES:
        c[str(s)] = np.c_[0.15 * s + f * 0, 0.145 + f * 0, -s * 0.114 + 0.99 * flight]
        c["foot" + str(s)] = rot("y", s * 13 + f * 0)
    planted = solve_legs(c, b)
    for k, v in planted.items():
        q[k] = quat(mix(matrix(v), matrix(q[k]), w))


def save(q, row, doc, a):
    nodes, _ = fk(doc, a, q)
    for p, side in HANDS:
        g = nodes[side + "Hand"] @ q[p + "mount"]
        q[p + "rotation"] = g[:, :3, :3]
        q[p + "origin"] = g[:, :3, 3]
    path = OUT / row["file"]
    np.savez(path, **q)
    return dict(row, folder="dual", source=m.digest(path))


def generate():
    OUT.mkdir(parents=True, exist_ok=True)
    doc, a = load()
    b = profile(doc, a)
    rows = source_rows()
    results = {}
    for k, (row, path) in rows.items():
        src = row.get("baseClip", k)
        if src in SEGMENTS:
            continue
        q = dict(np.load(path))
        f = q["time"] * 30
        nodes, delta = fk(doc, a, q)
        if src.startswith("chr_def_"):
            defend(q, b, nodes, row)
        elif src == SPIN:
            spin(q, b)
        elif src == FULL:
            wheel(q, b)
            nodes, _ = fk(doc, a, q)
            for side, s in SIDES:
                strike(q, b, nodes, row, side, 45, "finish")
        else:
            if src.startswith(
                ("chr_atk_melee_", "chr_atk_dash_", "chr_atk_dual_cross")
            ):
                adjust_lunge(q, row, nodes, b)
                nodes, _ = fk(doc, a, q)
            if "roll" in k:
                # Rotate only the distal aiming frame to raise the blade
                # clear of the ground during inversion.
                for p, s in HANDS:
                    t = f
                    lift = curve(t, {0: 0, 11: 0, 15: 10, 18: 9, 21: 0, 30: 0, 38: 0})
                    H = nodes[s + "Hand"][:, :3, :3]
                    direction = (H @ q[p + "mount"][:3, :3])[:, :, 1]
                    axis = rig.unit(np.cross(direction, [0, 1, 0]))
                    g = R.from_rotvec(axis * np.radians(lift[:, None])).as_matrix()
                    q[s + "Hand"] = quat(T(nodes[s + "LowerArm"][:, :3, :3]) @ g @ H)
            for index, (e, side) in enumerate(
                zip(row["events"], row["sides"], strict=True)
            ):
                mode = "sweep"
                if "dual_cross" in k:
                    mode = "cross"
                if "melee_front" in k and index == 0:
                    mode = "front"
                if "jump" in k or "roll" in k:
                    mode = "overhead"
                strike(q, b, nodes, row, side, e, mode)
        results[k] = save(q, row, doc, a)
        if src == FULL:
            for clip, (lo, hi) in SEGMENTS.items():
                name = clip + k[len(src) :]
                part = {
                    n: v if n.endswith("mount") else v[4 * lo : 4 * hi + 1].copy()
                    for n, v in q.items()
                }
                part["time"] = np.arange((hi - lo) * 4 + 1) / 120
                results[name] = save(part, rows[name][0], doc, a)
        print(k, flush=True)
    assert len(results) == len(rows)
    write(OUT / "trial.json", [results[k] for k in rows])


if __name__ == "__main__":
    generate()
