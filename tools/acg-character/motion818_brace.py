"""Amemori shieldless heavy guards in the upper chest frame."""

from motion817_stage import STAGE, HOME, read, write, c
from motion816_heavy import (
    h,
    np,
    grips,
    world,
    chest,
    mv,
    tr,
    quat,
    unit,
    AXES,
    phase,
    ease,
)
from motion817_carry import two_links
from motion495_body import basis
from motion809_support import swing
from motion815_heavy import rot, Scan
from motion813_hammer import triangle
from motion814_heavy import check


OUT = HOME.with_name("motion818") / "brace"
SIDES = ("Left", "Right")


def balance(stem, faces):
    if stem in AXES:
        # The 742 shell + shaft + collar estimate was recomputed on these mounted parts in 817.
        model = read(HOME / "heavy" / "clearance-mass.json")[stem]
        return np.array([0, model["estimated_axis_m"][1], 0])
    a, b, c = faces.transpose((1, 0, 2))
    area = np.linalg.norm(np.cross(b - a, c - a), axis=1)
    return np.average(faces.mean(1), weights=area, axis=0)


def sockets(q):
    return [(p[0], H[0]) for p, H in grips(q).values()]


def direction(a, b):
    return rot("z", 90 - np.degrees(a)) @ rot("y", np.degrees(b))


def blade(q, com, sock):
    """Roll each glove on its own handle ring. Keep axial station and radius unchanged."""
    W = world(q, h.b)
    C, B = chest(q)
    n = 48
    a, depth, gap = np.meshgrid(
        np.arange(42, 59, 2),
        np.arange(0.224, 0.362, 0.008),
        np.arange(0.166, 0.391, 0.006),
    )
    angles, depth, gap = np.radians(a.ravel()), depth.ravel(), gap.ravel()
    M = direction(angles, np.zeros_like(angles))
    origin = M[:, :, 1] * (gap - com[1])[:, None]
    origin[:, 2] = depth
    cost = (gap * 15) ** 2 + ((depth - 0.242) * 6) ** 2
    poles = []
    rolls = []
    for j, (side, (p, H)) in enumerate(zip(SIDES, sock)):
        A = B[n].T @ (W[side + "UpperArm"][1][n] - C[n])
        sign = 1 - 2 * j
        best = np.full_like(cost, 1e6)
        saved = np.zeros_like(origin)
        roll = np.zeros_like(depth)
        for x in np.arange(-175, 180, 8):
            T = M @ rot("y", np.array([x]))[0]
            P = origin + T @ p
            goal = P - A
            reach = np.linalg.norm(goal, axis=1)
            f = T @ H[:, 1]
            pole = np.array([sign * 1.1, -0.88, 0.06]) - 1.18 * f
            u, v = two_links(
                np.broadcast_to([0.0, -0.184, 0.0], goal.shape),
                np.broadcast_to([0.0, 0.0, 0.188096], goal.shape),
                goal,
                pole,
            )
            E = A + u
            ang = np.arccos(np.clip((unit(v) * f).sum(1), -1, 1))
            safe = sign * E[:, 0] + 0.75 * np.maximum(0, E[:, 2] - 0.072)
            penalty = (
                np.maximum(reach - 0.343, 0) ** 2 * 6e5
                + np.minimum(0, P[:, 2] - 0.168) ** 2 * 2e4
            )
            penalty += (
                np.minimum(0, safe - 0.177) ** 2 * 4e4
                + np.maximum(0, E[:, 1] - 0.063) ** 2 * 400
            )
            penalty += (
                ang**2 * 5 + np.maximum(0, ang - 1.0) ** 2 * 90 + (x / 140.0) ** 2
            )
            ix = penalty < best
            saved[ix] = pole[ix]
            roll[ix] = x
            best[ix] = penalty[ix]
        poles.append(saved)
        rolls.append(roll)
        cost += best
    i = cost.argmin()

    y = []
    # Keep the crossguard clear of the leading forearm throughout entry and recoil.
    tilt = 120.0
    for (p, H), roll in zip(sock, rolls):
        U = rot("y", np.array([roll[i] - tilt]))[0]
        y.append((U @ p, U @ H))
    return np.r_[
        angles[i], np.radians(tilt), depth[i], gap[i], poles[0][i], poles[1][i]
    ], y


