"""Seven 814D two-hand carriers. Preserve the wrap relative to each shaft."""

import os
from functools import lru_cache

os.environ["ROOM814"] = "814d"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
from motion814_stage import STAGE, HOME, m, read, write, digest
from motion814_heavy import (
    pose,
    tool,
    h,
    np,
    fk,
    point,
    pressure,
    rot,
    tr,
    quat,
    matrix,
    world,
    align_arm,
    ease,
    pulse,
    grips,
    check,
    rigid,
    floor,
)
from motion797_travel import mv, solve_legs
from motion807_stage import catalog
from motion813_hammer import Scan

OUT = HOME.with_name("motion815") / "heavy"
# Heavy heads need a longer swing. The pennant reaches further past the tip.
# Stroke half-width in ticks, elevation in the cut, loaded pitch, recovery pitch.
STYLES = {
    "sword_2h": (7.0, 0, -23, 52),
    "axe_hammer_2h": (8.3, -10, -43, 58),
    "axe_2h": (7.6, -8, -39, 54),
    "spear_2h": (6.6, 2, -36, 40),
    "staff_2h": (6.8, 4, -40, 47),
    "banner_2h": (7.8, 6, -30, 38),
    "scythe": (7.3, -5, -37, 46),
}


def inputs():
    pins = read(STAGE / "814.json")["inputs"]
    for key, sha in (("studio.js", "98b97dc0"), (m.MODEL, "4651bef7")):
        assert digest(STAGE / key) == pins[key] and pins[key].startswith(sha)
    js = (STAGE / "studio.js").read_text("utf8")
    _, doc, get = m.read(STAGE / m.MODEL)
    h.b = h.source.b = h.profile(doc, get)
    h.clips = {c["name"]: c for c in doc["animations"]}
    h.menu = catalog(js, "combat794")[2]
    h.kit = {
        tag: h.group(js, tag)[2]
        for tag in {h.menu["chr_atk_" + s + "_sweep"]["camera"] for s in STYLES}
    }
    result = {}
    for stem in STYLES:

        def original(key):
            row = h.row(key)
            q = pose(doc, get, h.clips[key])
            tool(q, h.kit[row["camera"]]["tracks"][key])
            return row, q

        row, sweep = original("chr_atk_" + stem + "_sweep")
        _, idle = original("chr_adv_" + stem + "_idle")
        _, low = original("chr_adv_" + stem + "_crouch")
        assert len(sweep["time"]) == 257 and row["events"] == [35]
        result[stem] = row, sweep, idle, low
    return result, doc, get


def sockets(q):
    return {s: (p[0], m[0]) for s, (p, m) in grips(q).items()}


@lru_cache(None)
def saved(stem):
    return {
        s: tuple(np.array(a) for a in v)
        for s, v in read(OUT / "sockets.json")[stem].items()
    }


def apply_grip(q, stem, b, old=None, weight=None):
    """Refit a blend in place. old and weight designate the legacy attack side."""
    h.b = b
    W = world(q, b)
    M = q["rotation"]
    n = len(M)
    targets = {}
    assert (weight is None) == (old is None)
    if old is not None:
        w = np.broadcast_to(np.asarray(weight).reshape(-1), (n,))
        assert w.min() >= -1e-6 and w.max() <= 1.000001
        dst = grips(old)
    for s, (p, a) in saved(stem).items():
        p = np.tile(p, (n, 1))
        a = np.tile(a, (n, 1, 1))
        if old is not None:
            # Rotate around the handle while changing stations. A linear
            # interpolation through the shaft loses the radius of the grip.
            pos, axes = dst[s]
            da = np.arctan2(pos[:, 0], pos[:, 2]) - np.arctan2(p[:, 0], p[:, 2])
            da = np.angle(np.exp(1j * da))
            move = rot("y", np.degrees(da))
            p = mv(rot("y", np.degrees(da * w)), h.interpolate(p, mv(tr(move), pos), w))
            a = h.slerp(a, axes, w)
        targets[s] = (mv(M, p), M @ a)
    origin = sum(W[s + "Hand"][1] - targets[s][0] for s in h.SIDES) * 0.5
    for _ in range(24):
        moved = 0
        for s, (off, _) in targets.items():
            A, E, H = (W[s + bone][1] for bone in ("UpperArm", "LowerArm", "Hand"))
            u, v = h.lengths(E - A), h.lengths(H - E)
            d = origin + off - A
            length = h.lengths(d)
            delta = np.clip(length, abs(u - v) + 1e-5, u + v - 1e-6) - length
            origin += d * (delta / np.maximum(length, 1e-9))
            moved = max(moved, abs(delta).max())
        if moved < 1e-8:
            break
    q["origin"] = origin
    for s, (off, axes) in targets.items():
        align_arm(q, W, s, origin + off, axes @ tr(W[s + "Hand"][0]))
    return q


