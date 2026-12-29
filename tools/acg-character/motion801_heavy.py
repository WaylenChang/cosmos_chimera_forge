"""Amemori 801 heavy locomotion, rush and braced impacts on the 800 skeleton.

Build the two calibrated poses with motion801_heavy_draw.py first. The lower
tracks come from the shared 801 step author. The 800 standing spear stroke
supplies the established thrust grip and moving joints for the burst.
"""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
import numpy as np
from scipy.spatial.transform import Rotation as R, Slerp
from scipy.interpolate import PchipInterpolator
from motion797_travel import ROOT, mv, rot, tr, matrix, quat, step, m, read, write
from motion797_floor import fk, hull
from motion794_mobile import group, curve
from motion431_legs import profile

HOME = ROOT.parent / "motion801"
OUT, BASE, CONTROL = (HOME / sub for sub in ("heavy", "base", "control"))
SHAFT = {
    "sword": 0,
    "blade": 0,
    "hammer": -0.212,
    "axe": -0.212,
    "spear": -0.45,
    "staff": -0.325,
    "scythe": -0.048,
}
SIDES = ["Left", "Right"]
LOWER = ["Root", "Hips", "hip"] + [
    s + b for s in SIDES for b in ("UpperLeg", "LowerLeg", "Foot", "Toes")
]
DIGITS = ("Proximal", "Intermediate", "Distal")


def retime(src, u, t):
    q = {"time": t / 30}
    f = src["time"] * 30
    u = u.clip(f[0], f[-1])
    for k, v in src.items():
        if k in ("origin", "hip"):
            q[k] = PchipInterpolator(f, v)(u)
        elif k == "rotation":
            q[k] = Slerp(f, R.from_matrix(v))(u).as_matrix()
        elif k[0].isupper():
            q[k] = quat(Slerp(f, R.from_quat(v))(u).as_matrix())
    return q


def transform(q, b, A, lower=None):
    # Both hands and the held object rotate together around the spine root.
    old, pivot = fk(q, b)["Spine"]
    if lower is not None:
        for k in LOWER:
            q[k] = lower[k]
    chain = fk(q, b)
    q["Spine"] = quat(tr(chain["Hips"][0]) @ A @ old)
    q["origin"] = chain["Spine"][1] + mv(A, q["origin"] - pivot)
    q["rotation"] = A @ q["rotation"]


def brace(q, b, e):
    # Lean across the planted knee by moving the chest laterally. Compensate
    # at the upper chest to leave the cutting plane vertical.
    f = q["time"] * 30 - e
    w = step(f, -8, -1) - step(f, 10, 18)
    A = rot("z", 16 * w)
    pose = fk(q, b)
    for k, parent in (("Spine", "Hips"), ("UpperChest", "Chest")):
        m = pose[parent][0]
        q[k] = quat(tr(m) @ (A if k == "Spine" else tr(A)) @ m @ matrix(q[k]))
    q["origin"] += fk(q, b)["UpperChest"][1] - pose["UpperChest"][1]


def pressure(q, b, v, e, jump):
    # Solve the full installed mesh against the ground, keeping the rear knee
    # and the lead foot independent of the tool's length.
    f = q["time"] * 30 - e
    if not jump:
        brace(q, b, e)
    o = fk(q, b)["Spine"][1]
    p = q["origin"] - o
    M = q["rotation"]
    x = step(f, -4.5, -1.45) - step(f, 6, 10)
    # Shape the descent at the working end, since the butt is lower while
    # the tool is overhead. During contact the lowest vertex must be on this end.
    v = v[v[:, 1] > 0.50 * v[:, 1].max()]
    before = (-f).clip(0, 4.5)
    speed = (0.54 if jump else 0.465) * np.clip(0.58 + 0.41 * v[:, 1].max(), 0.78, 1.1)
    target = before * (speed - 0.031 * before)
    left = np.full(len(f), -32.0)
    right = np.full(len(f), 32.0)
    for _ in range(21):
        pitch = 0.5 * (left + right)
        A = rot("x", pitch)
        low = o[:, 1] + mv(A, p)[:, 1] + ((A @ M)[:, 1] @ v.T).min(1)
        left = np.where(low > target, pitch, left)
        right = np.where(low > target, right, pitch)
    correction = np.where((f > 4) & (f < 10), np.minimum(x * left, left), x * left)
    # Slow right before the overhead reversal. Release into a larger arc
    # during free fall. The spine adds to the existing shoulder motion.
    drop = (-23 if jump else -11) * (
        step(f, -23 if jump else -14, -12 if jump else -8)
        - step(f, -10 if jump else -7, -4)
    )
    transform(q, b, rot("x", correction + drop))


