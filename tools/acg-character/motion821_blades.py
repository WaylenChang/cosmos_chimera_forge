"""821 one-hand and paired rising cuts on the actual 820D grip frames."""

import numpy as np
from motion797_travel import matrix, quat, rot, tr
from scipy.spatial.transform import Rotation
from motion815_travel import ease
from motion810_blades import world


def owns(r):
    return r["family"] in ("dual", "shield")


def cutting(r):
    return owns(r) and (
        r.get("mode") == "rise"
        or (r.get("direction") == "backward" and not r.get("adventure"))
    )


def wielders(r):
    yield "Right", ""
    if r["family"] == "dual":
        yield "Left", "left_"


def rising(s, k, r, q):
    events = s.clips[k]["extras"]["events30"]
    track = s.track(k)
    start = s.routes[k]["tick"]
    ticks = np.arange(len(q["time"])) / 4
    for (side, prefix), event in zip(wielders(r), events, strict=True):
        # Rotate about the mounted blade's thin dimension. Keep the fingers,
        # hilt and edge in a single frame. The axe also needs a wider draw.
        m = np.array(track[prefix + "mount"]).reshape(4, 4).T[:3, :3]
        f = ticks - event
        load = ease(f, max(-15, start - event), -5)
        release = ease(f, -5, 4)
        short = r.get("variant") == "short" or track["held"] == "dagger"
        pitch = (49 if track["held"] == "axe" else 39 if short else 36) * (
            load - release
        )
        change = rot("x", pitch)
        if track["held"] == "axe":
            # The axe has one sharp side on local +Z. Bring it around via
            # the outside of the shoulder before starting the rising stroke.
            turn = ease(f, max(-18, start - event), -3) - ease(f, 0, 13)
            change = (
                change
                @ rot("z", 23 * turn + 20 * (ease(f, -16, -10) - ease(f, -6, 0)))
                @ rot("y", 155 * turn)
            )
        hand = q[side + "Hand"]
        active = (
            (ticks > start)
            & (ticks < ticks[-1])
            & (np.abs(change - np.eye(3)).max((1, 2)) > 1e-9)
        )
        target = matrix(hand) @ m @ change @ m.T
        if track["held"] == "axe":
            # Share the roll through the forearm. Turning on the exact
            # elbow-to-hand axis keeps both joint centres fixed.
            w = world(q, s.b)
            # Clear the chest with the butt of the handle on the low draw.
            # Open from the shoulder, letting the wrist retain the cutting plane.
            reach = ease(f, max(-17, start - event), -10) - ease(f, -6, 0)
            spread = rot("z", -38 * reach)
            parent = w[side + "Shoulder"][0]
            upper = q[side + "UpperArm"]
            upper[active] = quat(tr(parent) @ spread @ w[side + "UpperArm"][0])[active]
            lower = q[side + "LowerArm"]
            fore, elbow = w[side + "LowerArm"]
            axis = np.einsum("nij,nj->ni", tr(fore), w[side + "Hand"][1] - elbow)
            axis /= np.linalg.norm(axis, axis=1, keepdims=True)
            angle = np.radians(82 * turn)
            spin = Rotation.from_rotvec(axis * angle[:, None]).as_matrix()
            lower[active] = quat(matrix(lower) @ spin)[active]
            target = tr(spin) @ tr(fore) @ tr(spread) @ fore @ target
        hand[active] = quat(target)[active]
    return q


def apply(s):
    for k, r in s.menu.items():
        if k.startswith("chr_atk_") and cutting(r):
            s.put(k, rising(s, k, r, s.read(k)))


