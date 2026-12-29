"""Amemori 815. Close strikes with the carried weapon. No projectile release."""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
from copy import deepcopy
from functools import lru_cache
from pathlib import Path
import numpy as np
from motion810_blades import world, align_arm, quat, tr, mv, rot
from motion797_travel import solve_legs, mount as carry_mount
from motion810_grips import pose
from motion807_stage import profile, catalog, group, m, read, write, digest

HOME = Path(__file__).resolve().parents[2] / "Art/_incoming"
OUT = HOME / "motion815/mobile"
STAGE = HOME / "astraArt18/fitting/motion814d"
SIDES = ("Right", "Left")


def paired(row):
    return row["camera"] in (446, 609, 619) or row["stem"] == "harpoon_reel"


def primary(row):
    return "Left" if row["camera"] == 446 or row["stem"].endswith("_l") else "Right"


def arms(W, side):
    return [W[side + k][1] for k in ("UpperArm", "LowerArm", "Hand")]


def sockets(W):
    return {s: [v[0].tolist() for v in W[s + "Hand"]] for s in SIDES}


@lru_cache(None)
def reference(stem):
    data = read(OUT / "grips.json")[stem]
    return {s: tuple(np.array(v) for v in data[s]) for s in SIDES}


def lock(q, row, b):
    """Fit the support wrist through a blended carry. Never call on releases."""
    if not paired(row):
        return q
    W = world(q, b)
    source = reference(row["stem"])
    lead = primary(row)
    A = W[lead + "Hand"][0] @ source[lead][0].T
    slots = {s: A @ (source[s][1] - source[lead][1]) for s in SIDES}
    p = W[lead + "Hand"][1].copy()
    anchors = {}
    for s in SIDES:
        a, e, h = arms(W, s)
        anchors[s] = (
            a - slots[s],
            np.linalg.norm(e - a, axis=1) + np.linalg.norm(h - e, axis=1),
        )
    # Project the mount onto the intersection of both arm reach balls.
    for _ in range(24):
        error = 0.0
        for s, (a, span) in anchors.items():
            d = p - a
            length = np.linalg.norm(d, axis=1)
            step = length - np.clip(length, 0.046, span - 1e-6)
            error = max(error, abs(step).max())
            p -= d * (step / np.maximum(1e-9, length))[:, None]
        if error < 1e-8:
            break
    if error > 1e-6:
        raise ValueError((row["stem"], "overextended supporting arm", error))
    for s in SIDES:
        H, h = W[s + "Hand"]
        align_arm(q, W, s, p + slots[s], A @ source[s][0] @ tr(H))
    return q


def carrier(W, ref, side):
    A, p = W[side + "Hand"]
    D = A @ ref[side][0].T
    return D, p - D @ ref[side][1]


def mount(track, row, q, b):
    """Transport 814D idle mounts by the evaluated palm, including independent reel."""
    W = world(q, b)
    ref = reference(row["stem"])
    t = deepcopy(track)
    n = len(q["time"])
    row = dict(row, events=[], event=0, source_frames=90)
    if row["camera"] == 627:
        keep = t.pop("parts")
    A, delta = carrier(W, ref, primary(row))
    data = dict(time=q["time"], idx=np.zeros(n, int), frame=A, delta=delta, rate=1)
    t = carry_mount(t, data, row)
    if row["camera"] == 627:
        A, delta = carrier(W, ref, "Left")
        t.update(carry_mount(dict(parts=keep), dict(data, frame=A, delta=delta), row))
    return t


def ease(t, a, b):
    x = np.clip((t - a) / (b - a), 0, 1)
    return x**3 * (10 + x * (6 * x - 15))


