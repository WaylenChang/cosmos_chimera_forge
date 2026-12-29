"""808 sword and shield. Reauthor striking arcs in place on the fitted 807B rig."""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
from motion807_shield import (
    ART,
    OUT as BEFORE,
    read,
    write,
    digest,
    rig,
    fk,
    old,
    np,
    parts,
)
from scipy.spatial.transform import Rotation, Slerp
from scipy.interpolate import PchipInterpolator

SRC = ART / "astraArt18/fitting/motion807b"
TRIAL = ART / "motion797/room807b/trial.json"
OUT = ART / "motion808/shield"


def load():
    pins = read(SRC / "807.json")["inputs"]
    for name, prefix in (("studio.js", "924da69c"), ("amemori_sumiha.glb", "37fb9a76")):
        assert pins[name].startswith(prefix) and digest(SRC / name) == pins[name]
    return rig.read(SRC / "amemori_sumiha.glb")[1:]


def pulse(t, a, b, c):
    """Smooth attack and release. Avoid a kink where the sample clock rejoins."""
    u = np.where(t <= b, (t - a) / (b - a), (c - t) / (c - b)).clip(0, 1)
    return u * u * (3 - 2 * u)


def action(src, r):
    q = {k: v.copy() for k, v in src.items()}
    t = np.arange(len(q["time"])) / 4 - r["event"]
    swipe = r.get("baseClip", r["clip"]).endswith(("_sweep", "_dash"))
    airborne = r.get("mode") == "jump"
    weight = 0.86 if r["held"] == "axe" else 1.0
    # The shield clears before the chest, the sword shoulder trails the turn and
    # the hand catches up over the last two ticks. Never advance the pelvis.
    clear = pulse(t, -9, -4.75, -0.75)
    coil = pulse(t, -8, -3.7, -0.4)
    snap = pulse(t, -3.5, -1, 0)
    for bone in (
        "Spine",
        "Chest",
        "UpperChest",
        *(
            s + b
            for s in ("Left", "Right")
            for b in ("Shoulder", "UpperArm", "LowerArm", "Hand")
        ),
    ):
        if bone.startswith("Left"):
            shift = 0.44 * clear
            recoil = 0.48
        elif bone.startswith("Right"):
            delay = {
                "Shoulder": 0.28,
                "UpperArm": 0.49,
                "LowerArm": 0.57,
                "Hand": 0.64,
            }[bone[5:]]
            shift = weight * (-delay * coil + (0.045 if swipe else 0.13) * snap)
            recoil = 0.17
        else:
            shift = 0.13 * clear
            recoil = 0.34
        # Start releasing from the locked pose sooner on the planted cuts.
        # Keep the leg-driven compensation of jumping and moving attacks.
        if not r.get("mode"):
            shift += (1.68 + recoil) * pulse(t, 0, 2.45, 8.5)
        else:
            shift += recoil * pulse(t, 0, 3.5, 8.5)
        changed = shift != 0
        assert np.diff(t + shift).min() > 0
        rot = Rotation.from_quat(src[bone])
        curve = Slerp(t, rot)
        values = curve((t + shift)[changed])
        if bone == "RightHand":
            # Give under load in the direction the wrist came from, then
            # unwind it. The attachment stays rigid in the hand throughout.
            rebound = (curve(0).inv() * curve(-1)).as_rotvec()
            rebound /= max(np.linalg.norm(rebound), 1e-7)
            amount = np.radians(1.25 if airborne else 1.85 if swipe else 1.55)
            response = PchipInterpolator(
                [0, 1.25, 2.25, 3.75, 5.5], [0, 1, 0.55, 0.16, 0]
            )(t[changed].clip(0, 5.5))
            values = values * Rotation.from_rotvec(response[:, None] * amount * rebound)
        v = values.as_quat()
        v[(v * src[bone][changed]).sum(1) < 0] *= -1
        q[bone][changed] = v
        assert np.array_equal(q[bone][~changed], src[bone][~changed])
    return q


def metrics(q, r, heads):
    v = next(iter(heads[r.get("variant", r["held"])].values()))
    plate = old.vertices("shield")
    tip = q["rotation"] @ v[v[:, 1].argmax()] + q["origin"]
    e = r["event"]
    speed = old.norm(np.diff(tip[::4], axis=0)) * 30
    speed_plate = old.norm(np.diff(q["left_origin"][::4], axis=0)) * 30
    low = (q["rotation"][:, 1] @ v.T).min(1) + q["origin"][:, 1]
    shield = (q["left_rotation"][:, 1] @ plate.T).min(1) + q["left_origin"][:, 1]
    jump = {
        k: float(
            np.degrees(
                (
                    Rotation.from_quat(v[:-1]).inv() * Rotation.from_quat(v[1:])
                ).magnitude()
            ).max()
        )
        for k, v in q.items()
        if k[0].isupper()
    }
    bone = max(jump, key=jump.get)
    return dict(
        tip=speed[e - 8 : e + 12].tolist(),
        shield=speed_plate[e - 8 : e + 12].tolist(),
        floor=[float(low.min()), float(shield.min())],
        bone=bone,
        maxDegrees=jump[bone],
        snap=float(speed[e - 2 : e].mean() / speed[e - 6 : e - 3].mean()),
        contact=tip[e * 4].tolist(),
    )


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    d, a = load()
    heads = parts((SRC / "studio.js").read_text("utf8"))
    rows, checks = [], {}
    for r in read(TRIAL):
        k = r["clip"]
        if (
            not (k.startswith("chr_atk_") and r["folder"] == "shield" and r["shield"])
            or "_spin" in k
        ):
            continue
        p = BEFORE / r["file"]
        assert digest(p) == r["source"]
        src = dict(np.load(p))
        q = action(src, r)
        nodes, _ = fk(d, a, q)
        for side, prefix in (("Left", "left_"), ("Right", "")):
            world = nodes[side + "Hand"] @ q[prefix + "mount"]
            q[prefix + "rotation"] = world[:, :3, :3]
            q[prefix + "origin"] = world[:, :3, 3]
        for n, v in q.items():
            if n in ("hip", "Hips", "Root", "time", "mount", "left_mount") or any(
                s in n
                for s in (
                    "Leg",
                    "Foot",
                    "Toes",
                    "Thumb",
                    "Index",
                    "Ring",
                    "Middle",
                    "Little",
                )
            ):
                assert np.array_equal(src[n], v)
            if n not in ("mount", "left_mount"):
                assert (
                    np.max(
                        np.abs(
                            src[n][[0, r["event"] * 4, -1]] - v[[0, r["event"] * 4, -1]]
                        )
                    )
                    < 1e-8
                )
        before, after = (metrics(data, r, heads) for data in (src, q))
        print(
            k,
            np.round(after["tip"][3:13], 2),
            round(before["snap"], 2),
            round(after["snap"], 2),
            after["bone"],
            round(after["maxDegrees"], 2),
            np.round(after["floor"], 4),
            flush=True,
        )
        checks[k] = dict(before=before, after=after, control=r["source"])
        path = OUT / r["file"]
        np.savez(path, **q)
        rows.append(dict(r, source=digest(path)))
    assert len(rows) == len(checks) == 18
    write(OUT / "checks.json", checks)
    for k, item in checks.items():
        m = item["after"]
        assert min(m["floor"]) > 0 and m["maxDegrees"] < 15, k
        assert 0 < m["tip"][8] < m["tip"][7] * 0.15, k
    write(OUT / "trial.json", rows)


if __name__ == "__main__":
    main()
