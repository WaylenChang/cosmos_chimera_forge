"""One-hand actions on 800. +Z forward, +X actor left. Author at 120 Hz, events at 30 Hz."""

# ruff: noqa: E402 -- local study solvers are separate from the shared viewer.
import contextlib
import io
import tempfile
import os
from pathlib import Path
import sys
from unittest.mock import patch

os.environ["OPENBLAS_NUM_THREADS"] = "1"
ART = Path(__file__).resolve().parents[2] / "Art/_incoming"
ROOT = ART / "motion801"
OUT = ROOT / "shield"
BASE = ROOT / "base"
SRC = ROOT / "control"
sys.path.insert(0, str(ART / "motion797/shield"))
import spin
from spin import rig, rot, mv, norm, dot, phase, digest, fk, unit, continuous, Curve, R
import numpy as np
from motion794_stage import read, write
from motion797_floor import hull, kit

FAMILIES = {
    "sword_shield_guard": ("劍盾", "sword", 560, 587),
    "sword_1h": ("單手劍", "sword", 548, 548),
    "axe_1h": ("斧盾", "axe", 542, 530),
    "dagger_wand_1h": ("短刃", "dagger", 605, 605),
}


def load():
    for name, stamp in [
        (
            "studio.js",
            "ad33d7cac2bf0b27afd40db4cb245fc7ed416ef0f60bb7120d8fc0efa7a0ffc1",
        ),
        (
            "amemori_sumiha.glb",
            "9814074e9355dfa51a74e971cf452f0bd07b704ade5a703873b935ed7a97cadd",
        ),
    ]:
        assert digest(SRC / name) == stamp
    return rig.read(SRC / "amemori_sumiha.glb")[1:]


def catalogue(ground):
    mobile = {} if ground else {p["clip"]: p for p in read(BASE / "trial.json")}
    for fam, (title, held, front, sweep) in FAMILIES.items():
        stem = "chr_atk_" + fam + "_"
        idle = "chr_wpn_" + ("sword_1h" if fam.startswith("sword") else fam) + "_idle"
        shield = fam not in ("dagger_wand_1h", "sword_1h")
        base = dict(
            family="shield",
            held=held,
            shield=shield,
            idle=idle,
            folder="shield",
            adventure=False,
        )
        axe = held == "axe"
        dagger = held == "dagger"
        for verb, label in [
            ("front", "直劈"),
            ("sweep", "橫掃"),
            ("charged_spin", "蓄力迴旋斬"),
        ]:
            key = stem + verb
            c = 38 if axe else 25 if dagger else 34 if shield else 30
            n, e = (45, 19) if axe else (37, 15) if dagger else (40, 17)
            if verb == "charged_spin":
                e = c + (10 if axe else 8 if dagger else 9)
                n = e + (46 if axe else 41 if dagger else 44)
            row = dict(
                base,
                clip=key,
                template=stem + "dash" if fam == "sword_1h" else key,
                camera=front if verb == "front" else sweep,
                event=e,
                events=[e],
                frames=n,
                charge=c,
                label=title + "・" + label,
                file=key + ".npz",
            )
            yield row
        if ground:
            continue
        for verb, label, event in [
            ("dash", "衝刺橫掃", 32),
            ("jump", "跳躍下劈", 43),
            ("roll", "前滾直劈", 46),
        ]:
            k = stem + verb
            p = mobile[k]
            assert p["event"] == event
            yield dict(
                base,
                clip=k,
                template=k,
                camera=front,
                mode=p["mode"],
                frames=p["frames"],
                event=event,
                events=[event],
                label=title + "・" + label,
                file=k + ".npz",
                carrier=p["source"],
            )