def make(old, r, b, refine=True):
    """Push through the legs before unwinding, then lead the return with the gaze."""
    n, event = r["frames"], r["event"]
    t = np.arange(4 * n + 1) / 4
    q = {k: np.repeat(v[:1], len(t), axis=0) for k, v in old.items()}
    q["time"] = t / 30
    W0 = world(q, b)
    tag = r["camera"]
    rise = r["mode"] == "rise"
    lead = primary(r)
    sign = 1 if lead == "Right" else -1
    d = sign if rise else (1 if r["mode"] == "sweep_l" else -1)
    width = 11 if paired(r) else 9
    load = event - width
    brake = event + width
    action = ease(t, 1, load) - ease(t, brake, n - 1)

    def arc(delay):
        x = t - delay
        return 2 * ease(x, load, brake) - ease(x, 0, load) - ease(x, brake, n - 1)

    hipturn = arc(-3.0) * action
    body = arc(-1.1) * action
    swing = arc(0.5) * action
    thrust = ease(t, load - 1, event) - ease(t, event + 1, brake + 6)
    coil = ease(t, 0, load - 1) - ease(t, load - 1, brake - 2)
    hip = q["hip"]
    hip[:, 0] += (0.031 if rise else 0.052) * d * hipturn
    hip[:, 1] -= (0.176 if rise else 0.052) * coil + 0.037 * action
    hip[:, 2] += 0.044 * thrust + 0.014 * hipturn
    legs = dict(hip=hip, time=q["time"], roll=t * 0)
    for i in (1, -1):
        legs[str(i)] = np.tile(
            [i * 0.132, 0.145, i * (-1 if r["stem"].endswith("_l") else 1) * 0.092],
            (len(t), 1),
        )
        legs["foot" + str(i)] = rot("y", t * 0 + i * 12)
    q.update(solve_legs(legs, b))
    twist = 16 if rise else (32 if tag == 446 else 40)
    lean = (13 * coil - 6 * body) if rise else (5 * action + 3 * thrust)
    A = rot("y", d * twist * body) @ rot("x", lean) @ rot("z", -d * 4 * hipturn)
    q["Spine"] = quat(tr(W0["Hips"][0]) @ A @ W0["Spine"][0])
    look = rot("y", d * 10 * arc(-5) * action) @ rot("x", 0.35 * lean)
    q["Neck"] = quat(tr(A @ W0["UpperChest"][0]) @ look @ W0["Neck"][0])
    W = world(q, b)
    if paired(r):
        # Rotate the shared carriage about the supporting upper arm. Both wrists
        # receive exactly one rigid transform, even for a short or flared stock.
        bow = tag == 446
        stock = r["held"] == "rocket"
        axis = W["LeftUpperArm"][1] if bow else W["UpperChest"][1]
        yaw = d * (4 if bow else 9) * swing
        pitch = (-18 if rise else -3) * swing - (0 if bow else 7) * action
        if refine and not bow:
            # Roll long stocks with the shoulder. Keep the butt outside the
            # chest plane through the last portion of follow-through.
            yaw = d * 3 * swing
            pitch = (-9 if rise else -2) * swing - 3 * action
        B = A @ rot("y", yaw) @ rot("x", pitch) @ tr(A)
        forward = 0 if bow else (0.071 if stock else 0.051)
        travel = 0.66 * action + 0.34 * thrust if refine and not bow else thrust
        offset = A[:, :, 2] * (forward * travel[:, None])
        for s in SIDES:
            h = W[s + "Hand"][1]
            goal = axis + mv(B, h - axis) + offset
            align_arm(q, W, s, goal, B)
    else:
        for s in SIDES:
            a, e, h = arms(W, s)
            if s == lead:
                # Bring the grip up from its actual station. A sling starts high
                # while a blowgun starts beside the thigh.
                tilt = {"handle": 79, "tube": -46, "sickle": -22, "boomerang": -36}.get(
                    r["held"], -32
                )
                yaw = {"handle": 22, "tube": 32, "sickle": 32, "boomerang": 35}.get(
                    r["held"], 16
                )
                if refine and r["held"] == "boomerang":
                    yaw = 21
                y = sign * yaw * action + d * (8 if rise else 25) * swing
                x = tilt * action - (38 if rise else 3) * swing
                extension = (0.357 - np.linalg.norm(h - a, axis=1)) * thrust
            else:
                y = -d * 9 * swing + sign * 12 * action
                x = -7 * action
                extension = -0.039 * thrust
            B = A @ rot("y", y) @ rot("x", x) @ tr(A)
            v = mv(B, h - a)
            target = a + v * (1 + extension / np.linalg.norm(v, axis=1))[:, None]
            align_arm(q, W, s, target, B)
    V = world(q, b)
    for k in old:
        if k[0].isupper() and q[k][0] @ old[k][0] < 0:
            q[k] *= -1
    frame, delta = carrier(V, reference(r["stem"]), lead)
    q.update(frame=frame, delta=delta, idx=np.zeros(len(t), int), rate=np.array(1))
    return q


