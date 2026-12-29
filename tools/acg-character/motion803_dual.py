"""Build Amemori 803 paired weapons from the 802 authoring and planted carriers.

Reviewed the silent 787 dual source at https://gamewith.jp/mhwilds/461259.
High rear view sampled at 0.1 s intervals. Load through 0.30 s, first swipe at
0.40 s, trail fades at 0.50–0.60 s and repeated cuts around 0.8, 1.2 and 1.5 s.
The alternating 802 cuts already space contacts 13–15 ticks apart. Preserve
that timing for the short reach variants. Spin, wheel, block and hit poses
are original interpretations. Events assume a successful hit in the viewer.
Run motion803_dual_check.py to check paired heads and sampled uncovered limbs.
"""

from motion801_dual import (
    ART,
    OLD,
    np,
    rig,
    read,
    write,
    m,
    author,
    rot,
    fk,
    ramp,
    curve,
    READY,
    GUARD,
    BRACE,
    FULL,
    SPIN,
    CROSS,
    START,
    LOOP,
    END,
    patch,
    matrix,
    quat,
    tr,
    overhead,
    spin,
    wheel,
    standard,
    cross,
    transplant,
)
from motion797_travel import profile, solve_legs
from motion803_dual_gait import gait
import parts

OUT = ART / "motion803/dual"
BASE = OLD / "room802"
STAGE = ART / "astraArt18/fitting/motion802"
JUMP = "chr_atk_dual_jump"
TEMPLATES = read(BASE / "trial.json")
HANDS = [("", "Right"), ("left_", "Left")]
SEGMENTS = {START: (0, 21), LOOP: (21, 37), END: (37, 71)}
SHORT = {"twin", "dagger", "wand"}


def prepare():
    meta = read(STAGE / "802.json")["inputs"]
    for key, pin in [(m.MODEL, "b5c0cbb4"), ("studio.js", "d02e1056")]:
        assert meta[key].startswith(pin) and m.digest(STAGE / key) == meta[key]
    _, doc, arr = m.read(STAGE / m.MODEL)
    rig.fit = read(rig.OUT / "fit.json")
    rig.B, rig.inv, rig.par, rig.core = rig.bind()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "parts.json").write_bytes((ART / "motion801/dual/parts.json").read_bytes())
    return doc, arr


def motion(f, torso, r, left):
    z = f * 0
    return (np.column_stack([torso, r, left]), f, -1, 0, z, z, z, "dual"), None, None


def travel(c, short):
    f = c["time"] * 30
    phase = c["phase"]
    run = c["speed"] > 2
    z = f * 0
    drive = np.sin(phase)
    body = np.c_[
        z, z + 0.75, z, (12 if run else 6) * drive, c["lean"], 2 * np.cos(phase), z + 3
    ]

    def arm(s):
        swing = s * drive
        lead = s * np.sin(phase - 0.31)
        # The forearm trails the elbow. Each arm advances with the opposite leg.
        if run and short:
            return np.c_[
                80 - 52 * swing,
                -46 + 13 * swing,
                30 - 19 * lead,
                -19 + 32 * lead,
                z - 21,
                26 + 8 * lead,
            ]
        if run:
            return np.c_[
                71 - 33 * swing,
                -54 + 9 * swing,
                26 - 15 * lead,
                -13 + 22 * lead,
                z - 18,
                23 + 6 * lead,
            ]
        scale = 1.35 if short else 1
        return np.c_[
            57 - 27 * scale * swing,
            -62 + 6 * swing,
            17 - 8 * lead,
            -23 + 13 * scale * lead,
            z - 18,
            22 + 4 * lead,
        ]

    return motion(f, body, arm(-1), arm(1))


