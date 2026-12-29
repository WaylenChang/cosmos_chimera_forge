"""Reauthor heavy attack wrist timing and stance from verified Amemori 809C."""

from motion809_heavy import (
    OUT as CONTROL,
    h,
    np,
    json,
    tr,
    mv,
    rot,
    step,
    arms,
    fit,
    fk,
    leg,
    geometry,
    floor,
    load,
    audit,
    unit,
    R,
    gaussian_filter1d,
)
from scipy.interpolate import PchipInterpolator

OUT = CONTROL.parent.parent / "motion810/heavy"
HORSE = {
    "chr_atk_axe_hammer_2h_front",
    "chr_atk_axe_2h_front",
    "chr_atk_melee_front",
    "chr_atk_melee_burst",
}


def horse(q):
    # One simultaneous outward slide. Keep the two separately timed
    # recovery steps (left at 46–54, right at 54–63) from the source.
    t = q["time"] * 30
    z = 0 * t
    slide = step(t, 5, 15)
    hip = q["hip"].copy()
    hip[:, 0] *= step(t, 16, 26)
    c = dict(hip=hip, time=q["time"], roll=z)
    for s, side in [(1, "Left"), (-1, "Right")]:
        pos, axis = leg(q, side)
        c[str(s)] = h.interpolate(
            np.broadcast_to(pos[0], pos.shape),
            np.broadcast_to(pos[112], pos.shape),
            slide,
        )
        c["foot" + str(s)] = (
            h.slerp(
                np.broadcast_to(axis[0], axis.shape),
                np.broadcast_to(axis[112], axis.shape),
                slide,
            )
            @ h.b[side + "Foot"][:3, :3].T
        )
    from motion809_heavy import set_legs

    set_legs(q, c, step(t, 0, 3) - step(t, 29, 31))


def wrist(q, side):
    return mv(tr(q["rotation"]), arms(q)[side][2] - q["origin"])


def ramp(f, points):
    x, y = np.array(points).T
    return PchipInterpolator(x, y)(np.clip(f, x[0], x[-1]))


def swing(q, r):
    # Wind against the forearm, unfold toward the target, then yield to
    # momentum. Project the adjustment through the measured rotation axis.
    t = q["time"] * 30
    v = geometry(r)
    k = r["clip"]
    if k in HORSE:
        horse(q)
    chop = k in HORSE or k == "chr_atk_sword_2h_front"
    spinning = k.endswith("_whirlwind")
    original = q
    if not chop:
        # The articulated wrist angles come from the fitted grip. Let the
        # upper chain uncoil later against the planted lower body, gain
        # speed into contact, and recover after the first give.
        u = t.copy()
        for event in r["events"]:
            f = t - event
            lead = 0.54 if spinning else 0.78
            u += ramp(
                f,
                [
                    (-8, 0),
                    (-4, -lead),
                    (-1.65, -0.60 * lead),
                    (0, 0),
                    (1, -0.19),
                    (2, -0.27),
                    (5, 0),
                    (8, 0),
                ],
            )
        assert np.min(np.diff(u)) > 0
        body = h.retime(q, u, t)
        h.transform(body, h.b, rot("x", 0 * t), q)
        body["time"] = q["time"]
        q = body
    A, E, W = arms(q)["Right"]
    local = wrist(q, "Right")
    M = q["rotation"].copy()
    origin = q["origin"].copy()
    slide = {side: 0 * t for side in h.SIDES}
    for e in r["events"]:
        idx = 4 * e
        f = t - e
        axis = R.from_matrix(M[idx] @ M[idx - 4].T).as_rotvec()
        axis /= np.linalg.norm(axis)
        if not chop:
            lag = ramp(f, [(-8, 0), (-2, 0), (0, 0), (2.75, 3.5), (5, 0), (8, 0)])
        else:
            lag = ramp(
                f,
                [
                    (-15, 0),
                    (-8, -10),
                    (-5, -13),
                    (-2, -9),
                    (0, 0),
                    (3, 5),
                    (8, 0),
                    (10, 0),
                ],
            )
        # Pivot between the wrists, retaining each hand's grasp and the
        # palm orientation of the forward grip on the actual mesh.
        turn = R.from_rotvec(np.deg2rad(lag)[:, None] * axis).as_matrix()
        M = turn @ M
        pivot = (W + arms(q)["Left"][2]) * 0.5
        origin = pivot + mv(turn, origin - pivot)
        if chop:
            # Keep an elbow bend through the loading phase so the reach
            # limit cannot produce a transient locked elbow before contact.
            pre = step(f, -15, -9) - step(f, -5, -0.5)
            center = (W + arms(q)["Left"][2]) * 0.5
            shoulders = (A + arms(q)["Left"][0]) * 0.5
            origin -= 0.105 * pre[:, None] * (center - shoulders)
            if k not in HORSE:
                side = step(f, -33, -28) - step(f, -19, -12)
                origin[:, 0] -= 0.052 * side
            if k in HORSE:
                origin[:, 2] -= 0.024 * (step(f, -12, -8) - step(f, -6, -3))
                M, origin, slide = descend(q, v, M, origin, local, f, idx)
        elif k.endswith("_sweep") and r["held"] in ("hammer", "axe"):
            # Let the butt clear the passing hip on the back of the sweep.
            chest, _ = fk(q, h.b)["UpperChest"]
            ahead = chest @ h.b["UpperChest"][:3, :3].T
            release = step(f, 3, 6.75) - step(f, 7, 12)
            origin += 0.056 * release[:, None] * ahead[:, :, 2]
    if chop:
        fit(q, M, origin, slide=slide)
    else:
        attach(q, original, M, origin)
    if chop:
        soften(q, t - r["event"])
    floor(q, r, v)
    if k in HORSE:
        touchdown = step(f, 5.9, 6.5) - step(f, 8, 8.75)
        low = h.elevation(q, v)
        landing = q["origin"].copy()
        landing[:, 1] += (0.00045 - low) * touchdown
        fit(q, q["rotation"], landing)
    return q