def fit(stem, q, center, sock):
    """Search rigid poses in the chest plane. Both palms retain the walking sockets."""
    W = world(q, h.b)
    C, B = chest(q)
    i = 48
    shoulder = [B[i].T @ (W[d + "UpperArm"][1][i] - C[i]) for d in SIDES]
    alpha, beta, dep = np.meshgrid(
        np.arange(-65, 101, 3) if stem == "sword_2h" else np.arange(-65, 101, 4),
        np.arange(-180, 180, 8),
        np.arange(0.176, 0.421, 0.012),
    )
    a, b, depth = np.radians(alpha.ravel()), np.radians(beta.ravel()), dep.ravel()
    M = direction(a, b)
    origin = -M @ center
    origin[:, 2] += depth
    axis = M[:, :, 1]
    lo = np.full_like(a, -1.0)
    hi = np.full_like(a, 1.0)
    valid = origin[:, 2] > 0.17
    if stem == "sword_2h":
        valid &= (a > 0.68) & (a < 1.02) & (depth > 0.225)
    if stem == "banner_2h":
        valid &= (a < 0.85) & (a > -0.77)
    if stem == "staff_2h":
        valid &= a < 0.985
    if stem in ("staff_2h", "scythe"):
        valid &= a > -0.41
    for A, (p, H) in zip(shoulder, sock):
        ray = A - origin - M @ p
        station = (ray * axis).sum(1)
        lateral = ray - station[:, None] * axis
        r2 = 0.353**2 - (lateral**2).sum(1)
        valid &= r2 > 0
        radius = np.sqrt(np.maximum(0, r2))
        lo = np.maximum(lo, station - radius)
        hi = np.minimum(hi, station + radius)
    valid &= hi >= lo
    assert valid.any(), stem
    if stem in ("scythe", "staff_2h", "sword_2h"):
        base = np.minimum(np.maximum(lo, 0.0), hi)
        M = np.repeat(M, 8, axis=0)
        origin = np.repeat(origin, 8, axis=0)
        a, b, depth, valid, lo, hi = (
            np.repeat(x, 8) for x in (a, b, depth, valid, lo, hi)
        )
        axis = M[:, :, 1]
        gap = np.clip(
            np.repeat(base, 8) + np.tile(np.arange(8) * 0.015, len(base)), lo, hi
        )
    else:
        gap = np.clip(0.0, lo, hi)
    origin += axis * gap[:, None]
    cost = (
        (
            gap
            * (
                12
                if stem in AXES
                else 29
                if stem == "sword_2h"
                else (41 if stem in ("staff_2h", "scythe") else 49)
            )
        )
        ** 2
        + np.minimum(0.06, abs(gap)) ** 2
        * (650 if stem in ("staff_2h", "scythe") else 13000)
        + ((depth - 0.266) * 6) ** 2
        + (a - (1.1 if stem == "sword_2h" else 0.0)) ** 2 * 0.36
    )
    poles = []
    for j, (A, (p, H)) in enumerate(zip(shoulder, sock)):
        side = 1 - 2 * j
        palm = origin + M @ p
        goal = palm - A
        f = M @ H[:, 1]
        extra = stem in ("sword_2h", "spear_2h", "banner_2h", "staff_2h", "scythe")
        pole = (
            np.array(
                [
                    side * (1.27 if stem == "sword_2h" else 1.08 if extra else 0.58),
                    -1.0,
                    0.18 if extra else -0.04,
                ]
            )
            - (1.13 if extra else 1.15) * f
        )
        u, v = two_links(
            np.broadcast_to([0.0, -0.184, 0.0], (len(a), 3)),
            np.broadcast_to([0.0, 0.0, 0.188096], (len(a), 3)),
            goal,
            pole,
        )
        ang = np.arccos(np.clip((unit(v) * f).sum(1), -1, 1))
        cost += ang**2 * 2.6 + np.maximum(0, ang - 1.0) ** 2 * 40
        cost += (
            np.maximum(0, u[:, 1] + 0.012) ** 2 * 250
            + np.minimum(0, side * (u[:, 0] + A[0]) - 0.158) ** 2 * 2200
        )
        if extra:
            safe = side * (u[:, 0] + A[0]) + 0.56 * np.maximum(
                0, u[:, 2] + A[2] - 0.072
            )
            cost += (
                np.minimum(0, safe - 0.16) ** 2 * 35000
                + np.minimum(0, palm[:, 2] - 0.155) ** 2 * 15000
            )
        cost += (
            np.minimum(0, palm[:, 2] - 0.112) ** 2 * 3000
            + np.minimum(0, v[:, 2] - 0.01) ** 2 * 40
        )
        poles.append(pole)
    cost[~valid] = np.inf
    i = cost.argmin()
    return np.r_[a[i], b[i], depth[i], gap[i], poles[0][i], poles[1][i]]