def plan(row, z, m):
    k, n, e = row["clip"], row["frames"], row["event"]
    f = np.arange(n * 4 + 1) / 4
    deflect = 11 if row["held"] == "axe" else 0

    # Upper-arm and forearm bearings and elevations, axial roll, wrist flex, lateral deviation.
    def arm(u, el, a, alt, r, p, d=0):
        return [u, el, a, alt, r, p, d + deflect]

    rest = arm(-37, -62, -4, 7, 13, 23)
    guard = [54, -47, -10, 6, -8, 4, 16]
    load = [39, -39, -20, 8, -10, 4, 19]
    away = [100, -37, 25, 2, -10, 3, 6]
    clear = [116, -31, 43, 1, -11, 1, -5]
    if not row["shield"]:
        guard = [65, -56, 3, -18, -5, 2, 3]
        load = [57, -45, -7, 4, -12, 3, 12]
        away = [87, -48, 23, -8, -13, 3, 3]
        clear = [109, -49, 44, -23, -16, 1, -6]
    ready = [0, 0.783, 0, -9, -16, 9, -1, *guard, *rest]
    if k.endswith("_spin"):
        c = row["charge"]
        # Keep the blade and upper arm radial during the turn. The elbow stays just unlocked.
        radial = arm(-88, -4, -80, 1, 89, 80, 1)
        counter = (
            [117, -32, 50, 2, -14, 2, -3]
            if row["shield"]
            else [111, -30, 68, -8, -17, 5, -6]
        )
        arc = [0.005, 0.755, 0.009, 0, -3, 6, -3, *counter, *radial]
        end = e + (19 if deflect else 15 if row["held"] == "dagger" else 17)
        keys = {
            0: ready,
            8: ready,
            c - 11: [
                -0.02,
                0.74,
                -0.03,
                -15,
                -26,
                15,
                4,
                *load,
                *arm(-60, -54, -33, -2, 32, 13),
            ],
            c - 5: [
                -0.025,
                0.711,
                -0.036,
                -19,
                -37,
                17,
                6,
                *load,
                *arm(-94, -32, -70, 1, 51, 6),
            ],
            c: [
                0,
                0.698,
                -0.018,
                -16,
                -29,
                14,
                5,
                *away,
                *arm(-101, -16, -82, 3, 71, 42),
            ],
            c + 4: arc,
            e: arc,
            e + 4: arc,
            end: arc,
            end + 5: [
                0.012,
                0.716,
                0.03,
                11,
                25,
                17,
                -5,
                *clear,
                *arm(-65, -16, -49, -3, 72, 63),
            ],
            end + 11: [
                0.02,
                0.735,
                0.026,
                8,
                19,
                15,
                -5,
                *away,
                *arm(-27, -42, 0, -8, 43, 41),
            ],
            n - 7: ready,
            n: ready,
        }
    else:
        horizontal = k.endswith(("_sweep", "_dash"))
        if horizontal:
            wind = arm(-98, -25, -76, 5, 62, -7)
            drive = arm(-67, -15, -50, 3, 77, 6)
            snap = arm(-30, -16, -14, 3, 81, 23)
            hit = arm(-6, -18, 9 if deflect else 25, 2, 82, 62)
            follow = arm(23, -30, 52, -5, 77, 66)
        else:
            wind = arm(-36, 14, -18, 72, 10, -12)
            drive = arm(-19, 12, -7, 55, 7, 1)
            snap = arm(-15, -9, -1, 29, 3, 16)
            hit = arm(-11, -43, 7, -20, 4, 58)
            follow = arm(-23, -65, 9, -40, 6, 59)
        contact = [0.023, 0.732, 0.057, 8, 17, 13, -4, *away, *hit]
        keys = {
            0: ready,
            e - 11: [
                -0.031,
                0.743,
                -0.027,
                -17,
                -26,
                17,
                3,
                *load,
                *arm(-51, -45, -14, 24, 17, 13),
            ],
            e - 7: [
                -0.023,
                0.772,
                -0.021,
                -17,
                -35 if horizontal else -27,
                10 if horizontal else 0,
                5,
                *load,
                *wind,
            ],
            e - 4: [-0.01, 0.77, 0.003, -9, -22, 9, 2, *guard, *drive],
            e - 2: [0.008, 0.759, 0.028, 0, -5, 10, -1, *away, *snap],
            e: contact,
            e + 3: contact,
            e + 8: [
                0.039,
                0.713,
                0.069,
                18,
                40 if horizontal else 28,
                22,
                -6,
                *clear,
                *follow,
            ],
            n - 7: [
                0.009,
                0.76,
                0.022,
                1,
                2,
                12,
                -2,
                *away,
                *arm(-39, -58, 6, -14, 26, 25),
            ],
            n: ready,
        }
        if row.get("mode"):
            mobile_keys(keys, row, arm, load, away, guard, clear)
    T = sorted(keys)
    X = Curve(T, [keys[t] for t in T])(f)
    if not k.endswith("_spin"):
        # Separate the one-sided velocity at impact from the following held pose.
        before = [t for t in T if t <= e]
        X[f <= e] = Curve(before, [keys[t] for t in before])(f[f <= e])
    support = {}
    for s in (1, -1):
        w = (
            phase(f, e - 13, e - 4) - phase(f, n - 13, n - 4)
            if s > 0 and not k.endswith("_spin")
            else f * 0
        )
        support[s] = np.c_[
            s * 0.152 + f * 0, 0.1448 + 0.044 * 4 * w * (1 - w), s * 0.091 + 0.068 * w
        ]
    return f, X, support


