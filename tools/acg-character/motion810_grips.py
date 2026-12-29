"""Check the mounted forward-grip convention at every authored melee key."""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"

import argparse
from collections import Counter
import numpy as np
from scipy.ndimage import gaussian_filter1d, minimum_filter1d
from scipy.spatial.transform import Rotation as R

from motion810_wheel import OUT, ROOT, STAGE, profile, read, write, m, load
from motion794_mobile import group
from motion797_floor import fk
from motion797_travel import matrix, tr, mv, quat, rot
import motion807_heavy as h

HOME = OUT.parent
RESULT = HOME / "grips"


def pose(doc, a, clip):
    q = {}
    for channel in clip["channels"]:
        target = channel["target"]
        key = (
            doc["nodes"][target["node"]]["name"]
            if target["path"] == "rotation"
            else "hip"
        )
        pair = clip["samplers"][channel["sampler"]]
        q[key] = a(pair["output"]).astype(float)
        t = a(pair["input"]).ravel().astype(float)
        assert np.allclose(t, q.setdefault("time", t), atol=1e-6), clip["name"]
    return q


def tool(q, track):
    p = np.asarray(track["pose"])
    step, rem = divmod(len(p) - 1, len(q["time"]) - 1)
    assert not rem and step in (1, 2)
    q.update(rotation=matrix(p[::step, 3:]), origin=p[::step, :3])


def unit(x):
    return x / np.linalg.norm(x, axis=-1, keepdims=True)


def inspect(q, b, nodes, side, target, engaged):
    f = fk(q, b, side)
    H, W = f[side + "Hand"]
    axis = unit(target)
    index, little = [
        np.asarray(nodes[side + k + "Proximal"]["translation"])
        for k in ("Index", "Little")
    ]
    sign = np.sum((H @ unit(index - little)) * axis, axis=1)
    sign = sign[engaged]
    flex = []
    for finger in ("Index", "Middle", "Ring", "Little"):
        for bone in ("Proximal", "Intermediate", "Distal"):
            name = side + finger + bone
            rest = R.from_quat(nodes[name]["rotation"]).as_matrix()
            direction = (rest.T @ matrix(q[name]))[:, :, 1]
            flex.append(np.degrees(np.arctan2(-direction[:, 2], direction[:, 1])))
    flex = np.asarray(flex)[:, engaged]
    bend = np.degrees(
        np.arccos(
            np.clip(np.sum(H[:, :, 1] * unit(W - f[side + "LowerArm"][1]), 1), -1, 1)
        )
    )
    return dict(
        gripped_keys=int(engaged.sum()),
        min_knuckle_dot=float(sign.min()),
        max_knuckle_dot=float(sign.max()),
        reversed_keys=int((sign < 0).sum()),
        min_flexion_degrees=float(np.min(flex)),
        inverted_joint_keys=int((np.array(flex) < -0.001).sum()),
        max_wrist_degrees=float(bend.max()),
        mean_wrist_degrees=float(bend.mean()),
    )


