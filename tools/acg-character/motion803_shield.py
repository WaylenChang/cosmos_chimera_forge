"""Author Amemori 803 sword, shield, axe and short-head tracks at 120 Hz."""

import contextlib
import io
import json
import tempfile
from pathlib import Path
from unittest.mock import patch

import motion801_shield as old
from motion801_shield import (
    ART,
    rig,
    spin,
    R,
    Curve,
    fk,
    phase,
    digest,
    continuous,
    rot,
    mv,
    read,
    write,
)
from motion801_plant import plant
from motion797_travel import solve_legs
from motion803_dual_gait import gait
import numpy as np

SRC = ART / "astraArt18/fitting/motion802"
OUT = ART / "motion803/shield"


def load():
    meta = read(SRC / "802.json")["inputs"]
    for name, pin in [("studio.js", "d02e1056"), ("amemori_sumiha.glb", "b5c0cbb4")]:
        assert meta[name].startswith(pin) and digest(SRC / name) == meta[name]
    return rig.read(SRC / "amemori_sumiha.glb")[1:]


def catalogue():
    for fam, (label, held, cam, _) in old.FAMILIES.items():
        stem = "chr_atk_" + fam + "_"
        base = dict(
            family="shield",
            held=held,
            shield=fam in ("sword_shield_guard", "axe_1h"),
            template=stem + "front",
            camera=cam,
            folder="shield",
        )
        for kind, mode, name, n, e in [
            ("adv", "walk", "持武走路", 72, 0),
            ("adv", "run", "持武奔跑", 66, 0),
            ("def", "guard", "架勢防禦", 54, 0),
            ("def", "block", "格擋反震", 42, 14),
            ("hit", "front", "正面受擊", 46, 9),
        ]:
            key = f"chr_{kind}_{fam}_{mode}"
            row = dict(
                base,
                clip=key,
                label=label + "・" + name,
                frames=n,
                mode=mode,
                adventure=kind == "adv",
                event=e,
                events=[e] if e else [],
            )
            yield row
            if held == "sword" and kind == "adv":
                yield dict(row, variant="short")
        for row in old.catalogue(False):
            if not row["clip"].startswith(stem):
                continue
            if row["clip"].endswith(("jump", "spin")) or held == "dagger":
                yield row
            if held == "sword":
                yield dict(row, variant="short")
                if row["clip"].endswith("jump"):
                    yield dict(row, variant="medium")
                    yield dict(row, variant="hammer")
                    yield dict(row, variant="wand")


def setup(row):
    key = row["clip"]
    variant = row.get("variant")
    if variant:
        row.update(baseClip=key, clip=key + "_" + variant)
    row["file"] = row["clip"] + ".npz"
    if row.get("mode") == "roll":
        row["direction"] = "forward"
    return row["held"] == "dagger" or variant in ("short", "wand")


def supported(t, x):
    return (
        t,
        x,
        {s: np.tile([s * 0.152, 0.1448, s * 0.091], (len(t), 1)) for s in (1, -1)},
    )


def stride(row, short, b):
    c = gait(row["mode"], short=short)
    legs = solve_legs(c, b)
    t = c["time"] * 30
    row.update(frames=round(t[-1]), speed=c["speed"])
    drive = -np.sin(c["phase"] - 0.19)
    run = row["mode"] == "run"
    swing = drive * (1 if run else 0.63)
    x = np.tile([0.0, 0.755, 0.0, 0.0, 0.0, 0.0, 0.0, *([0.0] * 14)], (len(t), 1))
    x[:, 4] = (-5 if row["shield"] else 0) + (12 if short else 7) * swing
    x[:, 5] = c["lean"]
    x[:, 6] = 2.2 * np.cos(c["phase"])
    # Both hands move opposite the corresponding boot. Keep long blades outboard.
    if short:
        x[:, 14:] = [-68, -49, -31, 1, 12, 32, 0] + swing[:, None] * [
            42,
            22,
            26,
            21,
            -7,
            -10,
            0,
        ]
    else:
        x[:, 14:] = [
            -66,
            -52,
            -33,
            -4,
            13,
            26,
            10 if row["held"] == "axe" else 0,
        ] + swing[:, None] * [24, 12, 17, 12, -7, -7, 0]
    if row["shield"]:
        x[:, 7:14] = [58, -50, -5, 3, -10, 5, 12] - swing[:, None] * [
            15,
            8,
            -7,
            8,
            -3,
            2,
            5,
        ]
    else:
        x[:, 7:14] = [64, -50, 21, 6, -10, 5, 7] - swing[:, None] * [
            39 if short else 28,
            18,
            21,
            24,
            -2,
            2,
            6,
        ]
    return supported(t, x), c, legs


