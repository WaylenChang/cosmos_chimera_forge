"""Amemori 810. Turn the two weapon edges into the roll and gather both legs.

Use the room809c source manifest and the matching live rig. The full cuts own
the start, air and landing slices. No changes to the flight or event clocks.
"""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"

from motion809_dual import (
    ART,
    ROOT,
    FULL,
    SEGMENTS,
    SIDES,
    HANDS,
    arm,
    profile,
    fk,
    matrix,
    quat,
    m,
    np,
    mix,
    rot,
    ramp,
    curve,
    read,
    write,
)
from motion809_dual_check import geometry, tools

STAGE = ART / "astraArt18/fitting/motion809c"
OUT = ART / "motion810/wheel"


def load():
    pins = read(STAGE / "809.json")["inputs"]
    for name, tag in ((m.MODEL, "90488b25"), ("studio.js", "303c084a")):
        assert pins[name].startswith(tag) and m.digest(STAGE / name) == pins[name]
    _, doc, a = m.read(STAGE / m.MODEL)
    return doc, a


def sources():
    rows = {}
    for r in read(ROOT / "room809c/trial.json"):
        if r.get("baseClip", r["clip"]) in (FULL, *SEGMENTS):
            path = ART / "motion809" / r["folder"] / r["file"]
            assert m.digest(path) == r["source"]
            rows[r["clip"]] = r, path
    assert len(rows) == 8
    return rows


def tuck(q, b, f):
    # Both ankles come under the seat together, with a slight left-right
    # stagger in hip flexion. Open again before taking the landing load.
    weight = ramp(f, 13, 21) - ramp(f, 37, 45)
    pulse = np.sin(np.pi * (f - 21).clip(0, 16) / 8) ** 2
    for side, sign in SIDES:
        hip = -83 + 5 * sign - 4 * pulse
        knee = 122 - sign * 2 + 5 * pulse
        pointed = 24 + 4 * pulse
        parent = "Hips"
        for bone, degrees in (
            ("UpperLeg", hip),
            ("LowerLeg", knee),
            ("Foot", pointed),
            ("Toes", f * 0),
        ):
            name = side + bone
            goal = b[parent][:3, :3].T @ rot("x", degrees) @ b[name][:3, :3]
            q[name] = quat(mix(matrix(q[name]), goal, weight))
            parent = name


def wheel(q, doc, a):
    b = profile(doc, a)
    f = q["time"] * 30
    # Load briefly before each forward strike, accelerate through its last
    # quarter, then absorb the hit without stopping the motion or the solver.
    # Both half-turns share one phase function.
    delay = curve(
        (f - 21) % 8, {0: 0, 1: 0, 2: -1, 3: -3, 4: 0, 5: 1, 6: 1, 7: 0, 8: 0}
    )
    delay[(f < 21) | (f > 37)] = 0
    q["Hips"] = quat(rot("x", delay) @ matrix(q["Hips"]))
    tuck(q, b, f)

    nodes, delta = fk(doc, a, q)
    blend = ramp(f, 13, 21) - ramp(f, 37, 44)
    z = f * 0
    # The socket centre is a palm-depth ahead of the wrist. Sweep the arms
    # back by half the offset, keeping the wrist nearly straight. Both shafts point
    # radially outward. Local Z is the cutting edge / striking face. It must
    # follow the tangent, not the axle. Keep a degree of elbow compliance.
    for p, side in HANDS:
        elbow = b[side + "LowerArm"][:3, 3]
        reach = sum(
            np.linalg.norm(b[side + bone][:3, 3] - elbow)
            for bone in ("UpperArm", "Hand")
        )
        correction = np.degrees(np.arcsin(abs(q[p + "mount"][1, 3]) / (2 * reach)))
        sign = dict(SIDES)[side]
        arm(
            q,
            b,
            nodes[side + "Shoulder"][:, :3, :3],
            side,
            sign * (90 + correction) + z,
            -0.5 + z,
            1 + z,
            -90 + z,
            90 + correction + z,
            blend,
            delta["Hips"][:, :3, :3],
        )

    nodes, _ = fk(doc, a, q)
    for p, side in HANDS:
        tool = nodes[side + "Hand"] @ q[p + "mount"]
        q[p + "rotation"] = tool[:, :3, :3]
        q[p + "origin"] = tool[:, :3, 3]


