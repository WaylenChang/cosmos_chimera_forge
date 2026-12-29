"""Amemori 807 one-handed cuts, moving guards and braced reactions on the 806 rig.

Visual timing cues only, oblique camera and partial occlusion.
https://gamewith.jp/mhwilds/461258 sliding cut 0.19–0.48 s load, 0.52–0.64 hit,
0.68–0.83 carry. Guard 0.8–1.2 s catch and recoil.
https://gamewith.jp/zelda-totk/article/show/408810#1-6 spin 3.15–3.35 s load,
3.50–3.70 flash and arrest, 3.75–4.05 continuation. Other cuts are analogies.
"""

import json
import tempfile
from pathlib import Path
from unittest.mock import patch

import motion803_shield as prev
from motion803_shield import attack as original_attack, defense as original_defense
from motion803_shield import ART, old, rig, read, write, digest, phase, fk, np
from motion807_dual_gait import gait
from motion794_stage import group

SRC = ART / "astraArt18/fitting/motion806"
OUT = ART / "motion807/shield"


def load():
    hashes = read(SRC / "806.json")["inputs"]
    for name, pin in [("studio.js", "a546dfce"), ("amemori_sumiha.glb", "b1a55f5f")]:
        assert hashes[name].startswith(pin) and digest(SRC / name) == hashes[name]
    return rig.read(SRC / "amemori_sumiha.glb")[1:]


def catalogue():
    items = list(prev.catalogue())
    covered = {r["clip"] for r in items if "variant" not in r}
    items.extend(r for r in old.catalogue(False) if r["clip"] not in covered)
    return items


def defend(row):
    t, x, support = original_defense(row)
    e, n = row["event"], row["frames"]
    if row["mode"] == "front":
        # The unguarded upper body recoils before the centre of mass.
        strike = phase(t, e, e + 2) - phase(t, e + 2, e + 8)
        buckle = phase(t, e + 3, e + 10) - phase(t, e + 14, e + 28)
        x[:, 4] -= 7 * strike
        x[:, 5] -= 9 * strike
        x[:, 1] -= 0.044 * buckle
        x[:, 2] -= 0.032 * buckle
        x[:, 8] += 7 * strike
        x[:, 15] += 6 * strike
    else:
        brace = phase(t, 0, 9) - phase(t, n - 11, n)
        x[:, 1] -= 0.033 * brace
        x[:, 2] += 0.018 * brace
        x[:, 5] += 4 * brace
        if e:
            # Present the plate, catch, absorb through the knee and reset the wrist.
            impulse = phase(t, e, e + 2) - phase(t, e + 3, e + 7)
            load = phase(t, e + 1, e + 5) - phase(t, e + 5, e + 13)
            x[:, 1] -= 0.029 * load
            x[:, 2] -= 0.021 * load
            x[:, 5] -= 4 * impulse
            if row["shield"]:
                x[:, 7] += 8 * impulse
                x[:, 10] += 4 * impulse
            else:
                x[:, 14] -= 7 * impulse
                x[:, 17] += 5 * impulse
    # Preserve a split stance throughout the guard. The feet do not skate on recoil.
    for s in (1, -1):
        support[s][:, 2] = s * 0.159
    return t, x, support


def lunge(t, x, support, e, n):
    # The brace foot lands first. Transfer to the front boot and reverse the order
    # for recovery. Keep both soles planted through the stop and first follow-through.
    rear = phase(t, 0, e - 10) - phase(t, n - 8, n)
    lead = phase(t, e - 10, e - 1) - phase(t, e + 8, n - 8)
    for s, w, z in ((1, lead, 0.298), (-1, rear, -0.102)):
        support[s][:, 1] = 0.1448 + (0.089 if s > 0 else 0.047) * 4 * w * (1 - w)
        support[s][:, 2] = s * 0.091 + z * w
    brace = phase(t, 0, e - 9) - phase(t, n - 10, n)
    drop = phase(t, e - 7, e) - phase(t, e + 5, n - 9)
    x[:, 1] -= 0.058 * brace + 0.065 * drop
    x[:, 2] += 0.061 * drop
    x[:, 0] += 0.014 * drop
    x[:, 5] += 6 * drop