def defense(action, n):
    f = np.arange(4 * n + 1) / 4
    ready = [0, 0.72, 0.012, 7, 17, -2, 5]
    shield = [31, -39, -10, 24, -9, 15]
    second = [49, -49, -13, 15, -9, 15]
    if action == "guard":
        body = {
            0: BRACE,
            8: ready,
            18: [0, 0.716, 0.018, 7, 18, -2, 6],
            30: ready,
            n: BRACE,
        }
        r = {0: READY, 8: shield, 30: shield, n: READY}
        left = {0: READY, 10: second, 31: second, n: READY}
    elif action == "block":
        body = {
            0: ready,
            9: [0, 0.70, 0.038, 4, 20, -1, 6],
            11: [0, 0.70, 0.038, 4, 20, -1, 6],
            14: [-0.034, 0.673, -0.04, 19, 7, -8, 8],
            17: [-0.032, 0.68, -0.036, 17, 8, -7, 8],
            25: [0.01, 0.71, 0.019, 4, 20, 0, 5],
            n: ready,
        }
        r = {
            0: shield,
            9: [25, -26, -10, 17, -8, 16],
            11: [25, -26, -10, 17, -8, 16],
            14: [62, -42, -19, 35, -13, 19],
            18: [57, -41, -17, 32, -12, 19],
            n: shield,
        }
        left = {
            0: second,
            9: [35, -45, -16, 11, -8, 11],
            11: [35, -45, -16, 11, -8, 11],
            15: [70, -53, -14, 25, -12, 15],
            18: [65, -52, -13, 24, -12, 15],
            n: second,
        }
    else:
        body = {
            0: BRACE,
            6: BRACE,
            9: [-0.021, 0.738, -0.039, -18, -14, 7, 7],
            13: [-0.04, 0.689, -0.07, -26, -20, 10, 8],
            18: [-0.031, 0.681, -0.053, -17, -6, 7, 6],
            25: [0.016, 0.717, 0.019, 8, 22, -4, 3],
            n: BRACE,
        }
        r = {
            0: READY,
            7: READY,
            12: [96, -32, 43, 14, -16, 21],
            18: author.WIDE,
            26: GUARD,
            n: READY,
        }
        left = {
            0: READY,
            8: READY,
            14: [119, -42, 65, -14, -14, 22],
            21: author.WIDE,
            29: GUARD,
            n: READY,
        }
    return motion(f, curve(f, body), curve(f, r), curve(f, left))


def airborne(row, short):
    plan, feet, _ = wheel(row)
    x, f = plan[:2]
    # Store angular travel unwrapped. Positive X carries up toward forward (+Z).
    # The two arms occupy opposite forward/back sectors around the transverse axis.
    pitch = curve(
        f,
        {
            0: 0,
            15: 0,
            18: -25,
            20: -17,
            21: 0,
            37: 360,
            38: 377,
            40: 385,
            43: 360,
            71: 360,
        },
    )
    pitch[(f >= 21) & (f <= 37)] = 22.5 * (f[(f >= 21) & (f <= 37)] - 21)
    loaded = [0, 0.638, -0.038, -15, 36 if short else 31, 2, 3]
    mid = [0, 0.724, 0, 53, 0, 0, 2]
    x[:, :7] = curve(
        f,
        {
            0: BRACE,
            8: loaded,
            11: loaded,
            15: [0, 0.813, 0, 0, 8, 0, 7],
            21: mid,
            37: mid,
            43: [0, 0.812, 0, 0, 12, 0, 9],
            45: [0, 0.664, 0.057, 0, 40 if short else 32, 0, 4],
            48: [0, 0.62, 0.082, 0, 50 if short else 41, 0, 1],
            51: [0, 0.62, 0.082, 0, 50 if short else 41, 0, 1],
            60: author.RIGID,
            71: BRACE,
        },
    )
    for i, pose in [(7, [19, -8, 7, 2, 0, 77]), (13, [155, -8, 170, 2, 0, 77])]:
        old = x[:, i : i + 6].copy()
        x[:, i : i + 6] = curve(
            f,
            {
                0: READY,
                8: author.CHARGE,
                11: author.CHARGE,
                15: author.WIDE,
                21: pose,
                37: pose,
                39: (
                    [117, -42, 112, 12, -6, 60] if i == 13 else [43, -37, 19, 6, -4, 60]
                ),
                41: [80, -43, 44, 2, -8, 31],
                **{j: old[j * 4] for j in (43, 44, 45, 46, 49, 52, 60, 71)},
            },
        )
    row.update(
        event=25, events=[25, 33, 45, 45], sides=["Right", "Left", "Right", "Left"]
    )
    return plan, feet, rot("x", pitch)