def audit(q, r, old, b, t):
    V = world(q, b)
    ref = reference(r["stem"])
    s = primary(r)
    axis = 1 if r["mode"] == "rise" else 0
    sign = -1 if r["mode"] == "sweep_r" else 1
    j = 4 * r["event"]
    p = V[s + "Hand"][1]
    speed = np.diff(p[:, axis]) * 120 * sign
    grip = 0
    if paired(r):
        A, offset = carrier(V, ref, s)
        for side in SIDES:
            H, h = V[side + "Hand"]
            error = np.linalg.norm(h - A @ ref[side][1] - offset, axis=1)
            grip = max(float(error.max() * 1000), grip)
            assert np.max(abs(H - A @ ref[side][0])) < 1e-6
    bends = {}
    for side in SIDES:
        a, e, h = arms(V, side)
        u = V[side + "Hand"][0][:, :, 1]
        bend = np.clip(
            np.sum(u * (h - e), axis=1) / np.linalg.norm(h - e, axis=1), -1, 1
        )
        bends[side] = float(np.degrees(np.arccos(bend)).max())
    for k in old:
        if k != "time":
            assert np.max(abs(q[k][0] - q[k][-1])) < 1e-5, k
            assert np.max(abs(q[k][0] - old[k][0])) < 1e-5, k
    assert all(np.isfinite(x).all() for x in q.values())
    track = mount(t, r, q, b)
    if r["camera"] == 446:
        assert len(track) == r["frames"] + 1
    elif "pose" in track:
        assert len(track["pose"]) == len(q["time"])
    return dict(
        hand=s,
        event_speed=float(np.mean(speed[j - 2 : j + 2])),
        travel_mm=float(sign * (p[j + 34, axis] - p[j - 34, axis]) * 1000),
        grip_mm=grip,
        bend=bends,
    )


def build(refine=True):
    dest = OUT if refine else OUT / "A"
    dest.mkdir(exist_ok=True, parents=True)
    pins = read(STAGE / "814.json")["inputs"]
    for key, prefix in [("studio.js", "98b97dc0"), (m.MODEL, "4651bef7")]:
        assert digest(STAGE / key) == pins[key] and pins[key].startswith(prefix)
    js = (STAGE / "studio.js").read_text("utf8")
    _, d, a = m.read(STAGE / m.MODEL)
    b = profile(d, a)
    C = {c["name"]: c for c in d["animations"]}
    rows = {
        k: r
        for k, r in catalog(js, "combat794")[2].items()
        if r["family"] == "mobile" and k.endswith("_idle")
    }
    assert len(rows) == 27
    G = {
        cam: group(js, cam)[2]["tracks"] for cam in {r["camera"] for r in rows.values()}
    }
    originals = {k: pose(d, a, C[k]) for k in rows}
    write(
        OUT / "grips.json",
        {r["stem"]: sockets(world(originals[k], b)) for k, r in rows.items()},
    )
    reference.cache_clear()
    summary = {}
    trial = []
    for k, row in rows.items():
        old = originals[k]
        t = G[row["camera"]][k]
        held = "bow" if row["camera"] == 446 else t["held"]
        for mode in ("rise", "sweep_l", "sweep_r"):
            key = f"chr_atk_{row['stem']}_{mode}"
            event = 29 if paired(row) else 26
            r = dict(
                stem=row["stem"],
                mode=mode,
                template=k,
                camera=row["camera"],
                held=held,
                frames=60,
                source_frames=90,
                events=[event],
                event=event,
                file=key + ".npz",
                family="mobile",
                folder="mobile",
                clip=key,
            )
            try:
                q = make(old, r, b, refine)
                rec = audit(q, r, old, b, t)
            except Exception:
                print("Error", key, flush=True)
                raise
            summary[key] = rec
            if (
                rec["event_speed"] < 0.8
                or rec["travel_mm"] < 210
                or max(rec["bend"].values()) > 100
            ):
                print(key, rec)
            if refine:
                r["file"] = "B-" + r["file"]
            np.savez(OUT / r["file"], **q)
            trial.append(dict(r, source=digest(OUT / r["file"])))
    write(dest / "audit.json", summary)
    print("min speed", min((r["event_speed"], k) for k, r in summary.items()))
    print("min travel", min((r["travel_mm"], k) for k, r in summary.items()))
    print("max bend", max((max(r["bend"].values()), k) for k, r in summary.items()))
    print("max grip", max((r["grip_mm"], k) for k, r in summary.items()))
    assert all(r["event_speed"] > 0 and r["grip_mm"] < 0.001 for r in summary.values())
    write(dest / "trial.json", trial)


if __name__ == "__main__":
    import sys

    build(refine="--first" not in sys.argv)