def defense(row):
    plate = row["shield"]
    dev = 11 if row["held"] == "axe" else 0
    short = row["held"] == "dagger"
    rest = [-37, -62, -4, 7, 13, 23, dev]
    relaxed = [54, -47, -10, 6, -8, 4, 16] if plate else [65, -56, 3, -18, -5, 2, 3]
    ready = [0, 0.783, 0, -9, -16, 9, -1, *relaxed, *rest]
    # A loaded shield faces forward. Without it, lead with the blade and raise the free hand.
    front = [33, -33, -25, 10, -5, 4, 24] if plate else [55, -33, -16, 38, -12, 2, 9]
    blade = (
        [-71, -54, -21, 23, 24, 14, dev]
        if plate
        else [-36, -32, 16, 17, 38 if short else 48, 12, dev]
    )
    guard = [
        0.016,
        0.733,
        0.037,
        -12 if plate else 8,
        -21 if plate else 16,
        17,
        -2,
        *front,
        *blade,
    ]
    e = row["event"]
    n = row["frames"]
    if row["mode"] == "guard":
        keys = {
            0: ready,
            10: guard,
            26: [0.013, 0.725, 0.034, *guard[3:]],
            43: guard,
            n: ready,
        }
    elif row["mode"] == "block":
        shock = [
            -0.009,
            0.70,
            -0.032,
            -16 if plate else 3,
            -29 if plate else 7,
            7,
            4,
            *(
                [53, -38, -37, 19, -7, 6, 28]
                if plate
                else [68, -30, -12, 34, -8, 6, 10]
            ),
            *(
                [-85, -45, -31, 20, 27, 14, dev]
                if plate
                else [-58, -37, 9, 27, 42, 8, dev]
            ),
        ]
        keys = {
            0: ready,
            e - 5: guard,
            e: guard,
            e + 3: shock,
            e + 5: shock,
            e + 14: guard,
            n: ready,
        }
    else:
        shock = [
            -0.024,
            0.745,
            -0.085,
            -14,
            -31,
            -13,
            9,
            *([87, -38, 6, 4, -11, 5, 12] if plate else [103, -26, 40, 3, -11, 2, 0]),
            -94,
            -42,
            -43,
            -4,
            26,
            32,
            dev,
        ]
        slump = [
            -0.019,
            0.681,
            -0.056,
            -9,
            -20,
            24,
            6,
            *relaxed,
            -68,
            -64,
            -25,
            -16,
            16,
            31,
            dev,
        ]
        keys = {
            0: ready,
            e: ready,
            e + 4: shock,
            e + 6: shock,
            e + 15: slump,
            e + 22: [0, 0.709, -0.02, *slump[3:]],
            n: ready,
        }
    t = np.arange(4 * n + 1) / 4
    x = Curve(list(keys), list(keys.values()))(t)
    return supported(t, x)


