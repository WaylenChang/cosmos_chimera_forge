"""Mounted locomotion using the actual 809C skeleton and socket tracks."""

import os

os.environ["ROOM809"] = "809c"
import motion809_stage as src
import motion807_heavy as h
from motion809_heavy import arms, fit
from motion809_support import swing, unit
from motion797_floor import fk, hull
from motion797_travel import quat, matrix, rot, tr, mv
from scipy.spatial.transform import Rotation
from motion809_stage import read, write, m, np, group, digest

OUT = src.HOME.with_name("motion810") / "travel"
SIDES = h.SIDES


def load():
    js = (src.STAGE / "studio.js").read_text("utf8")
    pins = read(src.META)["inputs"]
    assert all(digest(src.STAGE / k) == pins[k] for k in ["studio.js", m.MODEL])
    _, doc, a = m.read(src.STAGE / m.MODEL)
    b = h.source.b = h.b = h.profile(doc, a)
    actions = read(src.OUT / "menu.json")["actions"]
    groups = {}
    for clip in doc["animations"]:
        k = clip["name"]
        row = actions.get(k)
        if (
            not row
            or not k.startswith("chr_adv_")
            or row["mode"] not in ("walk", "run")
            or row["family"] == "unarmed"
        ):
            continue
        tag = row["camera"]
        if tag not in groups:
            groups[tag] = group(js, tag)[2]
        g = groups[tag]
        track = g["tracks"][k]
        q = {}
        for ch in clip["channels"]:
            tar = ch["target"]
            key = (
                doc["nodes"][tar["node"]]["name"]
                if tar["path"] == "rotation"
                else "hip"
            )
            sam = clip["samplers"][ch["sampler"]]
            q[key] = a(sam["output"]).astype(float)
            q["time"] = a(sam["input"]).ravel().astype(float)
        n = (len(q["time"]) - 1) // 4
        assert len(clip["channels"]) == 54 and np.allclose(
            q["time"], np.arange(n * 4 + 1) / 120
        )
        q["time"] = np.arange(n * 4 + 1) / 120
        held = "bow" if tag == 446 else track.get("held", "prop")
        row = dict(
            row,
            clip=k,
            folder="travel",
            file=k + ".npz",
            template=k,
            frames=n,
            source_frames=n,
            held=held,
            events=clip.get("extras", {}).get("events30", []),
            event=0,
        )
        yield b, row, q, g, track


def tilt(p):
    return np.degrees(np.arctan2(p[:, 2], p[:, 1]))


def straight(q, b):
    # Share the existing inclination from the pelvis to the neck. Solve in
    # the sagittal projection so shoulder yaw and stride are independent.
    f = fk(q, b)
    pitch = tilt(f["Neck"][1] - q["hip"])
    parent = matrix(q["Root"])
    for key, child in zip(
        ("Hips", "Spine", "Chest", "UpperChest", "Neck"),
        ("Spine", "Chest", "UpperChest", "Neck", "Head"),
    ):
        angle = tilt(f[child][1] - f[key][1])
        target = pitch if key != "Neck" else 0.60 * pitch + 0.40 * angle
        old = f[key][0]
        new = rot("x", target - angle) @ old
        q[key] = quat(tr(parent) @ new)
        if key == "Hips":
            # Hinge around the line joining the two sockets, even during
            # roll/yaw. The original world-space foot paths stay intact.
            hinge = old @ (b["Hips"][:3, :3].T @ np.array([1.0, 0.0, 0.0]))
            link = f["Spine"][1] - q["hip"]
            theta = np.radians(target - angle)
            for _ in range(6):
                bend = Rotation.from_rotvec(hinge * theta[:, None]).as_matrix()
                theta += np.radians(target - tilt(mv(bend, link)))
            new = bend @ old
            q[key] = quat(tr(parent) @ new)
            for s in SIDES:
                name = s + "UpperLeg"
                q[name] = quat(tr(new) @ old @ matrix(q[name]))
        if key == "UpperChest":
            A = new @ tr(old)
        parent = new
    q["Head"] = quat(tr(parent) @ f["Head"][0])
    after = fk(q, b)
    delta = after["UpperChest"][1] - mv(A, f["UpperChest"][1])
    error = np.abs(pitch - tilt(after["Neck"][1] - q["hip"])).max()
    assert error < 1e-5
    return A, delta, dict(pitch=float(pitch.mean()), error=float(error))