def mobile_keys(keys, row, arm, load, away, guard, clear):
    e = row["event"]
    mode = row["mode"]
    if mode == "jump":
        # Reach the high wind-up before the apex. Uncock the wrist after the arm starts down.
        keys[e - 21] = [
            -0.025,
            0.73,
            -0.03,
            -16,
            -25,
            18,
            2,
            *guard,
            *arm(-51, -55, -21, -4, 20, 17),
        ]
        keys[e - 16] = [
            -0.012,
            0.762,
            -0.016,
            -13,
            -25,
            8,
            3,
            *load,
            *arm(-48, -22, -12, 42, 11, 6),
        ]
        keys[e - 11] = [
            -0.018,
            0.771,
            -0.024,
            -17,
            -31,
            0,
            3,
            *load,
            *arm(-43, 10, -12, 67, 9, -8),
        ]
        keys[e - 7] = [
            -0.016,
            0.762,
            -0.022,
            -16,
            -27,
            -4,
            4,
            *load,
            *arm(-39, 20, -17, 72, 7, -11),
        ]
    if mode == "run":
        del keys[e - 11]
        keys[e - 18] = [
            -0.018,
            0.751,
            -0.026,
            -11,
            -22,
            13,
            2,
            *guard,
            *arm(-48, -57, -13, 19, 15, 16),
        ]
        keys[e - 10] = [
            -0.025,
            0.732,
            -0.028,
            -17,
            -31,
            18,
            3,
            *load,
            *arm(-81, -37, -49, 13, 44, 6),
        ]
        keys[e - 2][14:] = arm(-31, -18, -11, 4, 81, 25)
        hit = arm(-7, -17, 10 if row["held"] == "axe" else 26, 2, 82, 61)
        follow = arm(3, -25, 32, -1, 76, 61)
    else:
        hit = arm(-20, -54, 9, -33, 6, 66)
        follow = arm(-27, -56, 8, -34, 8, 66)
        keys[e - 2][14:] = arm(-18, -24, -1, 9, 4, 24)
    if mode == "jump":
        # Shorter working ends need more shoulder descent to stop above the ground.
        upper, lower = {"sword": (-66, -48), "axe": (-68, -51), "dagger": (-74, -65)}[
            row["held"]
        ]
        hit = arm(-24, upper, 9, lower, 4, 74)
        follow = arm(-25, -56, 9, -36, 7, 70)
    lean = 24 if mode == "jump" else 19
    if mode == "jump" and row["held"] == "dagger":
        lean = 64
    contact = [0.018, 0.729, 0.045, 9, 17, lean, -4, *away, *hit]
    keys[e] = keys[e + 3] = contact
    keys[e + 8] = [0.028, 0.722, 0.054, 13, 24, lean + 3, -6, *clear, *follow]
    keys[e + 14] = [
        0.009,
        0.75,
        0.041,
        4,
        9,
        14,
        -1,
        *away,
        *arm(-37, -52, 8, -13, 22, 34),
    ]


def carry(q, row):
    path = BASE / row["file"]
    assert digest(path) == row["carrier"]
    src = dict(np.load(path))
    assert np.allclose(src["time"], q["time"])
    # Transfer authored chest orientation across the exact world-space base pelvis.
    hip = R.from_quat(src["Hips"])
    goal = R.from_quat(q["Hips"]) * R.from_quat(q["Spine"])
    q["Spine"] = continuous((hip.inv() * goal).as_quat())
    for k in q:
        if k in ("Root", "Hips", "hip") or k.endswith(("Leg", "Foot", "Toes")):
            q[k] = src[k]
    # Preserve the tucked carry through inversion and reach the high guard as the boots return.
    if row["mode"] == "roll":
        blend(
            q,
            {
                k: src[k]
                for k in q
                if k[0].isupper()
                and k not in ("Root", "Hips")
                and not k.endswith(("Leg", "Foot", "Toes"))
            },
            1 - phase(q["time"] * 30, 33, 40),
        )