def looks(q, b, yaw, pitch):
    # Counterturn the head in world space at the neck.
    chest = fk(q, b)["UpperChest"][0]
    q["Neck"] = quat(
        tr(chest) @ rot("y", yaw) @ rot("x", pitch) @ chest @ matrix(q["Neck"])
    )


def draw(src, row, b, v):
    w = row["held"]
    dash = not row["adventure"]
    run = row["mode"] == "run"
    t = src["time"] * 30
    phase = 2 * np.pi * (t + (9 if dash else 0) - 1) / 22
    if dash:
        # Retain the impact pose through the stomp before letting the head
        # drift a few degrees past the centreline and returning to guard.
        clock = curve(
            t,
            {
                0: 2,
                13: 4,
                19: 10,
                24: 15,
                28: 19,
                30: 21,
                31: 23.2,
                31.75: 25.17,
                32: 26.35,
                33: 26.38,
                36: 26.62,
                43: 31,
                52: 35,
                66: 41,
            },
        )
        swing = step(t, 18, 31) - step(t, 38, 56)
        gait = 1 - step(t, 17, 27)
    else:
        clock = (
            3 + 1.8 * np.sin(phase - 0.4)
            if run
            else curve(t, {0: 3, 18: 1, 27: 5, 39: 3, 47: 1, 68: 3})
        )
        swing = t * 0
        gait = 1
    # Use the paired grip already fitted to this shaft diameter.
    q = retime(
        dict(
            np.load(
                OUT
                / (
                    "_reach_"
                    + ("sword" if w in ("blade", "sword") else "hammer")
                    + ".npz"
                )
            )
        ),
        clock,
        t,
    )
    for k in q:
        if k.endswith(DIGITS):
            q[k] = src[k]
    q["origin"] -= q["rotation"][:, :, 1] * SHAFT[w]
    if run:
        yaw = (-20 + 2 * np.sin(phase)) * gait
        pitch = (-8 + 1.75 * np.cos(2 * phase - 0.6)) * gait
        bank = (25 + 2.8 * np.sin(phase - 0.3)) * gait
    else:
        yaw = curve(t, {0: -19, 18: -16, 28: -21, 41: -19, 49: -15, 68: -19})
        pitch = curve(t, {0: -8, 18: -3, 26: -10, 37: -14, 43: -6, 49: -1, 68: -8})
        bank = curve(t, {0: 25, 17: 23, 33: 15, 47: 21, 68: 25})
    transform(q, b, rot("y", yaw) @ rot("x", pitch) @ rot("z", bank), src)
    if dash:
        i = 4 * row["event"]
        tip = v[v[:, 1] > v[:, 1].max() - 0.001].mean(0)
        if w in ("hammer", "axe", "scythe"):
            tip = v[v[:, 2] > v[:, 2].max() - 0.001].mean(0)
        point = q["origin"][i] + q["rotation"][i] @ tip
        o = fk(q, b)["Spine"][1][i]
        r = point - o
        correction = np.degrees(
            np.arcsin(-o[0] / np.linalg.norm(r[[0, 2]])) - np.arctan2(r[0], r[2])
        )
        transform(q, b, rot("y", swing * correction))
    looks(q, b, -yaw, -pitch)
    chest = fk(q, b)["UpperChest"][0]
    q["Neck"] = quat(tr(chest) @ rot("z", -bank) @ chest @ matrix(q["Neck"]))
    return q


