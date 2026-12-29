"""Amemori 812 follow-up. Derive from immutable 812 heavy tracks only."""

from motion812_heavy import (
    h,
    OUT as BASE,
    json,
    np,
    load,
    arms,
    fit,
    floor,
    chest,
    midpoint,
    step,
    rot,
    unit,
    swing,
    tr,
    mv,
    quat,
    matrix,
    smooth,
    wrist,
    spin_indices,
    pressure,
    R,
)
from motion810_heavy import HORSE

OUT = BASE / "revision"


def ease_reach(q, r, v):
    # The elbow angle derivative becomes singular near the reach boundary.
    # Fit the rigid handle to both arms' filtered bend envelopes, preserving
    # a common wrist origin and local hand coordinates through each stroke.
    k = r["clip"]
    t = q["time"] * 30
    weight = step(t, 0, 3) * (1 - step(t, t[-1] - 3, t[-1]))
    if k in HORSE:
        weight *= step(t, 25, 29) * (1 - step(t, 38, 41)) + step(t, 43, 48)
    A = arms(q)
    goals = []
    for s in h.SIDES:
        a, e, w = A[s]
        d = w - a
        length = h.lengths(d)
        u = h.lengths(e - a)
        v1 = h.lengths(w - e)
        bend = np.arccos(np.clip((length**2 - u**2 - v1**2) / (2 * u * v1), -1, 1))
        b = smooth(bend, 2.8)
        desired = np.sqrt(u * u + v1 * v1 + 2 * u * v1 * np.cos(b))
        goals.append((d, desired))
    shift = np.zeros_like(q["origin"])
    for _ in range(16):
        for d, L in goals:
            ray = d + shift
            shift -= 0.55 * unit(ray) * (h.lengths(ray) - L)
    offset = shift * weight[:, None]
    result = {name: z.copy() for name, z in q.items()}
    fit(result, q["rotation"], q["origin"] + offset)
    for name in q:
        if name == "time":
            continue
        q[name][weight > 0] = result[name][weight > 0]
    floor(q, r, v)
    if k.endswith("_whirlwind"):
        lo, mid, hi = spin_indices(r)
        for key, val in q.items():
            if key == "time":
                continue
            val[lo : (lo + mid) // 2] = val[mid : (mid + hi) // 2]
            val[(mid + hi) // 2 : hi + 1] = val[(lo + mid) // 2 : mid + 1]
            if key[0].isupper():
                q[key] = quat(matrix(val))


def worst(q):
    values = {}
    for bone in (
        "LeftUpperArm",
        "LeftLowerArm",
        "LeftHand",
        "RightUpperArm",
        "RightLowerArm",
        "RightHand",
    ):
        pose = R.from_quat(q[bone])
        a = np.degrees((pose[1:] * pose[:-1].inv()).magnitude())
        values[bone] = (float(a.max()), int(np.argmax(a)))
    return max(((name, *value) for name, value in values.items()), key=lambda x: x[1])


def revise_carry(q, r, v):
    k = r["clip"]
    t = q["time"] * 30
    held = r["held"]
    M = q["rotation"]
    if held == "sword" and k.endswith(("_run", "_walk")):
        # Roll the guard with the wrists to clear the inner forearms.
        fit(q, M @ rot("y", -69 + 0 * t), q["origin"].copy(), cap=0.365)
    elif held in ("spear", "banner") and k.endswith("_jump"):
        fit(q, M, q["origin"] + [-0.025, 0, 0.076], cap=0.367)
    elif held == "hammer" and k.endswith("_parry"):
        # Present the broad head above the outside elbow.
        c, frame = chest(q)
        axis = unit(-frame[:, :, 0] + 4.0 * frame[:, :, 1])
        w = step(t, 0, 9) * (1 - step(t, 16, 30))
        dest = swing(M[:, :, 1], axis) @ M
        A = h.slerp(M, dest, w)
        center = q["origin"] + M[:, :, 1] * midpoint(v)
        center = h.interpolate(center, c + [0, 0, 0.322], w)
        fit(q, A, center - A[:, :, 1] * midpoint(v), cap=0.367)
    elif k.endswith("_roll") and held in ("hammer", "staff", "spear", "banner"):
        # Present the handle outside the knee during lateral compression.
        hammer = held == "hammer"
        axis = unit(np.tile([-1, 0, 1.45 if hammer else 0.6], (len(t), 1)))
        w = step(t, 22, 28) * (1 - step(t, 31, 38))
        A = h.slerp(M, swing(M[:, :, 1], axis) @ M, w)
        pivot = sum(p[2] for p in arms(q).values()) * 0.5
        shift = (
            [0, -0.05, 0.20]
            if hammer
            else [0, 0.05, 0.09]
            if held == "banner"
            else [0, 0, 0.08]
        )
        origin = pivot + mv(A @ tr(M), q["origin"] - pivot) + w[:, None] * shift
        if held == "banner":
            A = matrix(smooth(quat(A), 3.8))
            origin = smooth(origin, 3.8)
        fit(q, A, origin, cap=0.367)
        floor(q, r, v)


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    data = load()
    previous = json.loads((BASE / "audit.json").read_bytes())
    rows = json.loads((BASE / "trial.json").read_bytes())
    report = {}
    changes = []
    for r in rows:
        k = r["clip"]
        path = BASE / r["file"]
        assert h.m.digest(path) == r["source"]
        q = dict(np.load(path))
        source = data[k][1]
        v = h.mesh(r)
        before = worst(q)
        info = report[k] = previous[k].copy()
        if k.startswith("chr_atk_"):
            if "_whirlwind_" in k:
                master, kind = k.rsplit("_", 1)
                start, _, finish = spin_indices(r)
                i = {"start": 0, "loop": start, "finish": finish}[kind]
                with np.load(OUT / (master + ".npz")) as full:
                    for key in q:
                        if key != "time":
                            q[key] = full[key][i : i + len(q["time"])].copy()
            elif before[1] > 9:
                ease_reach(q, r, v)
            info["after"] = pressure(r, q, v)
            if k.endswith("_dash"):
                i = r["event"] * 4
                a = arms(q)
                dx = [
                    float(1000 * (u[i, 2] - w[i, 2]))
                    for u, w in [
                        (a["Left"][2], a["Right"][2]),
                        (h.leg(q, "Left")[0], h.leg(q, "Right")[0]),
                    ]
                ]
                info["left_minus_right_mm"] = dx
                assert dx[0] * dx[1] < 0
        else:
            revise_carry(q, r, v)
            info["station_error_mm"] = float(
                max(
                    abs(wrist(q, s)[:, 1] * 1000 - info["station_mm"][s]).max()
                    for s in h.SIDES
                )
            )
            assert info["station_error_mm"] < 0.002
            if "center_mm" in info:
                c, frame = chest(q)
                j = (r["event"] or r["frames"] // 2) * 4
                p = q["origin"][j] + midpoint(v) * q["rotation"][j, :, 1] - c[j]
                info["center_mm"] = (p * 1000).round(3).tolist()
                info["event_parallel_error"] = float(
                    abs(frame[j, :, 2] @ q["rotation"][j, :, 1])
                )
                assert abs(p[0]) < 0.001 and info["event_parallel_error"] < 0.0001, (
                    k,
                    info,
                )
        assert np.array_equal(q["time"], source["time"]) and all(
            np.isfinite(x).all() for x in q.values()
        )
        info["arm_step"] = [before, worst(q)]
        info["floor_mm"] = float(h.elevation(q, v).min() * 1000)
        if info["floor_mm"] < 0:
            print("floor", k, info["floor_mm"])
        np.savez(OUT / r["file"], **q)
        sha = h.m.digest(OUT / r["file"])
        if sha != r["source"]:
            changes.append(k)
        r.update(folder="heavy/revision", source=sha)
    h.write(OUT / "trial.json", rows)
    h.write(OUT / "audit.json", report)
    print("revised", len(changes), flush=True)
    print(
        "arms",
        sorted((round(d["arm_step"][1][1], 2), k) for k, d in report.items())[-12:],
    )
    print(
        "jerk",
        max(
            (d["after"]["jerk_rms"] / d["before"]["jerk_rms"], k)
            for k, d in report.items()
            if "after" in d
        ),
    )


if __name__ == "__main__":
    build()