def attack(row, short):
    t, x, support = old.plan(row, None, None)
    e = row["event"]
    mode = row.get("mode")
    if row["clip"].endswith("spin"):
        c = row["charge"]
        # Settle visibly into the wound-up pose before lifting the trailing boot.
        w = phase(t, 9, c - 5) - phase(t, c, c + 4)
        x[:, 1] -= 0.021 * w
        x[:, 4] -= 10 * w
        x[:, 5] += (12 if short else 6) * w
        if short:
            x[:, 5] += 10 * (phase(t, c, c + 5) - phase(t, e + 13, e + 21))
        return t, x, support
    strength = phase(t, e - 7, e) - phase(t, e + 3, e + 13)
    if short:
        preload = phase(t, e - 15, e - 8) - phase(t, e - 6, e - 1)
        x[:, 4] -= 6 * preload
        x[:, 5] += 8 * preload
        x[:, 7] += 12 * strength
        x[:, 8] += 10 * strength
        x[:, 9] += 18 * strength
        if mode != "jump":
            sweep = row["clip"].endswith(("sweep", "dash"))
            x[:, 5] += (17 if sweep else 25) * strength
            x[:, 1] -= 0.034 * strength
            x[:, 2] += 0.042 * strength
            x[:, 14] += (6 if sweep else 5) * strength
            x[:, 15] += (5 if sweep else -5) * strength
            x[:, 16] -= (6 if sweep else 3) * strength
            x[:, 17] -= (2 if sweep else 14) * strength
            if mode == "run":
                x[:, 5] += 17 * (1 - phase(t, e - 12, e - 3))
    if mode == "jump":
        # Aim the shorter working end lower by folding through the trunk and extending the elbow.
        kind = row.get("variant", row["held"])
        pitch, up, lo = {
            "sword": (29, -67, -49),
            "axe": (29, -69, -52),
            "medium": (37, -68, -51),
            "hammer": (42, -69, -55),
            "short": (72, -78, -68),
            "dagger": (77, -78, -69),
            "wand": (80, -78, -69),
        }[kind]
        for j, target in [(5, pitch), (15, up), (17, lo)]:
            x[:, j] += (target - x[4 * e, j]) * strength
        if short and kind != "dagger":
            # Keep the shoulder low as the back knee compresses, preserving reachable wrist IK.
            x[:, 5] += 16 * (phase(t, e + 3, e + 6) - phase(t, e + 6, e + 11))
    return t, x, support


def turn(q, d, a, row):
    f = q["time"] * 30
    c, e, n = row["charge"], row["event"], row["frames"]
    at = 4 * e
    pos = q["origin"][at] + q["rotation"][at] @ old.mark(row["held"])
    angle = -np.degrees(np.arctan2(pos[0], pos[2]))
    end = e + (19 if row["held"] == "axe" else 15 if row["held"] == "dagger" else 17)
    # Contact arrests the blade for four ticks. The 180-270 degree sector takes only two.
    h = angle * np.clip((f - c) / (e - c), 0, 1) ** 1.85
    center = e + round(0.64 * (end - e))
    h += Curve(
        [e + 4, center - 1, center + 1, end, end + 6],
        [0, 180 - angle, 270 - angle, 348 - angle, 360 - angle],
    )(f.clip(e + 4, end + 6))
    y = rot("y", h)
    q["hip"] = mv(y, q["hip"])
    q["Hips"] = continuous(
        R.from_matrix(y @ R.from_quat(q["Hips"]).as_matrix()).as_quat()
    )
    old.blend(
        q, spin.idle(d, a, row["idle"]), 1 - phase(f, 0, 10) + phase(f, n - 10, n)
    )
    spin.replant(q, d, a, dict(row, event=end - 4), h)
    return dict(quarterTicks=[center - 1, center + 1], angleAtContact=angle)


def solve(d, a, b, row, tmp):
    short = setup(row)
    k = row.get("baseClip", row["clip"])
    base = dict(row, clip=k, file=k + ".npz")
    turning = k.endswith("_spin")
    if row["adventure"]:
        posed, c, legs = stride(row, short, b)
    elif k.startswith("chr_atk_"):
        posed = attack(base, short)
    else:
        posed = defense(row)
    with (
        patch.multiple(rig, OUT=tmp, plan=lambda *_: posed),
        contextlib.redirect_stdout(io.StringIO()),
    ):
        rig.solve(
            d,
            a,
            dict(base, event=row["charge"] + 2 if turning else row["event"] or 5),
            None,
            None,
        )
    with np.load(tmp / base["file"]) as raw:
        q = dict(raw)
    extra = {}
    if row["adventure"]:
        hips = np.broadcast_to(b["Hips"][:3, :3], (len(q["time"]), 3, 3))
        q["Spine"] = continuous(
            (
                R.from_matrix(hips.copy()).inv()
                * R.from_quat(q["Hips"])
                * R.from_quat(q["Spine"])
            ).as_quat()
        )
        q.update(
            legs, hip=c["hip"], Hips=continuous(R.from_matrix(hips.copy()).as_quat())
        )
    elif turning:
        extra = turn(q, d, a, row)
    elif k.startswith("chr_atk_") and row.get("mode"):
        old.carry(q, base)
        old.arrest(q, d, a, base)
        plant(q, row["mode"], b)
    return q, extra


