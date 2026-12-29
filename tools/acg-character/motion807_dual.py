"""Author 807 dual motions on the 806 rig. Source events are in 30 Hz ticks.

Reference https://gamewith.jp/mhwilds/461259 (787 dual, muted, 15 Hz).
At 0.20-0.33 s the upper body winds up. The visible sweep at 0.40 s slows
through 0.47-0.60 s. Further blade arcs appear at ~0.73, 1.13 and 1.47 s.
Use alternating impulse, compression and recovery as timing guidance only.
The wheel, spin and defense paths are original interpretations.
"""

from motion803_dual import (
    ART,
    HANDS,
    SEGMENTS,
    SPIN,
    FULL,
    JUMP,
    READY,
    BRACE,
    fk,
    m,
    read,
    write,
    np,
    rig,
    patch,
    rot,
    curve,
    ramp,
    travel,
    defense,
    design,
    profile,
    solve_legs,
    tr,
    matrix,
    quat,
    transplant,
    parts,
)
from motion801_dual import dual, Curve
from motion807_dual_gait import gait

STAGE = ART / "astraArt18/fitting/motion806"
ORIGINAL = ART / "motion803/dual"
OUT = ART / "motion807/dual"
ROWS = {r["clip"]: r for r in read(ORIGINAL / "trial.json")}


def load():
    meta = read(STAGE / "806.json")["inputs"]
    for name, pin in ((m.MODEL, "b1a55f5f"), ("studio.js", "a546dfce")):
        assert meta[name].startswith(pin) and m.digest(STAGE / name) == meta[name]
    _, d, a = m.read(STAGE / m.MODEL)
    assert len(ROWS) == 37 and ROWS.keys() <= {c["name"] for c in d["animations"]}
    rig.fit = read(rig.OUT / "fit.json")
    rig.B, rig.inv, rig.par, rig.core = rig.bind()
    return d, a


def solve(row, recipe):
    plan, feet, heading = recipe
    k = row["file"][:-4]
    spec = {k: ("dual", row["frames"], None)}
    with patch.multiple(rig, OUT=OUT, SPEC=spec, plan=lambda _: plan):
        rig.solve(k, footwork=feet, heading=heading)
    return dict(np.load(OUT / row["file"]))


def cadence(x, f, hits):
    # Start the hips early and let the weapon catch up. A brief loaded
    # follow-through at each hit leaves time for the opposite hand to reload.
    interpolation = Curve(f, x)
    for e in sorted(set(hits)):
        u = f - e
        win = np.abs(u) <= 6
        shift = curve(
            u[win],
            {-6: 0, -3: -0.5, -1: -0.6, 0: 0, 1: -0.79, 2: -1.22, 4: -0.52, 6: 0},
        )
        x[win, 7:] = interpolation(f[win] + shift)[:, 7:]
        x[win, 3:7] = interpolation(f[win] + shift * 0.60)[:, 3:7]


def slashes(row, variant):
    # The last hit of the old horizontal combination was a diagonal chop.
    # Use the same measured horizontal arcs on all three strikes.
    with patch.dict(dual.PAIRS, melee_sweep=("左右橫切連斬", "HHH", [16, 29, 44], 65)):
        plan, _, _ = design(row, variant)
    x, f, lead = plan[:3]
    cadence(x, f, row["events"])
    first, last = row["events"][0], row["events"][-1]
    step = ramp(f, first - 11, first - 1) - ramp(f, last + 9, last + 18)
    press = ramp(f, first - 8, first) - ramp(f, last + 6, last + 17)
    x[:, 0] += lead * 0.038 * press
    x[:, 1] -= 0.098 * press
    x[:, 2] += 0.145 * press
    x[:, 4] += 5 * press
    for e in set(row["events"]):
        x[:, 1] -= 0.023 * (ramp(f, e, e + 2) - ramp(f, e + 3, e + 9))

    def feet(s, ankle, shoe):
        if s == lead:
            ankle[:, 2] += 0.412 * step
            ankle[:, 1] += 0.067 * 4 * step * (1 - step)
            shoe = shoe @ rot("y", -s * 9 * step)
        return ankle, shoe

    return plan, feet, None


def stride(c, short):
    # 787 distributes flexion across several joints. Correct for the loss of
    # pelvis pitch when applying the shared neutral-pelvis leg tracks.
    plan = travel(dict(c, lean=c["lean"] * 1.39), short)[0]
    return plan


def place(q, c, b):
    q.update(solve_legs(c, b))
    neutral = b["Hips"][:3, :3]
    world = matrix(q["Root"]) @ matrix(q["Hips"])
    q["Spine"] = quat(neutral.T @ world @ matrix(q["Spine"]))
    q["Hips"] = quat(tr(matrix(q["Root"])) @ neutral)
    q["hip"] = c["hip"]