def blend(q, dest, weight):
    for b, goal in dest.items():
        if b == "hip":
            q[b] += weight[:, None] * (goal - q[b])
        elif b[0].isupper():
            origin = R.from_quat(q[b])
            offset = (origin.inv() * R.from_quat(goal)).as_rotvec()
            q[b] = continuous(
                (origin * R.from_rotvec(offset * weight[:, None])).as_quat()
            )


def pivot(q, d, a, row):
    f = q["time"] * 30
    e, c, n = row["event"], row["charge"], row["frames"]
    at = e * 4
    pos = q["origin"][at] + q["rotation"][at] @ mark(row["held"])
    angle = -np.degrees(np.arctan2(pos[0], pos[2]))
    end = e + (19 if row["held"] == "axe" else 15 if row["held"] == "dagger" else 17)
    # The first impact precedes most of the sweep. Reaccelerate after four quiet ticks.
    u = np.clip((f - c) / (e - c), 0, 1)
    heading = angle * u**1.85
    heading += Curve(
        [e + 4, e + 6, end - 3, end, end + 6],
        [0, 26, 318 - angle, 348 - angle, 360 - angle],
    )(np.clip(f, e + 4, end + 6))
    Y = rot("y", heading)
    q["hip"] = mv(Y, q["hip"])
    q["Hips"] = continuous(
        R.from_matrix(Y @ R.from_quat(q["Hips"]).as_matrix()).as_quat()
    )
    blend(q, spin.idle(d, a, row["idle"]), 1 - phase(f, 0, 10) + phase(f, n - 10, n))
    # Reuse the rig's ankle IK. Hold the unloaded boot until the continuation ends.
    spin.replant(q, d, a, dict(row, event=end - 4), heading)


def arrest(q, d, a, row):
    # Transfer momentum at plant. Keep the palm in world space during the last few
    # centimetres of pelvis compression. Solve both segments in the current elbow plane.
    t = q["time"] * 30
    e = row["event"]
    weight = np.where(t >= e, 1 - phase(t, e + 3, e + 9), 0.0)
    m, _ = fk(d, a, q)
    upper, lower, hand = "RightUpperArm", "RightLowerArm", "RightHand"
    A, E, W = [m[b][:, :3, 3] for b in (upper, lower, hand)]
    u, v = norm(E - A), norm(W - E)
    goal = W + (W[4 * e] - W) * weight[:, None]
    dist = norm(goal - A)
    assert np.all(dist < u + v), (row["clip"], np.max(dist - u - v))
    axis = unit(goal - A)
    front = unit(E - A - axis * dot(E - A, axis)[:, None])
    s = (u * u - v * v + dist * dist) / (2 * dist)
    elbow = A + s[:, None] * axis + np.sqrt(u * u - s * s)[:, None] * front

    def align(a, b):
        x, y = unit(a), unit(b)
        return R.from_quat(np.c_[np.cross(x, y), 1 + dot(x, y)]).as_matrix()

    parent = m["RightShoulder"][:, :3, :3]
    for b, delta in [
        (upper, align(E - A, elbow - A)),
        (lower, align(W - E, goal - elbow)),
        (hand, np.eye(3)),
    ]:
        world = delta @ m[b][:, :3, :3]
        q[b] = continuous(R.from_matrix(parent.transpose(0, 2, 1) @ world).as_quat())
        parent = world


def clear_pommel(q, d, a):
    # The axe has a longer tail than the sword. Lift the arm forward through
    # inversion so the pommel misses the outside of the folded hip.
    t = q["time"] * 30
    w = phase(t, 4, 11) - phase(t, 22, 29)
    m, D = fk(d, a, q)
    local = (
        m["RightShoulder"][:, :3, :3].transpose(0, 2, 1) @ D["UpperChest"][:, :3, :3]
    )
    delta = local @ rot("x", -12 * w) @ local.transpose(0, 2, 1)
    q["RightUpperArm"] = continuous(
        (R.from_matrix(delta) * R.from_quat(q["RightUpperArm"])).as_quat()
    )


def mark(held):
    return {"sword": [0, 0.62, 0], "axe": rig.EDGE, "dagger": [0, 0.32, 0]}[held]


def vertices(held):
    return hull(
        kit({"sword": 548, "shield": 530, "axe": 530, "dagger": 605}[held])["parts"][
            held
        ]
    )