def cut(row, short):
    t, x, support = original_attack(row, short)
    e, n = row["event"], row["frames"]
    mode = row.get("mode")
    if row["clip"].endswith("_spin"):
        # The extended arc rises out of compression, then contracts on the way
        # back toward guard. Keep the four-tick stop of the charged attack.
        end = e + (
            19 if row["held"] == "axe" else 15 if row["held"] == "dagger" else 17
        )
        pulse = phase(t, e + 4, end - 5) - phase(t, end - 5, end + 4)
        x[:, 1] -= 0.036 * pulse
        x[:, 5] += 5 * pulse
        x[:, 15] -= 5 * pulse
        x[:, 17] += 6 * pulse
        x[:, 19] -= 9 * pulse
        return t, x, support

    if mode:
        # Use the same weapon-specific shoulder, elbow and wrist sequence for
        # sweep -> dash and overhead -> roll or jump. Only the jump extends farther
        # down during the final snap, so short heads can still reach the ground.
        base = row["clip"].rsplit("_", 1)[0] + ("_sweep" if mode == "run" else "_front")
        ground = dict(row, clip=base)
        del ground["mode"]
        ref = original_attack(ground, short)[1]
        w = phase(t, e - 10, e - 6) - phase(t, e + 6, e + 14)
        if mode == "jump":
            w = phase(t, e - 11, e - 7) - phase(t, e - 6, e - 2)
        x[:, 14:] += (ref[:, 14:] - x[:, 14:]) * w[:, None]
        if mode == "run":
            lean = 38 if short else 22
            x[:, 5] += (lean - x[:, 5]) * (1 - phase(t, e - 12, e - 4))
    else:
        lunge(t, x, support, e, n)

    # Delay the hand behind the turning hips. The last two frames close a wider
    # arc at the same event time, without changing the clock of the landing.
    u = np.clip((t - (e - 7)) / 7, 0, 1)
    sample = t - (2.1 if short else 2.5) * u * u * (1 - u)
    for j in range(14, 21):
        x[:, j] = np.interp(sample, t, x[:, j])
    return t, x, support


def approach(q, row, run, b):
    """Plant the rear foot out of a full-speed stride, then load the front boot."""
    from motion797_travel import solve_legs, rot, matrix, quat, tr

    t = q["time"] * 30
    short = row.get("variant") == "short" or row["held"] == "dagger"
    c = gait("run", short)
    period = (len(c["time"]) - 1) // 12
    index = np.rint(4 * ((1 + period / 2 + t - 25) % period)).astype(int)
    assert row["event"] == 32 and np.allclose(c["time"], run["time"])
    stride = c["hip"][index].copy()
    travel = 0.727 + (t - 25) * c["speed"] / 30
    stride[:, 2] += travel
    stop = phase(t, 24, 31)[:, None]
    hip = stride * (1 - stop) + q["hip"] * stop
    # Lower into the last plant before the abducted leg reaches full extension.
    hip[:, 1] -= 0.024 * (phase(t, 18, 20.5) - phase(t, 21, 23.5))
    support = dict(time=q["time"], roll=0 * t, hip=hip)
    for s in (1, -1):
        p = c[str(s)][index].copy()
        p[:, 2] += travel
        angles = c["foot" + str(s)][index]
        pitch = np.degrees(np.arctan2(angles[:, 2, 1], angles[:, 1, 1]))
        align = phase(t, 22, 32) if s == 1 else phase(t, 16, 21)
        land = phase(t, 22, 32) if s == 1 else phase(t, 21, 25)
        p[:, 0] += (s * 0.176 - p[:, 0]) * align
        p[:, 1] += (0.145 - p[:, 1]) * land
        if s == 1:
            # End the last flight with a zero-speed touchdown.
            u = ((t - 22) / 10).clip(0, 1)
            v = (p[89, 2] - p[87, 2]) * 2
            p[88:, 2] = (
                p[88, 2] + (1.373 - p[88, 2]) * land + 10 * v * u * (1 - u) ** 2
            )[88:]
            p[:, 1] += 0.106 * 4 * land * (1 - land)
        else:
            p[:, 2] += (0.727 - p[:, 2]) * land
        support[str(s)] = p
        support["foot" + str(s)] = rot("y", s * (6 + 6 * align)) @ rot(
            "x", pitch * (1 - land)
        )
    legs = solve_legs(support, b)
    neutral = b["Hips"][:3, :3]
    world = matrix(q["Root"]) @ matrix(q["Hips"])
    legs["Spine"] = quat(neutral.T @ world @ matrix(q["Spine"]))
    legs["Hips"] = quat(tr(matrix(q["Root"])) @ neutral)
    legs["hip"] = hip
    old.blend(q, legs, 1 - phase(t, 30, 32))
    swing = {k: v[index] for k, v in run.items() if k[0].isupper() and k not in legs}
    swing["Spine"] = run["Spine"][index]
    old.blend(q, swing, 1 - phase(t, 12, 21))


