"""Forward supporting grips on the six long non-sword guards, from 818C."""

from motion818_stage import c, STAGE, HOME, write
from motion818_brace import (
    AXES,
    SIDES,
    Scan,
    balance,
    check,
    chest,
    direction,
    grips,
    h,
    mv,
    np,
    pose,
    rot,
    sockets,
    tr,
    triangle,
    two_links,
    unit,
    world,
)
from motion797_floor import hull

OUT = HOME.with_name("motion819") / "brace"
MODES = ("guard", "block", "parry")
STEMS = (*AXES, "staff_2h", "scythe", "spear_2h", "banner_2h")


def support(q, stem, com, sock):
    """Choose a shaft angle, depth and left palm that both arms can reach.
    The right hand keeps its axial station and radius. The banner permits a palm turn. The front head stays clear
    of both gloves. No hand is placed on an axe blade or a decorative collar.
    """
    W = world(q, h.b)
    C, B = chest(q)
    angles = np.arange(-42, 48 if stem == "spear_2h" else 58, 4.0)
    depths = np.arange(0.218, 0.395, 0.008)
    if stem in AXES:
        tilts = [90.0]
        if stem == AXES[0]:
            depths = np.arange(0.345, 0.407, 0.004)
    else:
        tilts = np.arange(-70, 91, 20.0)
        if stem == "banner_2h":
            angles = np.arange(190, 220, 4.0)
            tilts = np.arange(-70, 71, 10.0)
    a, b, z = np.meshgrid(angles, tilts, depths)
    a, b, z = np.radians(a.ravel()), np.radians(b.ravel()), z.ravel()
    M = direction(a, b)
    o = -M @ com
    o[:, 2] += z
    cost = ((z - 0.29) * 6) ** 2 + ((a - 0.15) * 0.6) ** 2
    cost += np.minimum(0, o[:, 2] - 0.18) ** 2 * 20000
    poles = []
    rolls = []
    shifts = []
    for j, (side, (p, H)) in enumerate(zip(SIDES, sock)):
        A = B[48].T @ (W[side + "UpperArm"][1][48] - C[48])
        sign = 1 - 2 * j
        best = np.full_like(z, 1e12)
        save = np.zeros_like(o)
        roll = np.zeros_like(z)
        station = np.zeros_like(z)
        options = (
            [p[1]]
            if j == 1
            else [sock[1][0][1] - d for d in (0.105, 0.125, 0.145, 0.17)]
        )
        if stem == "banner_2h" and j == 0:
            options += [0.61]
        for angle in (
            [0.0] if j == 1 and stem != "banner_2h" else np.arange(-165.0, 181, 15.0)
        ):
            T = M @ rot("y", np.array([angle]))[0]
            f = T @ H[:, 1]
            for loc in options:
                P = o + T @ np.array([p[0], loc, p[2]])
                goal = P - A
                reach = np.linalg.norm(goal, axis=1)
                pole = np.array([sign * 1.16, -0.99, 0.14]) - 1.12 * f
                u, v = two_links(
                    np.broadcast_to([0.0, -0.184, 0.0], goal.shape),
                    np.broadcast_to([0.0, 0.0, 0.188096], goal.shape),
                    goal,
                    pole,
                )
                E = A + u
                ang = np.arccos(np.clip((unit(v) * f).sum(1), -1, 1))
                safe = sign * E[:, 0] + 0.62 * np.maximum(E[:, 2] - 0.079, 0)
                penalty = (
                    np.maximum(reach - 0.351, 0) ** 2 * 2e6
                    + np.minimum(P[:, 2] - 0.158, 0) ** 2 * 35000
                )
                penalty += (
                    np.minimum(0, safe - 0.173) ** 2 * 35000
                    + np.maximum(E[:, 1] - 0.065, 0) ** 2 * 580
                )
                penalty += (
                    ang**2 * 3
                    + np.maximum(ang - 0.98, 0) ** 2 * 60
                    + (angle / 110.0) ** 2
                )
                ix = penalty < best
                save[ix] = pole[ix]
                roll[ix] = angle
                station[ix] = loc
                best[ix] = penalty[ix]
        cost += best
        poles.append(save)
        rolls.append(roll)
        shifts.append(station)
    i = cost.argmin()
    fitted = []
    for (p, H), roll, station in zip(sock, rolls, shifts):
        turn = rot("y", np.array([roll[i]]))[0]
        offset = turn @ p
        offset[1] = station[i]
        fitted.append((offset, turn @ H))
    return np.r_[a[i], b[i], z[i], 0.0, poles[0][i], poles[1][i]], fitted