def audit(s, skin=False, mounted=None):
    import json
    from pathlib import Path
    from motion810_blades import Weapons, unpack
    from motion807_stage import catalog

    class Assets:
        dual = catalog(s.js, "paired794")[2]
        single = json.JSONDecoder().raw_decode(s.js.split("shield794=", 1)[1])[0]
        kit = s.kit

    assets = Assets()
    out = Path(__file__).resolve().parents[2] / "Art/_incoming/motion821/blades"
    if mounted:
        out = out / mounted.name
        from motion820_stage import c

        trial = c.Study(mounted)
        assert trial.menu == s.menu
        for k in s.edits:
            s.edits[k] = trial.read(k)
            assert trial.track(k) == s.track(k)
    out.mkdir(exist_ok=True, parents=True)
    nodes = {n["name"]: n for n in s.d["nodes"] if "name" in n}
    dots = []
    report = {}
    for k, r in s.menu.items():
        if not owns(r):
            continue
        track = s.track(k)
        for i, (side, prefix) in enumerate(wielders(r)):
            m = np.array(track[prefix + "mount"]).reshape(4, 4).T
            index, little = [
                np.array(nodes[side + j + "Proximal"]["translation"])
                for j in ["Index", "Little"]
            ]
            dot = float(
                m[:3, 1]
                @ (index - little)
                / (np.linalg.norm(index - little) * np.linalg.norm(m[:3, 1]))
            )
            dots.append(dot)
            assert dot > 0.99, (k, side, dot)
            if k not in s.edits:
                continue
            event = s.clips[k]["extras"]["events30"][i]
            part = Weapons.part(assets, dict(r, clip=k, held=track["held"]), side)
            vertices = unpack(part["position"])
            if track["held"] == "axe":
                point = vertices[vertices[:, 2] > vertices[:, 2].max() - 0.006].mean(0)
            else:
                point = vertices[vertices[:, 1] > vertices[:, 1].max() - 0.01].mean(0)
            old = s.read(k)
            new = s.edits[k]
            # A reopened sibling has its own exact cross-clip prefix audit.
            for name in () if mounted else old:
                assert np.array_equal(
                    new[name][: s.routes[k]["tick"] * 4 + 1],
                    old[name][: s.routes[k]["tick"] * 4 + 1],
                )
                assert np.array_equal(new[name][-1], old[name][-1])
            for variant, q in [("base", old), ("trial", new)]:
                w = world(q, s.b)
                h, wrist = w[side + "Hand"]
                rot_world = h @ m[:3, :3]
                origin = wrist + h @ m[:3, 3]
                edge = origin + rot_world @ point
                fore = wrist - w[side + "LowerArm"][1]
                bending = np.degrees(
                    np.arccos(
                        np.clip(
                            (h[:, :, 1] * fore).sum(1) / np.linalg.norm(fore, axis=1),
                            -1,
                            1,
                        )
                    )
                )
                j = event * 4
                region = slice(j - 24, j + 24)
                speed = np.linalg.norm(np.gradient(edge, axis=0), axis=1) * 120
                d = edge[j + 8] - edge[j - 8]
                rel = d - (q["hip"][j + 8] - q["hip"][j - 8])
                path = np.gradient(edge, axis=0)[j]
                direction = path / np.linalg.norm(path)
                low = origin[:, 1] + (rot_world[:, 1] @ vertices.T).min(1)
                hand = matrix(q[side + "Hand"])[::4]
                step = np.degrees(
                    Rotation.from_matrix(hand[1:] @ tr(hand[:-1])).magnitude()
                )
                rec = report.setdefault(k, {}).setdefault(side, {})
                rec[variant] = dict(
                    tick=event,
                    delta=d.round(4).tolist(),
                    relative=rel.round(4).tolist(),
                    speeds=speed[j - 16 : j + 17 : 8].round(2).tolist(),
                    peak_tick=float(speed[region].argmax() / 4 + event - 6),
                    floor_mm=round(float(low[region].min() * 1000), 1),
                    floor_take_mm=round(float(low.min() * 1000), 1),
                    angle=round(float(bending.max()), 1),
                    max_step=round(float(step.max()), 1),
                    axis_dot=round(float(rot_world[j, :, 1] @ direction), 3),
                    edge_dot=round(float(rot_world[j, :, 2] @ direction), 3),
                )
    assert len(report) == 32 and len(dots) == 384
    for k, v in report.items():
        for side, test in v.items():
            a = test["trial"]
            speeds = a["speeds"]
            assert speeds[0] < speeds[1] < speeds[2] > speeds[3] > speeds[4], (
                k,
                side,
                speeds,
            )
            assert (
                a["delta"][1] > 0.6
                and abs(a["axis_dot"]) < 0.4
                and a["floor_take_mm"] > 0
            ), (k, side, a)
            assert (a["edge_dot"] if "axe_1h" in k else -a["edge_dot"]) > 0.75, (
                k,
                side,
                a,
            )
    print(len(report), "rising branches", len(dots), "forward mounts", flush=True)
    if skin:
        skin_samples(s, assets, out)
    (out / "result.json").write_text(
        json.dumps(dict(mounts=len(dots), min_grip=min(dots), clips=report), indent=1),
        encoding="utf8",
    )