def attach(q, src, M, origin):
    # Interpolating the upper-body clock on its own can let the wrist
    # drift. Re-anchor both hands against their original rigid local
    # frames, taking elbow direction from the retimed arm.
    anchors = {s: mv(M, wrist(src, s)) for s in h.SIDES}
    poses = arms(q)
    for _ in range(18):
        for s in h.SIDES:
            ray = origin + anchors[s] - poses[s][0]
            origin -= unit(ray) * np.maximum(0, h.lengths(ray) - 0.37145)
    for s in h.SIDES:
        A, E, W = poses[s]
        d = origin + anchors[s] - A
        u, v, distance = map(h.lengths, [E - A, W - E, d])
        assert np.all(abs(u - v) < distance) and np.all(distance < u + v)
        pole = mv(h.align(W - A, d), E - A)
        pole = unit(pole - unit(d) * (pole * unit(d)).sum(1, keepdims=True))
        reach = (u * u + distance * distance - v * v) / (2 * distance)
        upper = reach * unit(d) + np.sqrt(u * u - reach * reach) * pole
        pose = fk(q, h.b, s)
        C, U, F = [pose[s + joint][0] for joint in ("Shoulder", "UpperArm", "LowerArm")]
        H = fk(src, h.b, s)[s + "Hand"][0]
        turn = h.basis(upper, d - upper) @ tr(h.basis(E - A, W - E))
        fore = h.align(mv(turn, W - E), d - upper) @ turn @ F
        q[s + "UpperArm"] = h.quat(tr(C) @ turn @ U)
        q[s + "LowerArm"] = h.quat(tr(turn @ U) @ fore)
        q[s + "Hand"] = h.quat(tr(fore) @ M @ tr(src["rotation"]) @ H)
    q["rotation"], q["origin"] = M, origin


def descend(q, v, M, origin, local, f, i):
    # Rotate the working face through the forward hit. Solve floor angle
    # using the transformed head, so a wider hammer and an axe land at
    # the same clock without sinking either mesh below the floor.
    A, E, W = arms(q)["Right"]
    fixed = W[i]
    anchor = np.array([fixed[0], 0.651, fixed[2] - 0.164])
    lo, hi = 0.0, 72.0
    for _ in range(28):
        middle = (lo + hi) / 2
        orient = R.from_euler("x", middle, degrees=True).as_matrix() @ M[i]
        low = anchor[1] + ((v - local[i]) @ orient[1]).min()
        if low > 0.0005:
            lo = middle
        else:
            hi = middle
    load = ramp(f, [(0, 0), (1, 0.026), (2, 0.097), (5, 0.77), (6.5, 1), (8, 1)])
    fall = rot("x", lo * load) @ M[i]
    hands = fixed + load[:, None] * (anchor - fixed)
    join = (f >= 0) * (1 - step(f, 8, 16))
    slide = {s: (wrist(q, s)[i, 1] - wrist(q, s)[:, 1]) * join for s in h.SIDES}
    grip = local.copy()
    grip[:, 1] += slide["Right"]
    origin = h.interpolate(origin + mv(M, local), hands, join)
    M = h.slerp(M, fall, join)
    return M, origin - mv(M, grip), slide