def apply(s):
    h.b = h.source.b = s.b
    models = {}
    for k, row in s.menu.items():
        stem = row.get("stem")
        mode = row.get("mode")
        if row["family"] != "heavy" or stem not in STEMS or mode not in MODES:
            continue
        q = s.read(k)
        if stem not in models:
            key = "chr_adv_" + stem + "_walk"
            sock = sockets(s.edits[key] if key in s.edits else s.read(key))
            part = s.kit(row["camera"])["parts"][s.track(k)["held"]]
            com = balance(stem, triangle(part))
            x, fitted = support(q, stem, com, sock)
            models[stem] = com, fitted, x
        pose(q, stem, mode, *models[stem])
        s.put(k, q)
    assert len(models) == 6
    return models


def hand_screen(study):
    """Check weighted hands separately against one another and beyond the grip."""
    from motion813_hammer import (
        skin_mesh,
        skin_fk,
        linear,
        fast_crossing,
        prepare_bounds,
    )

    names, x, _, _, faces, j, w = skin_mesh(study.d, study.a)
    skin = linear(names, x, j, w)
    bones = np.array(names)[j[np.arange(len(j)), w.argmax(1)]]
    hands = []
    for side in SIDES:
        finger = ("Hand", "Thumb", "Index", "Ring", "Little", "Middle")
        joints = [
            n for n in names if n.startswith(side) and any(u in n for u in finger)
        ]
        selected = np.isin(bones, joints)
        hands.append(faces[selected[faces].any(1)])

    def sample(q, stem, part):
        tri = triangle(part)
        radius = np.linalg.norm(tri[:, :, [0, 2]], axis=2).max(1)
        if stem in AXES:
            head = tri[tri[:, :, 1].min(1) > 0.45]
        elif stem == "banner_2h":
            head = tri[(radius > 0.03) & (tri[:, :, 1].max(1) > 0.48)]
        else:
            head = tri[(radius > 0.031) & (tri[:, :, 1].min(1) > 0.5)]
        assert len(head), stem
        chunks = (
            prepare_bounds(head)
            if len(head) >= 64
            else [(head, head.min((0, 1)), head.max((0, 1)))]
        )
        ticks = np.array([0, 48, 60, 96])
        _, D = skin_fk(study.d, study.a, {n: v[ticks] for n, v in q.items()})
        hits = {}
        for i, tick in enumerate(ticks):
            pos = skin @ np.stack([D[n][i, :3].T for n in names]).reshape(-1, 3)
            pts = (pos - q["origin"][tick]) @ q["rotation"][tick]
            h1 = [int(fast_crossing(pts, f, chunks)) for f in hands]
            h2 = int(fast_crossing(pts, hands[0], prepare_bounds(pts[hands[1]])))
            ext = []
            for f in hands:
                station = pts[np.unique(f), 1] * 1000
                ext.append([float(station.min()), float(station.max())])
            hits[str(tick / 4)] = dict(hand_head=h1, hand_pair=h2, hand_extent_mm=ext)
        return hits

    return sample