def front(d, a):
    # Read the exact front stroke and compare clocks to the matching
    # standing 800 channels, since the old whirlwind had a reverse grip.
    key = "chr_atk_spear_2h_front"
    q = dict(np.load(ROOT.parent / "motion740/E/body" / (key + ".npz")))
    c = next(c for c in d["animations"] if c["name"] == key)
    for ch in c["channels"]:
        s = c["samplers"][ch["sampler"]]
        k = (
            "hip"
            if ch["target"]["path"] == "translation"
            else d["nodes"][ch["target"]["node"]]["name"]
        )
        v = a(s["output"])
        assert (
            np.minimum(
                np.linalg.norm(v - q[k], axis=1), np.linalg.norm(v + q[k], axis=1)
            ).max()
            < 1e-5
        )
    return q


def thrust(spear, b, src=None, row=None):
    if src is None:
        # Eight fast thrusts and a longer finisher. Hold the stance in
        # its source stance. Two repeatable 24-tick sections share all seams.
        t = np.arange(4 * 98 + 1) / 4
        knots = {0: 0, 6: 3, 12: 7}
        for end in range(16, 73, 8):
            knots.update(
                {end - 1.5: 8.7, end - 0.25: 10.6, end: 11.4, end + 1: 12.2, end + 4: 7}
            )
        knots.update(
            {79: 7.45, 81: 9.2, 81.75: 10.5, 82: 11.5, 84: 12.25, 90: 18, 98: 25}
        )
        u = curve(t, knots)
        # Repeatable endpoints are tick 28, 52 and 76.
        pulse = step(u, 7, 12)
        pitch = (
            1.8
            + pulse * 2
            + 1.75
            * np.sin(2 * np.pi * (t - 28) / 24)
            * (step(t, 0, 12) - step(t, 76, 80))
        )
    elif row["adventure"]:
        t = src["time"] * 30
        if row["mode"] == "run":
            angle = 2 * np.pi * (t - 1) / 22
            u = 4 + 0.8 * np.sin(angle)
            pitch = 5 + 1.1 * np.cos(2 * angle - 0.2)
        else:
            u = curve(t, {0: 4, 18: 6, 28: 3, 40: 5, 48: 7, 68: 4})
            pitch = curve(t, {0: 5, 18: 9, 30: 3, 39: 6, 48: 10, 68: 5})
    else:
        t = src["time"] * 30
        u = curve(
            t,
            {
                0: 4,
                16: 5,
                24: 6,
                28: 7,
                30: 8.1,
                31: 9.4,
                31.75: 10.5,
                32: 11.5,
                36: 12,
                46: 17,
                58: 23,
                66: 25,
            },
        )
        pitch = curve(t, {0: 5, 24: 6, 29: 2, 32: 5, 36: 4, 46: 6, 66: 6})
    q = retime(spear, u, t)
    tail = src or q
    wrist = q["origin"] - q["hip"]
    aim = wrist + q["rotation"][:, :, 1] * 1.20867
    yaw = -np.degrees(np.arctan2(aim[:, 0] + tail["hip"][:, 0], aim[:, 2]))
    transform(q, b, rot("y", yaw) @ rot("x", pitch), src)
    looks(q, b, -0.80 * yaw, -0.7 * pitch)
    return q


def summarize(q, b, row, v):
    M = q["rotation"]
    y = q["origin"][:, 1] + (M[:, 1] @ v.T).min(1)
    w = row["held"]
    tip = v[v[:, 1] > v[:, 1].max() - 0.001].mean(0)
    if w in ("hammer", "axe", "scythe"):
        tip = v[v[:, 2] > v[:, 2].max() - 0.001].mean(0)
    point = q["origin"] + M @ tip
    speed = np.linalg.norm(np.diff(point, axis=0), axis=1) * 120
    axial = {}
    for side in SIDES:
        wpos = fk(q, b, side)[side + "Hand"][1]
        radial = mv(tr(M), wpos - q["origin"])
        axial[side] = float(np.ptp(radial[:, 1]) * 1000)
    angles = {}
    for k, a in q.items():
        if k[0].isupper():
            dot = np.abs((a[1:] * a[:-1]).sum(1))
            angles[k] = float(np.rad2deg(2 * np.arccos(np.clip(dot, -1, 1))).max())
    k = max(angles, key=angles.get)
    summary = dict(
        clip=row["clip"],
        floor_min_m=float(y.min()),
        forward_min=float(M[:, 2, 1].min()),
        forward_max=float(M[:, 2, 1].max()),
        travel_z_m=float(np.ptp(point[:, 2])),
        wrist_station_range_mm=axial,
        largest_quarter_step=[k, angles[k]],
    )
    if row["events"]:
        e = 4 * row["event"]
        summary.update(
            event=row["event"],
            head_xyz=point[e].tolist(),
            floor_event_m=float(y[e]),
            event_speed_mps=float(speed[e - 1]),
            after_mps=float(speed[e]),
            max_speed_mps=float(max(speed)),
            peak_tick=(int(np.argmax(speed)) + 1) / 4,
        )
    return summary