def skin_samples(s, assets, out):
    """Screen changed weapons, excluding each gripping hand, on eight representative branches."""
    import json
    from motion812_blades_check import fk, skin_mesh, linear, triangle, crossing, test
    from motion810_blades import Weapons

    names, x, _, _, faces, joints, weights = skin_mesh(s.d, s.a)
    skin = linear(names, x, joints, weights)
    bones = np.array(names)[joints[np.arange(len(joints)), weights.argmax(1)]]
    keep = {}
    for side in ("Right", "Left"):
        hand = np.isin(
            bones,
            [
                n
                for n in names
                if n.startswith(side)
                and any(
                    part in n
                    for part in ("Hand", "Index", "Little", "Middle", "Ring", "Thumb")
                )
            ],
        )
        keep[side] = faces[~hand[faces].any(1)]
    report = {}
    for name in (
        "axe_1h_rise",
        "axe_1h_roll_backward",
        "axe_1h_jump_backward",
        "dual_rise",
        "dual_jump_backward_short",
        "sword_shield_guard_sneak_rise",
        "sword_1h_rise",
        "dagger_wand_1h_rise",
    ):
        k = "chr_atk_" + name
        events = s.clips[k]["extras"]["events30"]
        ticks = sorted(
            {
                e + d
                for e in events
                for d in (
                    range(-13, 11)
                    if name.startswith("axe")
                    else (-10, -7, -5, -2, 0, 2, 4, 7, 10)
                )
            }
        )
        ids = np.array(ticks) * 4
        track = s.track(k)
        row = dict(s.menu[k], clip=k, held=track["held"])
        tools = {
            side: triangle(Weapons.part(assets, row, side)) for side, _ in wielders(row)
        }
        if row["stem"] in ("axe_1h", "sword_shield_guard"):
            tools["Left"] = triangle(s.kit(530)["parts"]["shield"])
        result = report[k] = dict(ticks=ticks)
        for label, source in (("base", s.read(k)), ("trial", s.edits[k])):
            raw = {key: values[ids] for key, values in source.items()}
            flags = result[label] = {}
            frames, delta = fk(s.d, s.a, raw)
            for i, tick in enumerate(ticks):
                pts = skin @ np.stack([delta[n][i, :3].T for n in names]).reshape(-1, 3)
                counts = {}
                pair = []
                for side, geo in tools.items():
                    prefix = "left_" if side == "Left" else ""
                    transform = (
                        frames[side + "Hand"][i]
                        @ np.array(track[prefix + "mount"]).reshape(4, 4).T
                    )
                    A, P = transform[:3, :3], transform[:3, 3]
                    if side == "Right" or row["family"] == "dual":
                        c = crossing((pts - P) @ A, keep[side], geo)
                        if c:
                            counts[side + "_body"] = int(c)
                    pair.append(geo @ A.T + P)
                if len(pair) == 2:
                    c = test(*pair)
                    if c:
                        counts["pair"] = int(c)
                if counts:
                    flags[tick] = counts
        print(name, result["base"], result["trial"], flush=True)
    (out / "contact.json").write_text(json.dumps(report, indent=1), encoding="utf8")


if __name__ == "__main__":
    import motion820_stage as p

    s = p.c.Study(p.STAGE)
    apply(s)
    import sys

    from motion821_stage import STAGE

    audit(s, "--skin" in sys.argv, STAGE if "--mounted" in sys.argv else None)