def parts(js):
    heads = {
        name: {name: old.hull(group(js, tag)[2]["parts"][name])}
        for name, tag in (("sword", 548), ("axe", 530), ("dagger", 605))
    }
    swap = json.JSONDecoder().raw_decode(js.split("shield794=", 1)[1])[0]
    for variant, name in (
        ("short", "dagger"),
        ("medium", "axe"),
        ("hammer", "hammer"),
        ("wand", "wand"),
    ):
        heads[variant] = {name: old.hull(swap[name])}
    return heads


def audit(d, a, q, row, heads):
    m = prev.check(d, a, q, row, heads)
    k = row["clip"]
    if not k.startswith("chr_atk_"):
        return m
    nodes, _ = fk(d, a, q)
    e = 4 * row["event"]
    base = row.get("baseClip", k)
    tool = next(iter(heads[row.get("variant", row["held"])].values()))
    tip = tool[np.argmax(tool[:, 1])]
    end = q["rotation"] @ tip + q["origin"]
    v = np.diff(end[::4], axis=0) * 30
    speed = old.norm(v)
    window = speed[e // 4 - 7 : e // 4 + 3]
    m["tipSpeed"] = window.tolist()
    m["vector"] = v[e // 4 - 1].tolist()
    assert window[-3:].max() < 1e-5
    if base.endswith("_spin"):
        m["radius"] = old.norm((end - q["hip"])[:, [0, 2]])[e : e + 72 : 4].tolist()
        return m
    if base.endswith("_dash"):
        m["entrySpeed"] = float((q["hip"][60, 2] - q["hip"][0, 2]) * 2)
        m["rearTravel"] = float(np.ptp(nodes["RightFoot"][88:129, 2, 3]))
        expected = gait(
            "run", row.get("variant") == "short" or row["held"] == "dagger"
        )["speed"]
        assert abs(m["entrySpeed"] - expected) < 1e-5 and m["rearTravel"] < 0.005, m
    side, height, forward = m["vector"]
    if base.endswith(("_sweep", "_dash")):
        assert side > 2 * abs(height), (k, m["vector"])
    else:
        assert -height > max(abs(side), abs(forward)), (k, m["vector"])
    ankle = [nodes[s + "Foot"][e, :3, 3] for s in ("Left", "Right")]
    knee = nodes["LeftLowerLeg"][e, :3, 3]
    hip = nodes["LeftUpperLeg"][e, :3, 3]
    angle = np.degrees(
        np.arccos(np.clip(old.unit(knee - hip) @ old.unit(ankle[0] - knee), -1, 1))
    )
    m.update(
        leadFlex=float(angle),
        plant=float(ankle[0][2] - ankle[1][2]),
        hip=float(q["hip"][e, 1]),
    )
    assert m["leadFlex"] > 55 and m["plant"] > 0.45 and m["hip"] < 0.68, (k, m)
    assert window[-4] > window[:3].mean() * 1.5, (k, window)
    return m


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    d, a = load()
    b = rig.profile(d, a)
    js = (SRC / "studio.js").read_text("utf8")
    menu = json.JSONDecoder().raw_decode(js.split("const combat794=", 1)[1])[0]
    heads = parts(js)
    rows = catalogue()
    checks, runners = {}, {}
    with (
        tempfile.TemporaryDirectory(dir=OUT) as tmp,
        patch.multiple(prev, gait=gait, attack=cut, defense=defend),
    ):
        for row in sorted(rows, key=lambda r: not r["adventure"]):
            q, extra = prev.solve(d, a, b, row, Path(tmp))
            k = row["clip"]
            assert all(
                row.get(key) == menu[k].get(key)
                for key in ("camera", "baseClip", "variant")
            )
            row.update(template=k)
            if row.get("mode") == "run":
                if row["adventure"]:
                    runners[k] = q
                else:
                    run = k.replace("_atk_", "_adv_").replace("_dash", "_run")
                    approach(q, row, runners[run], b)
            if k == "chr_atk_axe_1h_roll":
                old.clear_pommel(q, d, a)
            m = audit(d, a, q, row, heads)
            path = OUT / row["file"]
            np.savez(path, **q)
            row["source"] = digest(path)
            checks[k] = dict(m, **extra, source=row["source"])
            print(k, round(m["step"], 2), np.round(m.get("vector", []), 1), flush=True)
    expected = {
        k
        for k, r in menu.items()
        if r["family"] == "shield"
        and not (k.startswith("chr_adv_") and k.endswith(("_jump", "_roll")))
    }
    assert len(rows) == len(checks) == 66 and set(checks) == expected
    write(OUT / "checks.json", checks)
    write(OUT / "trial.json", rows)


if __name__ == "__main__":
    main()