def audit(tag):
    stage = STAGE.with_name("motion" + tag)
    pins = read(stage / ("809.json" if tag == "809c" else "810.json"))["inputs"]
    for name in (m.MODEL, "studio.js"):
        assert m.digest(stage / name) == pins[name]
    js = (stage / "studio.js").read_text("utf8")
    _, doc, a = m.read(stage / m.MODEL)
    b = profile(doc, a)
    actions = read(ROOT / ("room" + tag) / "menu.json")["actions"]
    revised = {
        r["clip"]: r["folder"] for r in read(ROOT / ("room" + tag) / "trial.json")
    }
    nodes = {n["name"]: n for n in doc["nodes"] if "name" in n}
    clips = {c["name"]: c for c in doc["animations"]}
    result, groups = {}, {}
    counts = Counter()
    for k, r in actions.items():
        family = r["family"]
        if (
            family not in ("heavy", "shield", "dual")
            and r["stem"] != "sickle_chain_throw"
        ):
            continue
        camera = r["camera"]
        if camera not in groups:
            groups[camera] = group(js, camera)[2]
        t = groups[camera]["tracks"][k]
        q = pose(doc, a, clips[k])
        if "pose" in t:
            tool(q, t)
        row = result[k] = dict(held=t["held"], keys=len(q["time"]), hands={})
        for prefix, side in (("", "Right"), ("left_", "Left")):
            if prefix and family not in ("heavy", "dual"):
                continue
            if "rotation" in q:
                shaft = q["rotation"][:, :, 1]
            else:
                T = np.asarray(t[prefix + "mount"]).reshape(4, 4).T
                shaft = fk(q, b, side)[side + "Hand"][0] @ T[:3, 1]
            engaged = np.ones(len(q["time"]), dtype=bool)
            if revised.get(k) == "slap" and side == "Left":
                f = q["time"] * 30
                engaged = (f <= 1.25 + 1e-5) | (f >= 26 - 1e-5)
            s = inspect(q, b, nodes, side, shaft, engaged)
            row["hands"][side] = s
            counts["hand_keys"] += len(q["time"])
            counts["engaged_keys"] += s["gripped_keys"]
            counts["released_keys"] += int((~engaged).sum())
            counts["hands"] += 1
            counts["reversed_hands"] += int(s["reversed_keys"] > 0)
            counts["inverted_hands"] += int(s["inverted_joint_keys"] > 0)
            if s["reversed_keys"] or s["inverted_joint_keys"]:
                print(k, side, s["reversed_keys"], s["inverted_joint_keys"])
    summary = dict(counts, clips=len(result))
    print(summary, flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    write(
        OUT / ("grips-" + tag + ".json"),
        dict(
            source=pins[m.MODEL],
            player=pins["studio.js"],
            summary=summary,
            clips=result,
        ),
    )
    return result


def angle(u, v):
    return np.degrees(np.arccos(np.clip((unit(u) * unit(v)).sum(1), -1, 1)))


def correct(r, q, b):
    """Turn the fingers around the same point on the handle without stretching."""
    result = {}
    shaft = q["rotation"][:, :, 1]
    for side, sign in (("Left", 1), ("Right", -1)):
        pose = fk(q, b, side)
        C, U, F, H = [
            pose[side + j][0] for j in ("Shoulder", "UpperArm", "LowerArm", "Hand")
        ]
        A, E, W = [pose[side + j][1] for j in ("UpperArm", "LowerArm", "Hand")]
        dots = sign * (H[:, :, 0] * shaft).sum(1)
        if dots.min() > 0.99:
            continue
        assert dots.max() < -0.99, (r["clip"], side)
        # The palm centre is the projection of the wrist onto the handle.
        # Preserve its depth and station along the shaft. Flip the grip in
        # hand space, balancing rotation about the handle against arm reach.
        off = mv(tr(H), q["origin"] - W)
        off[:, 0] = 0.0
        P = W + mv(H, off)
        fore = unit(W - E)
        beta = np.arctan2(-off[:, 2], off[:, 1])
        v = mv(tr(H), fore)
        desired = np.arctan2(v[:, 2], np.maximum(v[:, 1], 0.3))
        upper = h.lengths(E - A)
        lower = h.lengths(W - E)
        lever = mv(tr(H), P - A)
        radius = h.lengths(off)
        # Limit the roll using the intersection of the grip circle and reach sphere.
        cap = np.maximum(h.lengths(W - A), upper + lower - 0.002)
        cos_limit = (h.lengths(lever) ** 2 + radius**2 - cap**2) / (
            2 * radius * np.maximum(h.lengths(lever[:, 1:]), 1e-9)
        )
        limits = np.arccos(np.clip(cos_limit[:, 0], -1, 1))
        centre = np.arctan2(lever[:, 2], lever[:, 1]) + beta
        centre = (centre + np.pi) % (2 * np.pi) - np.pi
        high = np.maximum(0.0, centre + limits)
        high[cos_limit[:, 0] <= -1] = np.pi
        turn = np.minimum(high, np.maximum(0.0, (desired + 2 * beta) * 0.87))

        # Avoid an abrupt swivel when the grip circle grazes the reach
        # sphere. A local minimum bounds every contributor to the blur.
        # The angle, not the solved contact, is smoothed.
        if r["clip"].endswith(("_walk", "_run", "_idle")):
            safe = minimum_filter1d(high[:-1], 13, mode="wrap")
            roll = gaussian_filter1d(
                np.minimum(safe, turn[:-1]), 2.4, radius=6, mode="wrap"
            )
            turn = np.r_[roll, roll[0]]
        elif not r["clip"].endswith("_ranged"):
            safe = minimum_filter1d(high, 13, mode="nearest")
            turn = gaussian_filter1d(
                np.minimum(safe, turn), 2.4, radius=6, mode="nearest"
            )
            if r["clip"].endswith("_whirlwind"):
                # One solution where repeat, entry and exit meet.
                seams = (
                    np.array(
                        [28, 52, 76]
                        if r["held"] in ("spear", "banner")
                        else [54, 81, 108]
                    )
                    * 4
                )
                minimum = turn[seams].min()
                for t in seams:
                    window = slice(t - 7, t + 8)
                    turn[window] -= (turn[t] - minimum) * np.cos(
                        np.linspace(-np.pi / 2, np.pi / 2, 15)
                    ) ** 2
                turn = np.maximum(0, turn)
        goal = H @ rot("x", np.degrees(turn - 2 * beta)) @ np.diag([-1.0, 1.0, -1.0])
        wrist = P - mv(goal, off)
        d = wrist - A
        length = h.lengths(d)
        assert (upper + lower - length).min() > -1e-6, (
            r["clip"],
            side,
            (upper + lower - length).min(),
        )
        pole = mv(h.align(W - A, d), E - A)
        pole = unit(pole - unit(d) * (pole * unit(d)).sum(1, keepdims=True))
        reach = (upper**2 + length**2 - lower**2) / (2 * length)
        elbow = A + reach * unit(d) + np.sqrt(np.maximum(0, upper**2 - reach**2)) * pole
        swing = h.basis(elbow - A, wrist - elbow) @ tr(h.basis(E - A, W - E))
        # Transfer the pronation to the forearm. An isolated 180 degree
        # wrist twist would collapse the skin and leave the wrong palm normal.
        link = b[side + "LowerArm"][:3, :3].T @ (
            b[side + "Hand"][:3, 3] - b[side + "LowerArm"][:3, 3]
        )
        forearm = h.align(goal @ link, wrist - elbow) @ goal
        q[side + "UpperArm"] = quat(tr(C) @ swing @ U)
        q[side + "LowerArm"] = quat(tr(swing @ U) @ forearm)
        q[side + "Hand"] = quat(tr(forearm) @ goal)
        hand, point = fk(q, b, side)[side + "Hand"]
        delta = h.lengths(point + mv(hand, off) - P)
        assert delta.max() < 1e-5
        assert (sign * (hand[:, :, 0] * shaft).sum(1)).min() > 0.999
        bend = angle(hand[:, :, 1], wrist - elbow)
        old = angle(H[:, :, 1], W - E)
        step = max(
            np.degrees(
                (
                    R.from_quat(q[side + key][:-1]).inv()
                    * R.from_quat(q[side + key][1:])
                ).magnitude()
            ).max()
            for key in ("UpperArm", "LowerArm", "Hand")
        )
        result[side] = dict(
            max_palm_error_mm=float(delta.max() * 1000),
            wrist_degrees_before=[float(old.mean()), float(old.max())],
            wrist_degrees_after=[float(bend.mean()), float(bend.max())],
            max_elbow_shift_mm=float(h.lengths(elbow - E).max() * 1000),
            max_local_step_deg=float(step),
        )
    return result


def targets():
    for stem in (
        "sword_2h",
        "axe_hammer_2h",
        "axe_2h",
        "staff_2h",
        "scythe",
        "spear_2h",
        "banner_2h",
    ):
        for suffix in ("", "_start", "_loop", "_finish"):
            yield "chr_atk_" + stem + "_whirlwind" + suffix
    for stem in ("spear_2h", "banner_2h"):
        for prefix, action in (
            ("atk", "front"),
            ("atk", "ranged"),
            ("adv", "jump"),
            ("adv", "run"),
            ("adv", "walk"),
            ("wpn", "idle"),
        ):
            yield "chr_" + prefix + "_" + stem + "_" + action
    yield "chr_atk_spear_2h_dash"


def overlay(rows):
    doc, a = load()
    b = profile(doc, a)
    clips = {c["name"]: c for c in doc["animations"]}
    js = (STAGE / "studio.js").read_text("utf8")
    menu = read(ROOT / "room809c/menu.json")["actions"]
    merged = {r["clip"]: r for r in rows}
    replacements = []
    report = {}
    RESULT.mkdir(parents=True, exist_ok=True)
    groups = {}
    for k in targets():
        clip = clips[k]
        if k in merged:
            r = merged[k]
            file = HOME / r["folder"] / r["file"]
            assert m.digest(file) == r["source"]
            q = dict(np.load(file))
            r = dict(r, grip_source=r["source"], grip_parent=r["folder"])
        else:
            q = pose(doc, a, clip)
            c = menu[k]
            tag = c["camera"]
            if tag not in groups:
                groups[tag] = group(js, tag)[2]
            t = groups[tag]["tracks"][k]
            tool(q, t)
            events = clip.get("extras", {}).get("events30", [])
            r = dict(
                c,
                clip=k,
                frames=round(q["time"][-1] * 30),
                file=k + ".npz",
                template=k,
                events=events,
                event=events[0] if events else 0,
                held=t["held"],
                grip_parent="809c",
            )

        if "_whirlwind_" in k:
            name, phase = k.rsplit("_", 1)
            start, stop = (28, 76) if r["held"] in ("spear", "banner") else (54, 108)
            offset = 4 * {"start": 0, "loop": start, "finish": stop}[phase]
            window = slice(offset, offset + len(q["time"]))
            with np.load(RESULT / (name + ".npz")) as full:
                assert np.allclose(q["rotation"], full["rotation"][window])
                for side in report[name]:
                    for bone in ("UpperArm", "LowerArm", "Hand"):
                        key = side + bone
                        q[key] = full[key][window]
                        if phase == "loop":
                            assert np.allclose(
                                matrix(q[key])[0], matrix(q[key])[-1], atol=1e-5
                            ), (k, key)
            report[k] = dict(master=name, first_key=offset, count=len(q["time"]))
        else:
            report[k] = correct(r, q, b)
            assert report[k], k
        file = RESULT / r["file"]
        np.savez(file, **q)
        merged[k] = dict(r, folder=RESULT.name, source=m.digest(file))
        replacements.append(merged[k])
    assert len(replacements) == 41
    write(RESULT / "trial.json", replacements)
    write(RESULT / "report.json", report)
    return list(merged.values())


def channel_data(q, d, binary, c, row):
    from motion794_stage import channel_data as standard

    if row.get("grip_parent") != "809c":
        return standard(q, d, binary, c, row)
    # Keep original accessors' time samples for the native 240 Hz idle
    # and independent 120 Hz paths on the original throw.
    for ch in c["channels"]:
        t = ch["target"]
        key = d["nodes"][t["node"]]["name"] if t["path"] == "rotation" else "hip"
        s = c["samplers"][ch["sampler"]]
        ac = d["accessors"][s["input"]]
        view = d["bufferViews"][ac["bufferView"]]
        u = np.frombuffer(
            binary,
            dtype="<f4",
            count=ac["count"],
            offset=view.get("byteOffset", 0) + ac.get("byteOffset", 0),
        ).copy()
        assert np.allclose(u, q["time"], atol=1e-6)
        clock = m.append(d, binary, u)
        d["accessors"][clock].update(type="SCALAR", min=[0.0], max=[float(u[-1])])
        v = q[key].astype("<f4")
        slot = m.append(d, binary, v if key == "hip" else m.continuous(v))
        if key == "hip":
            d["accessors"][slot].update(
                type="VEC3", min=v.min(0).tolist(), max=v.max(0).tolist()
            )
        s.update(input=clock, output=slot)


def edit_track(row, t, q, js):
    from motion794_stage import edit_track as standard

    if row.get("grip_parent") == "809c":
        return t
    return standard(row, t, q, js)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("room", default="809c", nargs="?")
    args = parser.parse_args()
    if args.room == "overlay":
        overlay(
            [
                r
                for f in ("heavy", "travel", "blades", "wheel")
                for r in read(HOME / f / "trial.json")
            ]
        )
    else:
        audit(args.room)