def measure(q, d, a, row):
    nodes, D = fk(d, a, q)
    at = 4 * row["event"]
    held = row["held"]
    for side, prefix in [("Right", ""), ("Left", "left_")]:
        world = nodes[side + "Hand"] @ q[prefix + "mount"]
        q[prefix + "rotation"] = world[:, :3, :3]
        q[prefix + "origin"] = world[:, :3, 3]
    Q = q["rotation"]
    y = (Q[:, 1] @ vertices(held).T).min(1) + q["origin"][:, 1]
    plate = (q["left_rotation"][:, 1] @ vertices("shield").T).min(1) + q["left_origin"][
        :, 1
    ]
    blade = q["origin"] + Q @ mark(held)
    v = np.diff(blade, axis=0) * 120
    speed = norm(v)
    shoulder, elbow, wrist = [
        nodes["Right" + b][:, :3, 3] for b in ("UpperArm", "LowerArm", "Hand")
    ]

    def angle(a, b):
        return np.degrees(np.arccos(dot(unit(a), unit(b)).clip(-1, 1)))

    bends = angle(elbow - shoulder, wrist - elbow)
    axis = angle(wrist - shoulder, Q[:, :, 1])
    jumps = {
        k: np.degrees(
            (R.from_quat(a[1:]) * R.from_quat(a[:-1]).inv()).magnitude()
        ).max()
        for k, a in q.items()
        if k[0].isupper()
    }
    turn = np.degrees(np.unwrap(np.arctan2(D["Hips"][:, 0, 2], D["Hips"][:, 2, 2])))
    prior = at - 28
    excursion = np.degrees(
        (
            R.from_quat(q["RightHand"][prior]).inv() * R.from_quat(q["RightHand"][at])
        ).magnitude()
    )
    return dict(
        event=row["event"],
        speed=speed[at - 1],
        peak=speed.max(),
        peakTick=float(np.argmax(speed) / 4 + 0.125),
        heldSpeed=speed[at : at + 12].max(),
        edge=unit(v[at - 1]) @ Q[at, :, 2],
        distance=norm(blade[at] - q["hip"][at]),
        origin=(blade[at] - q["hip"][at]).tolist(),
        delta=excursion,
        elbow=bends[at],
        axis=axis[at],
        turn=turn[-1] - turn[0],
        tipY=y[at],
        floor=y.min(),
        lowTick=float(np.argmin(y) / 4),
        shield=plate.min() if row["shield"] else None,
        jump=max(jumps.values()),
        bone=max(jumps, key=jumps.get),
    )


def run(d, a, row):
    posed = plan(row, None, None)
    # The radial pose becomes a moving attack only after its world turn has been applied.
    initial = (
        dict(row, event=row["charge"] + 2) if row["clip"].endswith("_spin") else row
    )
    path = OUT / row["file"]
    with tempfile.TemporaryDirectory(dir=OUT) as scratch:
        with (
            patch.multiple(rig, OUT=Path(scratch), plan=lambda *_: posed),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            rig.solve(d, a, initial, None, None)
        with np.load(Path(scratch) / row["file"]) as tracks:
            q = dict(tracks)
    if row["clip"].endswith("_spin"):
        pivot(q, d, a, row)
    elif row.get("mode"):
        carry(q, row)
        arrest(q, d, a, row)
        if row["clip"] == "chr_atk_axe_1h_roll":
            clear_pommel(q, d, a)
    r = measure(q, d, a, row)
    assert r["jump"] < 12 and r["heldSpeed"] < 1e-6 and r["edge"] > 0.89, row["clip"]
    assert r["floor"] > 0 and (not row["shield"] or r["shield"] > 0)
    if row["clip"].endswith("_spin"):
        assert abs(r["turn"] - 360) < 1e-3 and r["axis"] < 8 and r["elbow"] < 11
    else:
        assert r["delta"] > 60
    if row.get("mode") == "jump":
        assert r["tipY"] < 0.10 and r["peakTick"] > row["event"] - 1
    np.savez(path, **q)
    row["source"] = digest(path)
    write(path.with_suffix(".metrics.json"), r)
    print(
        row["clip"],
        " ".join(
            f"{k}={v:.2f}" if isinstance(v, float) else f"{k}={v}"
            for k, v in r.items()
            if k != "origin"
        ),
        np.round(r["origin"], 3),
        flush=True,
    )


def main():
    OUT.mkdir(exist_ok=True)
    d, a = load()
    ground = "--ground" in sys.argv
    rows = list(catalogue(ground))
    for row in rows:
        run(d, a, row)
    assert len({r["clip"] for r in rows}) == (12 if ground else 24)
    write(OUT / ("ground.json" if ground else "trial.json"), rows)


if __name__ == "__main__":
    main()