def design(row, variant):
    k = row["clip"]
    short = variant == "short"
    if k == FULL:
        return airborne(row, short)
    if k == SPIN:
        plan, feet, _ = spin(row)
        x, f = plan[:2]
        # Release the hips first. Deliver the central quarter turn in 2.5 ticks.
        yaw = curve(
            f,
            {
                0: 0,
                17: 0,
                22: 8,
                29: 52,
                32: 90,
                33: 94,
                37: 153,
                38: 180,
                40.5: 270,
                41: 277,
                44: 333,
                47: 365,
                50: 374,
                54: 374,
                67: 360,
            },
        )
        row.update(events=[32, 41], event=32)
        if short:
            x[:, 4] += 9 * (
                ramp(f, 3, 12) - ramp(f, 19, 28) + ramp(f, 45, 51) - ramp(f, 54, 64)
            )
        return plan, feet, rot("y", yaw)
    if k == CROSS or row.get("mode") == "run":
        plan, feet, heading = cross(row)
    elif row.get("mode"):
        plan, feet, heading = overhead(row)
    else:
        plan, feet, heading = standard(row)
    x, f = plan[:2]
    if k == JUMP:
        # Short tools need reach from the spine, shoulder and both elbows.
        # Keep the 802 leg tracks unchanged, including the final rear knee plant.
        u = f - 43
        w = ramp(u, -4, 0) - ramp(u, 6, 15)
        if variant:
            amount = {"short": 1.18, "medium": 0.81, "dagger": 1.56}[variant]
            x[:, 4] += ((41.5 if variant == "dagger" else 35) * amount) * (
                ramp(u, -10, 0) - ramp(u, 6, 17)
            )
            for i in (7, 13):
                x[:, i : i + 6] += (amount * w)[:, None] * [5, -2, -4, -7, 0, 12]
                if variant == "dagger":
                    x[:, i + 3] -= 1.5 * w
                    x[:, i] -= 22 * w
                    x[:, i + 2] -= 14 * w
                    # Lead the impact with the elbow to avoid a late swivel at extension.
                    x[:, i + 3] -= curve(
                        u, {-43: 0, -1.5: 0, -0.5: 3, -0.25: 4, 0: 0, 25: 0}
                    )
    elif short:
        for j, e in enumerate(sorted(set(row["events"]))):
            w = ramp(f, e - 7, e) - ramp(f, e + 3, e + 9)
            x[:, 4] += 13 * w
            both = len(set(row["events"])) == 1
            for c in [7, 13] if both else [7 + 6 * (j % 2)]:
                x[:, c] += 0.19 * (x[:, c + 2] - x[:, c]) * w
                x[:, c + 1] += 0.19 * (x[:, c + 3] - x[:, c + 1]) * w
                x[:, c + 5] += 4 * w
    return plan, feet, heading