def build():
    OUT.mkdir(exist_ok=True, parents=True)
    _, d, a = m.read(CONTROL / m.MODEL)
    b = profile(d, a)
    js = (CONTROL / "studio.js").read_text("utf8")
    assert m.digest(CONTROL / m.MODEL).startswith("9814074e")
    assert m.digest(CONTROL / "studio.js").startswith("ad33d7ca")
    old = read(ROOT / "room800/trial.json")
    spear = front(d, a)
    full = thrust(spear, b)
    data = {}

    def mesh(r):
        tag = r["camera"]
        if tag not in data:
            data[tag] = group(js, tag)[2]
        return hull(data[tag]["parts"][r["held"]])

    rows = []
    checks = []

    def save(row, q, v):
        key = row["clip"]
        path = OUT / (key + ".npz")
        assert len(q["time"]) == row["frames"] * 4 + 1
        assert np.allclose(q["time"], np.arange(len(q["time"])) / 120)
        assert all(np.isfinite(x).all() for x in q.values())
        np.savez(path, **q)
        row.update(folder="heavy", file=path.name, source=m.digest(path))
        rows.append(row)
        res = summarize(q, b, row, v)
        checks.append(res)
        print(
            key,
            *[
                round(res.get(k, 0), 3)
                for k in [
                    "floor_min_m",
                    "forward_max",
                    "floor_event_m",
                    "peak_tick",
                    "event_speed_mps",
                    "after_mps",
                ]
            ],
            res["largest_quarter_step"][0],
            round(res["largest_quarter_step"][1], 2),
            flush=True,
        )

    for row in old + read(BASE / "trial.json"):
        if row["family"] != "heavy":
            continue
        key = row["clip"]
        if "_spear_2h_whirlwind" in key:
            suffix = key.split("whirlwind")[1]
            first, last, label = {
                "": (0, 98, "連段"),
                "_start": (0, 28, "起勢"),
                "_loop": (28, 52, "連刺"),
                "_finish": (76, 98, "終擊"),
            }[suffix]
            events = [e - first for e in [*range(16, 73, 8), 82] if first < e <= last]
            q = {k: v[4 * first : 4 * last + 1].copy() for k, v in full.items()}
            q["time"] -= first / 30
            row.update(
                frames=last - first,
                label="長槍瘋狂突刺" + label,
                events=events,
                event=events[-1],
            )
            save(row, q, mesh(row))
            continue
        if not row.get("mode"):
            continue
        if row["folder"] == "base":
            src = BASE / row["file"]
        elif row["adventure"] and row["mode"] in ("run", "jump"):
            src = ROOT / row["folder"] / row["file"]
        else:
            continue
        assert m.digest(src) == row["source"]
        lower = dict(np.load(src))
        v = mesh(row)
        if row["adventure"] or row["mode"] == "run":
            if row["held"] == "spear":
                q = thrust(spear, b, lower, row)
            else:
                q = draw(lower, row, b, v)
        else:
            q = {
                k: val.copy()
                for k, val in lower.items()
                if k[0].isupper() or k in ["time", "hip", "origin", "rotation"]
            }
            pressure(q, b, v, row["event"], row["mode"] == "jump")
        for k in LOWER:
            assert np.array_equal(q[k], lower[k])
        save(row, q, v)
    assert len(rows) == len(set(x["clip"] for x in rows)) == 35
    write(OUT / "audit.json", checks)
    write(OUT / "trial.json", rows)


if __name__ == "__main__":
    build()