def check(d, a, q, row, heads):
    nodes, D = fk(d, a, q)
    for side, p in [("Right", ""), ("Left", "left_")]:
        world = nodes[side + "Hand"] @ q[p + "mount"]
        q[p + "rotation"] = world[:, :3, :3]
        q[p + "origin"] = world[:, :3, 3]
    kind = row.get("variant", row["held"])
    low = {
        name: ((q["rotation"][:, 1] @ v.T).min(1) + q["origin"][:, 1])
        for name, v in heads[kind].items()
    }
    if row["shield"]:
        low["plate"] = (q["left_rotation"][:, 1] @ old.vertices("shield").T).min(1) + q[
            "left_origin"
        ][:, 1]
    e = row["event"] * 4
    jumps = {
        k: np.degrees(
            (R.from_quat(v[1:]) * R.from_quat(v[:-1]).inv()).magnitude()
        ).max()
        for k, v in q.items()
        if k[0].isupper()
    }
    peak = max(jumps, key=jumps.get)
    y = D["UpperChest"]
    lean = np.degrees(np.arctan2(y[:, 2, 1], y[:, 1, 1]))
    m = dict(
        floor={k: float(v.min()) for k, v in low.items()},
        at={k: float(v[e]) for k, v in low.items()},
        step=float(jumps[peak]),
        bone=peak,
        lean=[float(lean.min()), float(lean.max())],
    )
    assert min(m["floor"].values()) > 0 and m["step"] < 15, (row["clip"], m)
    if row["adventure"]:
        assert min(lean) > 4
        assert all(abs(abs(q[k][0] @ q[k][-1]) - 1) < 1e-6 for k in jumps)
    if row["clip"].startswith("chr_atk_"):
        if row.get("mode") == "jump":
            assert 0.005 < min(m["at"].values()) < 0.035, (row["clip"], m["at"])
        if "_charged_spin" in row["clip"]:
            # Read the rotation back from the actual torso, ignoring the preparatory yaw.
            turn = np.degrees(np.unwrap(np.arctan2(y[:, 0, 2], y[:, 2, 2])))
            angle = np.diff(turn[::4])
            m["peakDegreesPerTick"] = float(angle.max())
            assert angle.max() > 42 and abs(turn[-1] - turn[0] - 360) < 0.01
            assert abs(q["origin"][e : e + 17] - q["origin"][e]).max() < 1e-6
        tip = q["origin"] + q["rotation"] @ old.mark(
            "dagger" if kind in ("short", "wand") else row["held"]
        )
        speed = old.norm(np.diff(tip[::4], axis=0)) * 30
        m["velocity"] = speed[e // 4 - 5 : e // 4 + 3].tolist()
        assert max(m["velocity"][-3:]) < 1e-5
    return m


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    d, a = load()
    b = rig.profile(d, a)
    js = (SRC / "studio.js").read_text("utf8")
    parts = json.JSONDecoder().raw_decode(js.split("shield794=", 1)[1])[0]
    heads = {n: {n: old.vertices(n)} for n in ("axe", "sword", "dagger")}
    for kind, names in [
        ("short", ["dagger"]),
        ("wand", ["wand"]),
        ("medium", ["axe"]),
        ("hammer", ["hammer"]),
    ]:
        heads[kind] = {name: old.hull(parts[name]) for name in names}
    rows = list(catalogue())
    checks = {}
    with tempfile.TemporaryDirectory(dir=OUT) as tmp:
        for row in rows:
            q, extra = solve(d, a, b, row, Path(tmp))
            r = check(d, a, q, row, heads)
            k = row["clip"]
            print(
                k,
                {j: round(v, 3) for j, v in r["floor"].items()},
                r["bone"],
                round(r["step"], 2),
                flush=True,
            )
            path = OUT / row["file"]
            np.savez(path, **q)
            row["source"] = digest(path)
            checks[k] = dict(r, **extra, source=row["source"])
    assert len(checks) == len(rows) == 54
    write(OUT / "checks.json", checks)
    write(OUT / "trial.json", rows)


if __name__ == "__main__":
    main()