def generate():
    doc, arr = prepare()
    b = profile(doc, arr)
    rows = []
    vertices = {
        k: parts.joint(group["left"])[0]
        for k, group in read(OUT / "parts.json").items()
    }
    stats = {}

    def save(row, q):
        row.update(folder="dual", file=row["clip"] + ".npz")
        path = OUT / row["file"]
        nodes, _ = fk(doc, arr, q)
        floors = {}
        for p, s in HANDS:
            grip = nodes[s + "Hand"] @ q[p + "mount"]
            M = q[p + "rotation"] = grip[:, :3, :3]
            o = q[p + "origin"] = grip[:, :3, 3]
            for key, v in vertices.items():
                h = o[:, 1] + (M[:, 1] @ v.T).min(1)
                if key not in floors or h.min() < floors[key][0]:
                    floors[key] = [round(float(h.min()), 4), s, float(h.argmin() / 4)]
        stats[row["clip"]] = floors
        np.savez(path, **q)
        row.update(source=m.digest(path))
        rows.append(row)
        print(row["clip"], [v[0] for v in floors.values()])

    def solve(row, recipe):
        plan, feet, heading = recipe
        k = row["clip"]
        with patch.multiple(
            rig, OUT=OUT, SPEC={k: ("dual", row["frames"], None)}, plan=lambda _: plan
        ):
            rig.solve(k, footwork=feet, heading=heading)
        return dict(np.load(OUT / (k + ".npz")))

    def select(r, variant):
        if variant:
            k = r["clip"]
            r.update(baseClip=k, clip=k + "_" + variant, variant=variant)
        return r

    src = {r["clip"]: r for r in TEMPLATES if r["family"] == "dual"}
    for k, orig in src.items():
        if k in SEGMENTS:
            continue
        path = BASE / "poses" / (k + ".npz")
        assert m.digest(path) == orig["packed"]
        base = dict(np.load(path))
        for variant in (
            ["", "short", "medium", "dagger"] if k == JUMP else ["", "short"]
        ):
            row = orig.copy()
            row.pop("packed")
            recipe = design(row, variant)
            select(row, variant)
            q = solve(row, recipe)
            if row.get("mode"):
                transplant(q, base, row)
            if k == FULL:
                t = 30 * q["time"]
                u = ((t - 15) / 28).clip(0, 1)
                q["hip"] = recipe[0][0][:, :3].copy()
                q["hip"][:, 1] += 4.905 * (28 / 30) ** 2 * u * (1 - u)
                q["hip"][:, 2] += 0.89 * u
                q["left_mount"] = q["left_mount"] @ np.diag([-1.0, 1.0, -1.0, 1.0])
                for tag, (i, j) in SEGMENTS.items():
                    r = select(src[tag].copy(), variant)
                    r.pop("packed")
                    piece = {
                        b: v.copy()
                        if b.endswith("mount")
                        else v[i * 4 : j * 4 + 1].copy()
                        for b, v in q.items()
                    }
                    piece["time"] = np.arange((j - i) * 4 + 1) / 120
                    save(r, piece)
            save(row, q)

    for mode, label in [("walk", "步行"), ("run", "奔跑")]:
        for short in (False, True):
            c = gait(mode, short)
            legs = solve_legs(c, b)
            n = (len(c["time"]) - 1) // 4
            row = author.config("chr_adv_dual_" + mode, label, n, [], JUMP)
            row.update(family="dual", mode=mode, adventure=True, speed=c["speed"])
            select(row, "short" if short else "")
            q = solve(row, travel(c, short))
            neutral = b["Hips"][:3, :3]
            world = matrix(q["Root"]) @ matrix(q["Hips"])
            q["Spine"] = quat(neutral.T @ world @ matrix(q["Spine"]))
            q["Hips"] = quat(tr(matrix(q["Root"])) @ neutral)
            q["hip"] = c["hip"]
            q.update(legs)
            save(row, q)
    for action, k, n, e, label in [
        ("guard", "chr_def_dual_guard", 40, 0, "雙刃架防"),
        ("block", "chr_def_dual_block", 34, 11, "格擋反震"),
        ("front", "chr_hit_dual_front", 39, 6, "正面受擊"),
    ]:
        row = author.config(k, label, n, [(e, "Right"), (e, "Left")] if e else [], JUMP)
        row.update(family="dual", mode=action, adventure=False)
        save(row, solve(row, defense(action, n)))
    write(OUT / "floor.json", stats)
    write(OUT / "trial.json", rows)


if __name__ == "__main__":
    generate()