def pose(q, stem, mode, com, sock, z):
    t = phase(q)
    W = world(q, h.b)
    C, B = chest(q)
    w = ease(t, 0, 8) * (1 - ease(t, t[-1] - 10, t[-1]))
    impact = ease(t, 7, 12) * (1 - ease(t, 13, 21)) if mode != "guard" else 0 * t
    a, roll, depth, gap = z[:4]
    # The guard takes the load towards the sternum. Parry turns along the chest plane.
    angle = a + (impact * (0.068 if mode == "parry" else 0.025) - 0.05 * (1 - w)) * (
        0.5 if stem in AXES else 1
    )
    M = B @ direction(angle, roll + 0 * t)
    axis = M[:, :, 1]
    origin = (
        C
        + B[:, :, 2] * (depth - 0.016 * impact)[:, None]
        - M @ com
        - B[:, :, 1] * (0.025 * (1 - w))[:, None]
    )
    palms = {}
    # Intersect both arm reach intervals along the line of the shaft.
    # This leaves the defensive line on the chest even for a distant weighted head.
    lo = np.full_like(t, -1.0)
    hi = np.full_like(t, 1.0)
    for j, d in enumerate(SIDES):
        p, H = sock[j]
        turn = M
        off = turn @ p
        palms[d] = (off, turn @ H)
        ray = W[d + "UpperArm"][1] - origin - off
        station = (ray * axis).sum(1)
        lateral = ray - station[:, None] * axis
        radius = np.sqrt(np.maximum(0, 0.367**2 - (lateral**2).sum(1)))
        lo = np.maximum(lo, station - radius)
        hi = np.minimum(hi, station + radius)
    alpha = np.clip(gap, lo, hi)
    origin += alpha[:, None] * axis
    for j, d in enumerate(SIDES):
        upper, lower, palm = [d + p for p in ("UpperArm", "LowerArm", "Hand")]
        a, e, p = [W[n][1] for n in (upper, lower, palm)]
        off, H = palms[d]
        goal = origin + off - a
        length = np.linalg.norm(goal, axis=1)
        assert length.max() < 0.37209, (stem, mode, d, length.max(), z)
        u, v = two_links(e - a, p - e, goal, B @ z[4 + j * 3 : 7 + j * 3])
        link = h.b[lower][:3, :3].T @ (h.b[palm][:3, 3] - h.b[lower][:3, 3])
        fore = swing(H @ link, v) @ H
        bone = h.b[lower][:3, 3] - h.b[upper][:3, 3]
        hinge = (
            basis(u, v)
            @ basis(np.tile(bone, (len(t), 1)), np.tile([0.0, 0.0, 1.0], (len(t), 1)))[
                0
            ].T
            @ h.b[upper][:3, :3]
        )
        q[upper] = quat(tr(W[d + "Shoulder"][0]) @ hinge)
        q[lower] = quat(tr(hinge) @ fore)
        q[palm] = quat(tr(fore) @ H)
    q.update(rotation=M, origin=origin)


def apply(s):
    h.b = h.source.b = s.b
    models = {}
    for k, row in s.menu.items():
        stem, mode = row.get("stem"), row.get("mode")
        if row["family"] != "heavy" or mode not in ("guard", "block", "parry"):
            continue
        q = s.edits.get(k)
        if q is None:
            q = s.read(k)
        if stem not in models:
            key = "chr_adv_" + stem + "_walk"
            carry = s.edits[key] if key in s.edits else s.read(key)
            sock = sockets(carry)
            com = balance(
                stem, triangle(s.kit(row["camera"])["parts"][s.track(k)["held"]])
            )
            if stem == "sword_2h":
                values, sock = blade(q, com, sock)
            else:
                values = fit(stem, q, com, sock)
            models[stem] = (com, sock, values)
        pose(q, stem, mode, *models[stem])
        if k not in s.edits:
            s.put(k, q)
    return models