def dash(row, variant, b):
    short = variant == "short"
    left = row["clip"].endswith("_l")
    side = "l" if left else "r"
    lead = 1 if left else -1
    row.update(
        label="雙持・衝刺橫切連斬（" + ("左" if left else "右") + "起）",
        events=[32, 45],
        sides=["Left", "Right"] if left else ["Right", "Left"],
    )
    sweep = ROWS["chr_atk_melee_sweep_" + side]
    target = slashes(sweep, variant)[0][0]
    f = np.arange(row["frames"] * 4 + 1) / 4
    c = gait("run", short)
    stride_x = stride(c, short)[0]
    # End the approach on the trailing foot. Keep that foot fixed while the
    # leading foot moves to the same lunge as the standing sweep.
    period = (len(c["time"]) - 1) // 12
    offset = 1 + (0 if lead == -1 else period / 2) - 25
    idx = np.rint(((f + offset) % period) * 4).astype(int)
    approach = stride_x[idx]
    t = (f - 16).clip(0, 35)
    attack = target[np.rint(t * 4).astype(int)]
    # Release into a guard after the second hit, before the third wind-up.
    release = ramp(f, 49, 57)[:, None]
    finish = np.array([*BRACE, *READY, *READY])
    attack = attack * (1 - release) + finish * release
    if left:
        approach[:, 7:] = approach[:, np.r_[13:19, 7:13]]
    w = ramp(f, 18 if short else 17, 28)[:, None]
    x = approach * (1 - w) + attack * w
    x[:, :3] = [0, 0.75, 0]
    plan = (x, f, lead, 0, f * 0, f * 0, f * 0, "dual")
    q = solve(row, (plan, None, None))
    run = 0.727 + (f - 25) * c["speed"] / 30
    hip = c["hip"][idx].copy()
    hip[:, 2] += run
    stance = np.c_[attack[:, 0], attack[:, 1], 0.89 + attack[:, 2]]
    stance[:, 2] += 0.16 * ramp(f, 49, 57)
    sink = ramp(f, 24, 32)[:, None]
    legs = dict(time=f / 30, hip=hip * (1 - sink) + stance * sink, roll=f * 0)
    for s in (-1, 1):
        p = c[str(s)][idx].copy()
        p[:, 2] += run
        advance = s == lead
        settle = ramp(f, 22, 32) if advance else ramp(f, 22, 27)
        recover = ramp(f, 51, 59) if advance else ramp(f, 56, 64)
        state = np.c_[
            s * (0.166 - 0.022 * recover),
            0.145 + 0.064 * 4 * recover * (1 - recover),
            1.05 + (1 if advance else -1) * (0.323 - 0.229 * recover),
        ]
        legs[str(s)] = p * (1 - settle[:, None]) + state * settle[:, None]
        if advance:
            # Carry through the last flight instead of sliding on touchdown.
            # Match incoming position and velocity with a Hermite end stop.
            i = 22 * 4
            u = ((f - 22) / 10).clip(0, 1)
            start = p[i, 2]
            velocity = (p[i + 1, 2] - p[i - 1, 2]) * 2
            legs[str(s)][i:, 2] = (
                start
                + (state[:, 2] - start) * settle
                + 10 * velocity * u * (1 - u) ** 2
            )[i:]
            legs[str(s)][:, 1] += 0.035 * 4 * settle * (1 - settle)
            align = settle
        else:
            # Abduct and turn the trailing shoe while it is still airborne.
            align = ramp(f, 16, 21)
            legs[str(s)][:, 0] = p[:, 0] * (1 - align) + state[:, 0] * align
        legs["foot" + str(s)] = rot("y", s * (6 + 7 * align)) @ rot(
            "x",
            np.degrees(
                np.arctan2(c["foot" + str(s)][idx, 2, 1], c["foot" + str(s)][idx, 1, 1])
            )
            * (1 - settle),
        )
    place(q, legs, b)
    return q


def rotor(row, variant):
    plan, feet, heading = design(row, variant)
    x, f = plan[:2]
    if row["clip"] == FULL:
        # A periodic angular pulse is continuous in angle and rate across the
        # splice. Both weapon axes extend at the strike and gather in between.
        u = np.clip(f - 21, 0, 16)
        a = 2 * np.pi * u / 8
        turn = -(1 - np.cos(a)) * np.sin(a) * (4.5 + 10 * np.sin(a))
        heading = rot("x", turn) @ heading
        pulse = np.sin(a) ** 2
        for c in (7, 13):
            x[:, c + 1] -= 8 * pulse
            x[:, c + 3] += 5 * pulse
            x[:, c + 5] -= 4 * pulse
        x[:, 6] -= 1.7 * pulse
    else:
        # Whip into both quarter-turn contacts, then brake before re-extending.
        turn = curve(
            f,
            {
                0: 0,
                24: 0,
                29: -6,
                31: -8,
                32: 0,
                33: 0,
                36: 0,
                39: -6,
                40: -8,
                41: 0,
                42: -5,
                45: 0,
                67: 0,
            },
        )
        heading = rot("y", turn) @ heading
        gather = curve(
            f, {0: 0, 24: 0, 28: 0.72, 32: 0, 36: 1, 41: 0, 46: 0.7, 50: 0, 67: 0}
        )
        for c in (7, 13):
            x[:, c + 1] -= 10 * gather
            x[:, c + 3] += 5 * gather
            x[:, c + 5] -= 3 * gather
        x[:, 1] -= 0.015 * gather
    q = solve(row, (plan, feet, heading))
    if row["clip"] == FULL:
        q["hip"] = x[:, :3].copy()
        flight = ((f - 15) / 28).clip(0, 1)
        q["hip"][:, 1] += 4.905 * (28 / 30) ** 2 * flight * (1 - flight)
        q["hip"][:, 2] += 0.89 * flight
        q["left_mount"] = q["left_mount"] @ np.diag([-1.0, 1.0, -1.0, 1.0])
    return q