def soften(q, f):
    # Smooth the two-hand pivot on the approach. Avoid filtering across
    # the impact or the grounded contact and leave the marker unchanged.
    blend = step(f, -22, -14) - step(f, -3, -0.6)
    mid = sum(arms(q)[s][2] for s in h.SIDES) / 2
    delta = (gaussian_filter1d(mid, 4.8, axis=0) - mid) * blend[:, None]
    fit(q, q["rotation"], q["origin"] + delta)


def inputs():
    root = h.FITTING / "motion809c"
    for path, sha in [(h.m.MODEL, "90488b25"), ("studio.js", "303c084a")]:
        assert h.m.digest(root / path).startswith(sha)
    _, d, a = load()
    rows = json.loads((h.ROOT / "room809c/trial.json").read_bytes())
    rows = {
        r["clip"]: r
        for r in rows
        if r["folder"] == "heavy"
        and r["clip"].startswith("chr_atk_")
        and not (
            r["held"] in ("spear", "banner")
            and (
                "whirlwind" in r["clip"]
                or r["clip"].endswith("_front")
                or r["clip"] == "chr_atk_spear_2h_dash"
            )
        )
    }
    return rows, d, a


def baseline(r):
    assert h.m.digest(CONTROL / r["file"]) == r["source"]
    return dict(np.load(CONTROL / r["file"]))


def measure(q, src, r):
    k = r["clip"]
    paired = {key: value.copy() for key, value in src.items()}
    if k in HORSE:
        # Explicit one-dimensional guided slide on the original handle.
        slide = {s: wrist(q, s)[:, 1] - wrist(src, s)[:, 1] for s in h.SIDES}
        fit(paired, src["rotation"], src["origin"].copy(), slide=slide)
    result = audit(q, r, paired)
    if k in HORSE:
        sample = slice(140, 173)
        result["tail"] = {
            s: [float(x) for x in np.percentile(wrist(q, s)[sample, 1], [0, 100])]
            for s in h.SIDES
        }
        result["floor"] = (
            (1000 * h.elevation(q, geometry(r))[sample][::2]).round(3).tolist()
        )
        result["slide"] = {s: leg(q, s)[0][::20].round(4).tolist() for s in h.SIDES}
    return result


def main(selected):
    rows, _, _ = inputs()
    OUT.mkdir(exist_ok=True, parents=True)
    outputs, report = {}, {}
    for k, r in rows.items():
        if selected and k not in selected:
            continue
        src = baseline(r)
        if "_whirlwind_" in k:
            start, stop = {"start": (0, 54), "loop": (54, 81), "finish": (108, 160)}[
                k.rsplit("_", 1)[1]
            ]
            parent = outputs[k.rsplit("_", 1)[0]]
            q = {
                key: value[start * 4 : stop * 4 + 1].copy()
                for key, value in parent.items()
            }
            q["time"] = src["time"].copy()
        else:
            q = swing({name: value.copy() for name, value in src.items()}, r)
        outputs[k] = q
        assert np.array_equal(q["time"], src["time"]) and all(
            np.isfinite(a).all() for a in q.values()
        )
        report[k] = result = measure(q, src, r)
        print(
            k,
            round(result["low_mm"], 3),
            result["largest_angle"],
            [entry["peak_relative"] for entry in result["observed"]],
            result.get("floor", ""),
            flush=True,
        )
        assert result["low_mm"] >= 0
        path = OUT / r["file"]
        np.savez(path, **q)
        r["source"] = h.m.digest(path)
    if not selected:
        h.write(OUT / "audit.json", report)
        h.write(OUT / "trial.json", list(rows.values()))


if __name__ == "__main__":
    import sys

    main(sys.argv[1:])