def audit(stage=None, skin=False):
    import motion818_heavy
    from motion797_floor import hull

    study = c.Study(stage or STAGE)
    h.b = h.source.b = study.b
    if not stage:
        motion818_heavy.apply(study)
        import motion818_carry

        motion818_carry.apply(
            study,
            stems={r["stem"] for r in study.menu.values() if r["family"] == "heavy"},
        )
        apply(study)
    OUT.mkdir(exist_ok=True, parents=True)
    result = {}
    scans = {}
    for k, row in study.menu.items():
        if row["family"] != "heavy" or row.get("mode") not in (
            "guard",
            "block",
            "parry",
        ):
            continue
        stem = row["stem"]
        cam = row["camera"]
        held = study.track(k)["held"]
        part = study.kit(cam)["parts"][held]
        com = balance(stem, triangle(part))
        q = study.edits[k] if k in study.edits else study.read(k)
        walk = "chr_adv_" + stem + "_walk"
        sock = sockets(study.edits[walk] if walk in study.edits else study.read(walk))
        if stem == "sword_2h":
            sock = blade(study.read("chr_def_sword_2h_guard"), com, sock)[1]
        movement = sockets(
            study.edits[walk] if walk in study.edits else study.read(walk)
        )
        i = 96 if row["mode"] == "guard" else 48
        r = check(q, dict(clip="brace"), hull(part), dict(zip(SIDES, sock)))
        C, B = chest(q)
        center = mv(tr(B), q["origin"] + q["rotation"] @ com - C)
        axis = (tr(B) @ q["rotation"])[:, :, 1]
        stations = [float(p[1] * 1000) for p, H in sock]
        offset = np.linalg.norm(center[:, :2], axis=1)
        for (side, (v, H)), (p, R0) in zip(grips(q).items(), movement, strict=True):
            ring = np.hypot(v[:, 0], v[:, 2])
            roll = np.degrees(np.angle((v[:, 2] + 1j * v[:, 0]) / (p[2] + 1j * p[0])))
            r["grips"][side].update(
                station_error_mm=float(abs(v[:, 1] - p[1]).max() * 1000),
                radius_error_mm=float(abs(ring - np.hypot(p[0], p[2])).max() * 1000),
                palm_roll_deg=float(roll[i]),
            )
        r.update(
            axis_in_chest_deg=float(np.degrees(np.arctan2(axis[i, 1], -axis[i, 0]))),
            center_m=com.tolist(),
            defense_mm=(center[i] * 1000).tolist(),
            stations_mm=stations,
            plane_error=float(abs(axis[:, 2]).max()),
            defense_tick=i / 4,
            peak_offset_mm=float(offset.max() * 1000),
        )
        print(k, center[i].round(3), r["floor_mm"], r["worst"], flush=True)
        if skin:
            if stem not in scans:
                h.kit = {cam: study.kit(cam)}
                scans[stem] = Scan(study.d, study.a, dict(held=held, camera=cam))
            frames = np.unique(
                np.array([0, 12, 28, 40, 48, 52, 60, 68, 96, len(phase(q)) - 1])
                if stem == "sword_2h"
                else np.array([0, 28, i, i + 12, len(phase(q)) - 1])
            )
            r["ticks"] = (frames / 4).tolist()
            r["flags"] = scans[stem].audit(q, frames)
            print(r["flags"], flush=True)
        result[k] = r
        write(
            OUT
            / (
                (stage.name if stage else "diagonal-clear")
                + ("-skin" if skin else "")
                + ".json"
            ),
            result,
        )
    assert len(result) == 21


if __name__ == "__main__":
    import argparse
    from pathlib import Path

    parser = argparse.ArgumentParser()
    parser.add_argument("stage", type=Path, nargs="?")
    parser.add_argument("--skin", action="store_true")
    args = parser.parse_args()
    audit(args.stage, args.skin)