def generate(row, sweep, idle, low, mode):
    rise = mode == "rise"
    stem = row["stem"]
    width, strike, loaded, top = STYLES[stem]
    aim = {
        "sword": 39,
        "hammer": 20,
        "axe": 18,
        "scythe": 9,
        "spear": 37,
        "banner": 37,
        "staff": 35,
    }[row["held"]]
    sword = row["held"] == "sword"
    if not sword:
        aim += 10
    left = mode == "sweep_l"
    sign = 1 if left else -1
    n = len(sweep["time"])
    t = np.arange(n) / 4
    q = {k: np.repeat(v[:1], n, axis=0) for k, v in idle.items()}
    q["time"] = sweep["time"]
    g = sockets(idle)
    catch = ease(t, 0, 25) - ease(t, 43, 64)
    wind = ease(t, 1, 23)
    contact = pulse(t, 35, 10)
    drive = ease(t, 35 - width, 35 + width)
    leg = ease(t, 23, 39)
    reset = ease(t, 44, 64)
    if rise:
        # Enter from the actual crouch hold. Sink onto the rear leg then
        # accelerate the pelvis before the weapon tips above horizontal.
        for k in q:
            if k != "time":
                q[k][:] = low[k][len(low["time"]) // 2]
        load = ease(t, 0, 25)
        hip = q["hip"].copy()
        hip[:, 0] += -0.048 * load + 0.076 * leg
        hip[:, 1] += -0.082 * load + 0.237 * leg
        hip[:, 2] += -0.039 * load + 0.185 * leg
        yaw = -12 * wind + (aim + 15) * ease(t, 18, 38)
        heading = -85 + (42 if sword else 18) * ease(t, 21, 38) + 8 * drive
        pitch = loaded + (top - loaded) * drive
        depth = 0.204 + 0.083 * contact
        height = -0.190 + 0.218 * drive
        if row["held"] in ("hammer", "axe"):
            # The loaded hammer needs to clear the bent right knee before
            # the downswing. Turn the shoulders first, then lower the head.
            heading += 14 * pulse(t, 24, 12)
            yaw += 42 * (1 - ease(t, 23, 37))
            depth += 0.073 * (1 - ease(t, 24, 35))
            pitch += 37 * (1 - ease(t, 16, 26))
        lean = 20 * wind - 35 * leg
    else:
        # Shift from the loading hip to the receiving hip before the edge
        # reaches the target. Opposite cuts keep the same leading hand.
        hip = q["hip"].copy()
        hip[:, 0] += sign * (-0.058 * wind + 0.112 * leg)
        hip[:, 1] -= 0.137 * wind - 0.034 * leg
        hip[:, 2] += -0.045 * wind + 0.121 * leg
        yaw = aim + sign * (-41 + 82 * ease(t, 26, 44))
        heading = (
            -48 + sign * (-29 + 58 * drive)
            if sword
            else -63 + sign * (-19 + 38 * drive)
        )
        pitch = strike + 14 * (1 - contact) - sign * 5 * (drive - 0.5)
        depth = 0.230 + 0.082 * contact
        height = -0.115 + 0.035 * contact
        lean = 10 * wind - 6 * leg
    base = q["hip"].copy()
    hip = h.interpolate(hip, np.repeat(idle["hip"][:1], n, 0), reset)
    legs = dict(hip=hip, time=q["time"], roll=t * 0)
    for s, side in ((1, "Left"), (-1, "Right")):
        legs[str(s)] = np.tile([s * 0.147, 0.145, s * 0.092], (n, 1))
        legs["foot" + str(s)] = rot("y", t * 0 + s * 12)
    q.update(solve_legs(legs, h.b), hip=hip)
    ready = fk(idle, h.b)
    pose0 = fk(q, h.b)
    parent = pose0["Hips"][0]
    for name, share in (
        ("Spine", 0.38),
        ("Chest", 0.74),
        ("UpperChest", 1),
        ("Neck", 0.38),
        ("Head", 0.23),
    ):
        target = rot("y", share * yaw) @ rot("x", share * lean) @ h.b[name][:3, :3]
        M = h.slerp(pose0[name][0], target, catch)
        M = h.slerp(M, np.repeat(ready[name][0][:1], n, 0), reset)
        q[name] = quat(tr(parent) @ M)
        parent = M
    # The socket roll is derived from the actual carrying pose. Turn the
    # shaft about the mid-grip, not the mesh origin near the working end.
    p = (g["Left"][0] + g["Right"][0]) * 0.5
    r0 = q["rotation"][0]
    y = r0[:, 1]
    a, e = np.degrees(np.arctan2(y[0], y[2])), np.degrees(np.arcsin(y[1]))
    ref = rot("x", e + 0 * t) @ rot("y", -a + 0 * t) @ r0
    A = rot("y", yaw)
    target = A @ rot("y", heading) @ rot("x", -pitch) @ ref
    # Roll the cutting plane away from the leading forearm on release.
    if row["held"] in ("hammer", "axe", "sword"):
        target = target @ rot("y", 25 + 0 * t)
    M = h.slerp(q["rotation"], target, catch)
    M = h.slerp(M, np.repeat(idle["rotation"][:1], n, 0), reset)
    shoulder = sum(fk(q, h.b, s)[s + "UpperArm"][1] for s in h.SIDES) / 2
    target = shoulder + mv(
        A, np.c_[(-0.052 if sword else 0.023) + 0 * t, height, depth]
    )
    center = h.interpolate(q["origin"] + q["rotation"] @ p + hip - base, target, catch)
    center = h.interpolate(center, idle["origin"][0] + idle["rotation"][0] @ p, reset)
    center += mv(A, np.c_[0 * t, 0 * t, 0.07 * pulse(t, 52, 9)])
    for s in h.SIDES:
        for name in ("UpperArm", "LowerArm", "Hand"):
            bone = s + name
            q[bone] = quat(h.slerp(matrix(q[bone]), matrix(idle[bone][:1]), reset))
    rigid(q, M, center - M @ p, g, cap=0.36)
    floor(q, row, h.mesh(row))
    return q


def calculate(row, q, idle, mode):
    v = h.mesh(row)
    info = check(q, row, v, sockets(idle))
    hit = q["origin"] + q["rotation"] @ point(row, v)
    info["impact"] = pressure(row, q, v)
    info["tip"] = hit[np.array([24, 31, 35, 39, 45]) * 4].round(4).tolist()
    info["ankle_mm"] = {
        s: float(1000 * np.ptp(h.leg(q, s)[0], axis=0).max()) for s in h.SIDES
    }
    info["rise_m"] = float(q["hip"][40 * 4, 1] - q["hip"][22 * 4, 1])
    info["contact_mps"] = (60 * (hit[141] - hit[139])).round(3).tolist()
    return info


def build(save=False, scan=False):
    data, doc, get = inputs()
    audit, rows, holds = {}, [], {}
    if save:
        assert not (OUT / "trial.json").exists()
        OUT.mkdir(exist_ok=True, parents=True)
    for stem, (row, sweep, idle, low) in data.items():
        holds[stem] = {s: [x.tolist() for x in v] for s, v in sockets(idle).items()}
        if scan:
            probe = Scan(doc, get, row)
        for mode in ("sweep_l", "sweep_r", "rise"):
            k = "chr_atk_" + stem + "_" + mode
            q = generate(row, sweep, idle, low, mode)
            info = audit[k] = calculate(row, q, idle, mode)
            print(
                k,
                np.round([x["wrist_deg"] for x in info["grips"].values()], 1),
                np.round(info["worst"][1:], 2),
                round(info["floor_mm"], 2),
                info["contact_mps"],
                np.round(info["tip"][2], 2),
                flush=True,
            )
            if scan:
                ticks = np.array([12, 23, 30, 33, 35, 37, 40, 45, 52, 58])
                info["skin"] = probe.audit(q, ticks * 4)
                if info["skin"]:
                    print(info["skin"], flush=True)
            if save:
                assert all(np.isfinite(v).all() for v in q.values())
                assert max(info["ankle_mm"].values()) < 0.001
                assert (
                    max(
                        max(x["drift_mm"], x["drift_deg"])
                        for x in info["grips"].values()
                    )
                    < 0.001
                )
                assert info["floor_mm"] >= -0.001
                speed = np.array(info["contact_mps"])
                assert (
                    speed
                    @ {"sweep_l": [1, 0, 0], "sweep_r": [-1, 0, 0], "rise": [0, 1, 0]}[
                        mode
                    ]
                    > 2
                )
                path = OUT / (k + ".npz")
                np.savez(path, **q)
                rows.append(
                    dict(
                        row,
                        clip=k,
                        mode=mode,
                        frames=64,
                        file=path.name,
                        source=digest(path),
                    )
                )
    if save:
        write(OUT / "sockets.json", holds)
        write(OUT / "audit.json", audit)
        write(OUT / "trial.json", rows)


if __name__ == "__main__":
    import sys

    build("--save" in sys.argv, "--scan" in sys.argv)