def inspect(stage=None, skin=False, hands=False):
    OUT.mkdir(exist_ok=True, parents=True)
    s = c.Study(stage or STAGE)
    h.b = h.source.b = s.b
    if not stage:
        apply(s)
    screen = hand_screen(s) if hands else None
    results = {}
    scans = {}
    for k, row in s.menu.items():
        stem = row.get("stem")
        mode = row.get("mode")
        if row["family"] != "heavy" or stem not in STEMS or mode not in MODES:
            continue
        q = s.read(k) if stage else s.edits[k]
        walk = sockets(s.read("chr_adv_" + stem + "_walk"))
        cam = row["camera"]
        held = s.track(k)["held"]
        part = s.kit(cam)["parts"][held]
        com = balance(stem, triangle(part))
        info = check(q, dict(clip="brace"), hull(part), dict(zip(SIDES, sockets(q))))
        i = 96 if mode == "guard" else 48
        C, B = chest(q)
        center = mv(tr(B), q["origin"] + q["rotation"] @ com - C)
        axis = (tr(B) @ q["rotation"])[:, :, 1]
        for (d, (p, H)), (p0, H0) in zip(grips(q).items(), walk, strict=True):
            info["grips"][d].update(
                station_mm=1000 * float(p[i, 1]),
                walk_station_mm=1000 * float(p0[1]),
                delta_axial_mm=float(1000 * abs(p[:, 1] - p0[1]).max()),
                delta_radial_mm=float(
                    1000
                    * abs(np.hypot(p[:, 0], p[:, 2]) - np.hypot(p0[0], p0[2])).max()
                ),
                palm_roll_deg=float(
                    np.degrees(
                        np.angle((p[i, 2] + 1j * p[i, 0]) / (p0[2] + 1j * p0[0]))
                    )
                ),
            )
        active = (np.arange(len(center)) >= 32) & (
            np.arange(len(center)) <= len(center) - 41
        )
        info.update(
            defense_tick=i / 4,
            com_m=com.tolist(),
            offset_mm=(1000 * center[i]).tolist(),
            axis_in_chest_deg=float(np.degrees(np.arctan2(axis[i, 1], -axis[i, 0]))),
            peak_active_error_mm=float(
                1000 * np.linalg.norm(center[active, :2], axis=1).max()
            ),
            plane_error=float(abs(axis[:, 2]).max()),
        )
        print(
            k,
            info["offset_mm"],
            info["floor_mm"],
            [round(p["wrist_deg"], 1) for p in info["grips"].values()],
            flush=True,
        )
        if skin:
            if stem not in scans:
                h.kit = {cam: s.kit(cam)}
                scans[stem] = Scan(s.d, s.a, dict(camera=cam, held=held))
            ticks = np.unique([0, 28, i, i + 12, len(q["time"]) - 1])
            info.update(ticks=(ticks / 4).tolist(), flags=scans[stem].audit(q, ticks))
            print(info["flags"], flush=True)
        if hands:
            info["hand_samples"] = screen(q, stem, part)
        results[k] = info
        write(
            OUT
            / (
                (stage.name if stage else "center")
                + ("-skin" if skin else "")
                + ("-hands" if hands else "")
                + ".json"
            ),
            results,
        )
    assert len(results) == 18
    for k, r in results.items():
        assert r["floor_mm"] > 0 and r["plane_error"] < 1e-5, k
        assert r["peak_active_error_mm"] < 0.1, (k, r["peak_active_error_mm"])
        assert r["grips"]["Right"]["delta_axial_mm"] < 0.001, k
        assert all(x["delta_radial_mm"] < 0.001 for x in r["grips"].values()), k
        if hands:
            for frame, hit in r["hand_samples"].items():
                assert not hit["hand_pair"] and not any(hit["hand_head"]), (
                    k,
                    frame,
                    hit,
                )
        if skin:
            assert not r["flags"], (k, r["flags"])


if __name__ == "__main__":
    import argparse
    from pathlib import Path

    parser = argparse.ArgumentParser()
    parser.add_argument("stage", type=Path, nargs="?")
    parser.add_argument("--skin", action="store_true")
    parser.add_argument("--hands", action="store_true")
    args = parser.parse_args()
    inspect(args.stage, args.skin, args.hands)
