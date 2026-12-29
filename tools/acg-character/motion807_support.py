"""Build the free-hand sprint and reactions. Transform both hands with the torso."""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
import numpy as np
from motion797_travel import (
    ROOT,
    m,
    read,
    write,
    profile,
    mv,
    matrix,
    quat,
    rot,
    tr,
    step,
    solve_legs,
)
from motion797_floor import fk
from motion803_support import free, support, carry
from motion807_dual_gait import gait
from motion806_stage import DEST

HOME = ROOT.parent / "motion807"
FINAL = os.environ.get("AMEMORI807_B") == "1"
OUT = HOME / ("supportB" if FINAL else "support")
OLD = ROOT.parent / "motion803/support"


def turn(q, b, pitch, yaw, roll):
    """Keep stance, socket transforms and finger curls intact through the impulse."""
    pose = fk(q, b)
    pivot = pose["Spine"][1]
    h = pose["Hips"][0]
    A = rot("z", roll) @ rot("y", yaw) @ rot("x", pitch)
    q["Spine"] = quat(tr(h) @ A @ h @ matrix(q["Spine"]))
    for pre in ("", "left_"):
        if pre + "origin" in q:
            q[pre + "origin"] = pivot + mv(A, q[pre + "origin"] - pivot)
            q[pre + "rotation"] = A @ q[pre + "rotation"]
    if "frame" in q:
        q["frame"] = A @ q["frame"]
        q["delta"] = pivot + mv(A, q["delta"] - pivot)


def reaction(q, b, event, parry, scale):
    t = q["time"] * 30 - event
    # The initial intercept travels into the blow. A glancing hit rotates
    # the left shoulder back before the torso recovers over the planted feet.
    if parry:
        load = step(t, -10, -4) - step(t, -4, 0)
        drive = step(t, -4, 0) - step(t, 1.5, 8)
        recoil = step(t, 2, 8) - step(t, 9, 19)
        turn(
            q,
            b,
            scale * (7 * drive - 4 * load),
            scale * (13 * load - 27 * drive + 8 * recoil),
            scale * (5 * drive - 3 * recoil),
        )
    else:
        snap = step(t, 0, 3) - step(t, 5, 18)
        settle = step(t, 7, 14) - step(t, 15, 27)
        turn(
            q,
            b,
            scale * (9 * snap - 4 * settle),
            scale * (18 * snap - 6 * settle),
            scale * (19 * snap - 6 * settle),
        )


def store(out, row, q):
    path = out / (row["clip"] + ".npz")
    np.savez(path, **q)
    return dict(
        row,
        source=m.digest(path),
        folder=out.name,
        file=path.name,
        frames=(len(q["time"]) - 1) // 4,
    )


def additions(rows, b, types):
    out = HOME / ("reactionsB" if FINAL else "reactions")
    out.mkdir(exist_ok=True)
    new = []
    for r in rows:
        k = r["clip"]
        if not (
            k.startswith("chr_def_")
            and r.get("mode") == "block"
            or k.startswith("chr_hit_")
            and "_front" in k
        ):
            continue
        parry = k.startswith("chr_def_")
        mode = "parry" if parry else "side"
        token = "_block" if parry else "_front"

        def change(s):
            head, sep, tail = s.rpartition(token)
            assert sep
            return head + "_" + mode + tail

        q = dict(np.load(HOME / r["folder"] / r["file"]))
        assert r["event"] > 0 and r["frames"] >= r["event"] + 19, k
        scale = {
            "heavy": 0.71,
            "shield": 0.91,
            "dual": 1.0,
            "mobile": 0.75,
            "unarmed": 1.08,
        }[r["family"]]
        reaction(q, b, r["event"], parry, scale)
        label = types[r["stem"]]["label"] + ("・撥擋" if parry else "・左肩受擊")
        row = dict(r, clip=change(k), mode=mode, label=label, parent=k)
        if r.get("baseClip"):
            row.update(baseClip=change(r["baseClip"]))
        new.append(store(out, row, q))
    assert len({r["stem"] for r in new}) == 40
    return new


def generate():
    OUT.mkdir(parents=True, exist_ok=True)
    b = profile(*m.read(DEST / m.MODEL)[1:])
    rows = []
    for r in read(OLD / "trial.json"):
        mode = r["mode"]
        if mode == "jump":
            continue
        path = OLD / r["file"]
        assert m.digest(path) == r["source"]
        src = dict(np.load(path))
        # A legacy pistol ID contains "dagger". Use the actual equipped head.
        short = r["family"] == "unarmed" or (
            r["held"] == "dagger" if FINAL else "_dagger_" in r["clip"]
        )
        if mode in ("walk", "run"):
            c = gait(mode, short)
            if not short and any(
                s in r["clip"] for s in ("cannon_", "rocket_", "sniper_")
            ):
                c["lean"] += 6
            r.update(speed=c["speed"])
        else:
            c = support(mode)
            t = c["time"] * 30
            guard = c["guard"]
            if mode == "guard":
                c["yaw"] -= 6 * guard
                c["lean"] += 3 * guard
            else:
                # The first three ticks take the load. Leave a short compression
                # plateau, then a smaller counter-rotation before settling.
                hit = step(t, 13, 15.5) - step(t, 17.5, 30)
                rebound = step(t, 18, 24) - step(t, 25, 39)
                block = mode == "block"
                c["recoil"] = hit
                c["hip"][:, 1] = (
                    0.766
                    - 0.046 * guard
                    - (0.059 if block else 0.073) * hit
                    - 0.016 * rebound
                )
                c["hip"][:, 2] = (
                    0.034 * guard - (0.061 if block else 0.111) * hit + 0.012 * rebound
                )
                c["lean"] = 8 + 12 * guard - (12 if block else 32) * hit + 14 * rebound
                c["yaw"] = -16 * guard + (13 if block else 23) * hit - 9 * rebound
        if r["family"] == "unarmed":
            q = free(mode, c, b, src)
        else:
            # Index the already mounted 806 clip at entry. Its first pose
            # includes the 803 grip. Rebase the spine only once.
            q = carry(c, solve_legs(c, b), src, b)
        v = fk(q, b)["Neck"][1] - q["hip"]
        tilt = np.degrees(np.arctan2(v[:, 2], v[:, 1]))
        row = dict(
            r,
            template=r["clip"],
            source_frames=r["frames"],
            lean=[float(tilt.min()), float(tilt.max())],
        )
        if mode in ("run", "walk"):
            assert tilt.min() > 0, r["clip"]
        rows.append(store(OUT, row, q))
    write(OUT / "trial.json", rows)
    print(len(rows), [(r["clip"], r["lean"]) for r in rows if r["family"] == "unarmed"])


if __name__ == "__main__":
    generate()