def inspect(q, r, doc, a, mesh):
    rep = geometry(r, q, doc, a, mesh)
    assert not rep["pairs"] and min(rep["floor"].values())[0] > 0
    n, _ = fk(doc, a, q)
    air = slice(84, 149)
    for p, side in HANDS:
        basis = q[p + "rotation"][air]
        basis = basis / np.linalg.norm(basis, axis=1, keepdims=True)
        shaft = basis[:, :, 1]
        edge = basis[:, :, 2]
        root = q[p + "origin"][air, 0]
        # A whole blade centre plane, not just the tip, follows the wheel.
        normal = np.cross(shaft, edge)
        knee = n[side + "LowerLeg"][air, :3, 3]
        ankle = n[side + "Foot"][air, :3, 3]
        joint = n[side + "UpperLeg"][air, :3, 3]
        flex = np.linalg.norm(ankle - joint, axis=-1)
        info = rep[side + "_wheel"]
        info.update(
            axial_spread_m=float(np.ptp(root)),
            axial_position_m=float(root.mean()),
            min_plane_alignment=float(normal[:, 0].min()),
            min_tangent_alignment=float(
                np.sum(np.cross([1, 0, 0], shaft) * edge, 1).min()
            ),
            ankle_to_hip_m=[float(flex.min()), float(flex.max())],
            knee_reach_m=float(np.linalg.norm(knee - joint, axis=-1).mean()),
        )
        assert info["elbow_deg"] < 1.01 and max(flex) < 0.39
        assert info["tilt_deg"] < 5.2 and info["radial_error_deg"] < 2.4
        assert info["min_plane_alignment"] > 0.99999 and np.ptp(root) < 1e-5
        assert info["min_tangent_alignment"] > 0.99999
    assert (
        abs(
            rep["Left_wheel"]["axial_position_m"]
            - rep["Right_wheel"]["axial_position_m"]
        )
        < 1e-5
    )
    for e in rep["events"]:
        assert e["speed"][3] == max(e["speed"]) and e["forward"][2] > 0.97
    return rep


def generate():
    doc, a = load()
    rows = sources()
    OUT.mkdir(parents=True, exist_ok=True)
    reports, output = {}, {}
    mesh = tools()
    for k in (FULL, FULL + "_short"):
        r, file = rows[k]
        q = dict(np.load(file))
        wheel(q, doc, a)
        reports[k] = inspect(q, r, doc, a, mesh)
        reports[k]["control"] = r["source"]
        print(k, reports[k]["peak"], reports[k]["Right_wheel"], flush=True)
        for src, (lo, hi) in {FULL: (0, r["frames"]), **SEGMENTS}.items():
            name = src + k[len(FULL) :]
            row, old = rows[name]
            part = {
                n: v if n.endswith("mount") else v[lo * 4 : hi * 4 + 1]
                for n, v in q.items()
            }
            with np.load(old) as original:
                part["time"] = original["time"]
                for field in ("time", "hip", "mount", "left_mount"):
                    assert np.array_equal(part[field], original[field])
            assert len(part["time"]) == 4 * row["frames"] + 1
            dest = OUT / row["file"]
            np.savez(dest, **part)
            output[name] = dict(row, folder=OUT.name, source=m.digest(dest))
    assert rows.keys() == output.keys()
    write(OUT / "geometry.json", reports)
    write(OUT / "trial.json", [output[k] for k in rows])


if __name__ == "__main__":
    generate()