def react(row):
    action = row["mode"]
    recipe = defense(action, row["frames"])
    x, f = recipe[0][:2]
    if action == "guard":
        u = ramp(f, 6, 16) - ramp(f, 23, 34)
        x[:, 1] -= 0.018 * u
        x[:, 4] += 3 * u
        x[:, 7] -= 3 * u
        x[:, 13] += 4 * u
    elif action == "block":
        u = ramp(f, 11, 14) - ramp(f, 15, 23)
        x[:, 1] -= 0.019 * u
        x[:, 2] -= 0.018 * u
        x[:, 3] += 4 * u
        x[:, 6] += 1.6 * u
    else:
        u = ramp(f, 6, 11) - ramp(f, 16, 24)
        x[:, 2] -= 0.018 * u
        x[:, 3] -= 5 * u
        x[:, 4] -= 7 * u
        x[:, 6] -= 2 * u
    return solve(row, recipe)


def generate():
    doc, arr = load()
    b = profile(doc, arr)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "parts.json").write_bytes((ORIGINAL / "parts.json").read_bytes())
    vertices = {
        k: parts.joint(g["left"])[0] for k, g in read(OUT / "parts.json").items()
    }
    rows, floors = [], {}

    def save(row, q):
        k = row["clip"]
        nodes, _ = fk(doc, arr, q)
        stats = floors[k] = {}
        for p, s in HANDS:
            grip = nodes[s + "Hand"] @ q[p + "mount"]
            M = q[p + "rotation"] = grip[:, :3, :3]
            o = q[p + "origin"] = grip[:, :3, 3]
            for head, v in vertices.items():
                h = o[:, 1] + (M[:, 1] @ v.T).min(1)
                if head not in stats or h.min() < stats[head][0]:
                    stats[head] = [round(float(h.min()), 5), s, float(h.argmin() / 4)]
        path = OUT / row["file"]
        np.savez(path, **q)
        row.update(source=m.digest(path))
        rows.append(row)

    for name, template in ROWS.items():
        k = template.get("baseClip", name)
        if k in SEGMENTS:
            continue
        variant = template.get("variant", "")
        row = dict(template, clip=k)
        mode = row.get("mode")
        if row.get("adventure"):
            c = gait(mode, variant == "short")
            row.update(frames=(len(c["time"]) - 1) // 4, speed=c["speed"])
            q = solve(row, (stride(c, variant == "short"), None, None))
            place(q, c, b)
        elif mode in ("guard", "block", "front"):
            q = react(row)
        elif mode == "run":
            q = dash(row, variant, b)
        elif k in (FULL, SPIN):
            q = rotor(row, variant)
            if k == FULL:
                for clip, (a, end) in SEGMENTS.items():
                    piece = {
                        n: v.copy()
                        if n.endswith("mount")
                        else v[4 * a : 4 * end + 1].copy()
                        for n, v in q.items()
                    }
                    piece["time"] = np.arange(4 * (end - a) + 1) / 120
                    save(ROWS[clip + name[len(k) :]].copy(), piece)
        elif mode in ("jump", "roll"):
            recipe = design(row, variant)
            x, f = recipe[0][:2]
            # Preserve the 806 jump and roll knees, travel and event pose.
            # Add shoulder loading on approach and let the trunk settle later.
            e = row["event"]
            w = ramp(f, e - 11, e - 6) - ramp(f, e - 5, e - 1)
            x[:, 4] -= 4 * w
            for col in (7, 13):
                x[:, col + 1] += 6 * w
                x[:, col + 3] += 4 * w
            q = solve(row, recipe)
            source = ORIGINAL / row["file"]
            assert m.digest(source) == template["source"]
            transplant(q, dict(np.load(source)), row)
            row["label"] = "雙持・跳躍縱劈" if k == JUMP else "雙持・前翻縱劈"
        else:
            q = solve(row, slashes(row, variant))
        row.update(clip=name)
        save(row, q)
    assert len(rows) == len(ROWS)
    write(OUT / "floor.json", floors)
    write(OUT / "trial.json", rows)


if __name__ == "__main__":
    generate()