def lower_elbows(q, b):
    # Choose the downward/outward solution about each shoulder-wrist axis.
    # A constrained pole keeps the upper arm alongside the moving ribcage.
    chest = fk(q, b)["UpperChest"][0] @ b["UpperChest"][:3, :3].T
    normal = chest[:, :, 2]
    stats = {}
    for s in SIDES:
        pose = fk(q, b, s)
        C, U, F, H = [
            pose[s + j][0] for j in ("Shoulder", "UpperArm", "LowerArm", "Hand")
        ]
        a, e, w = [pose[s + j][1] for j in ("UpperArm", "LowerArm", "Hand")]
        sign = 1 if s == "Left" else -1
        axis = unit(w - a)
        center = axis * ((e - a) * axis).sum(1, keepdims=True)
        radius = h.lengths(e - a - center)
        p = unit(mv(chest, np.broadcast_to([sign * 1.18, -0.60, 0.13], a.shape)))
        p = unit(p - axis * (p * axis).sum(1, keepdims=True))
        tangent = np.cross(axis, p)
        # Minimize forward displacement in the torso frame on the IK circle.
        alpha = np.zeros(len(w))
        for _ in range(8):
            v = p * np.cos(alpha[:, None]) + tangent * np.sin(alpha[:, None])
            slope = np.sum(normal * np.cross(axis, v) * radius, 1)
            residual = np.sum(normal * (center + v * radius), 1) - 0.05
            alpha -= np.clip(
                (residual * slope + 0.018 * alpha) / (0.018 + slope * slope),
                -0.18,
                0.18,
            )
        elbow = (
            a
            + center
            + radius * (p * np.cos(alpha[:, None]) + tangent * np.sin(alpha[:, None]))
        )
        # Rotate the two links together. The wrist takes up the remaining roll.
        turn = h.basis(elbow - a, w - elbow) @ tr(h.basis(e - a, w - e))
        q[s + "UpperArm"] = quat(tr(C) @ turn @ U)
        q[s + "LowerArm"] = quat(tr(turn @ U) @ turn @ F)
        q[s + "Hand"] = quat(tr(turn @ F) @ H)
        observed = fk(q, b, s)
        assert abs(observed[s + "Hand"][1] - w).max() < 1e-6
        stats[s] = [
            round(float(x), 4)
            for x in (
                np.max(elbow[:, 1] - a[:, 1]),
                np.max(abs(((elbow - a) * normal).sum(1))),
            )
        ]
    return stats


def heavy(q, b, r, g, t, A, delta):
    from motion809_heavy import floor

    w = r["held"]
    n = len(q["time"])
    a = np.array(t["pose"])
    a = a[:: (len(a) - 1) // (n - 1)]
    q["rotation"] = A @ matrix(a[:, 3:])
    q["origin"] = mv(A, a[:, :3]) + delta
    v = hull(g["parts"][w])
    old = matrix(a[:, 3:])[:, :, 1]
    if w in ("spear", "banner"):
        # Keep the point forward, trail the butt beside the back hip.
        axis = unit(np.c_[0.54 * old[:, 0], old[:, 1] - 0.045, old[:, 2]])
        shift = [-0.013, 0.0, -0.045]
    else:
        axis = unit(
            np.c_[
                old[:, 0] * 0.45,
                old[:, 1],
                -np.sqrt(
                    np.maximum(0.15, 1 - old[:, 1] ** 2 - (old[:, 0] * 0.45) ** 2)
                ),
            ]
        )
        shift = [-0.025, -0.005, -0.035]
    change = swing(q["rotation"][:, :, 1], axis)
    grip = sum(p[2] for p in arms(q).values()) / 2
    fit(
        q,
        change @ q["rotation"],
        grip + mv(change, q["origin"] - grip) + shift,
        cap=0.359,
    )
    floor(q, r, v)
    low = h.elevation(q, v).min()
    assert low > -0.0001, (r["clip"], low)
    report = lower_elbows(q, b)

    def side(x):
        return float(np.degrees(np.arctan2(abs(x[:, 0]), abs(x[:, 2]))).mean())

    return dict(
        azimuth=[side(old), side(q["rotation"][:, :, 1])], floor=float(low), arms=report
    )


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    audit = {}
    for b, r, q, g, t in load():
        k = r["clip"]
        before = {s: h.leg(q, s)[0] for s in SIDES}
        A, delta, report = straight(q, b)
        for side in SIDES:
            assert np.max(abs(h.leg(q, side)[0] - before[side])) < 1e-6
        if r["family"] == "heavy":
            report.update(heavy(q, b, r, g, t, A, delta))
            print(k, report, flush=True)
        elif r["family"] == "mobile":
            q.update(
                idx=np.arange(len(q["time"])), frame=A, delta=delta, rate=np.array(1)
            )
        else:
            for prefix, side in [("", "Right"), ("left_", "Left")]:
                name = prefix + "mount"
                if name not in t:
                    continue
                q[name] = np.array(t[name]).reshape(4, 4).T
                R, p = fk(q, b, side)[side + "Hand"]
                q[prefix + "origin"] = p + R @ q[name][:3, 3]
                q[prefix + "rotation"] = R @ q[name][:3, :3]
        jumps = {
            name: float(
                np.degrees(
                    Rotation.from_matrix(tr(matrix(a[:-1])) @ matrix(a[1:]))
                    .magnitude()
                    .max()
                )
            )
            for name, a in q.items()
            if name[0].isupper()
        }
        report["largestStep"] = max(jumps.items(), key=lambda pair: pair[1])
        audit[k] = report
        dst = OUT / r["file"]
        np.savez(dst, **q)
        rows.append(dict(r, source=digest(dst)))
    assert len(rows) == 84, len(rows)
    write(OUT / "trial.json", rows)
    write(OUT / "audit.json", audit)
    print(
        "Updated",
        len(rows),
        "worst step",
        max((v["largestStep"][1], k) for k, v in audit.items()),
    )


if __name__ == "__main__":
    build()
