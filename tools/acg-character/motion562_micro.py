"""Optional synchronized rigid focus for the 30 Hz arc comparison."""

import json
import numpy as np
from scipy.spatial.transform import Rotation as R, Slerp
from scipy.spatial import ConvexHull
from motion562_body import ARC, OUT, BASE, SRC, read, check, prop, unit
from motion562_clearance import handgap
from motion430_fist import surface, deform
from motion434_screen import fk


def run():
    _, doc, arr = read(SRC / "amemori_sumiha.glb")
    seq = dict(np.load(OUT / f"{ARC}_34.npz"))
    core = json.loads((BASE / "motion429/rig.json").read_bytes())["core"]
    key = np.arange(34)
    t = np.arange(33 * 16 + 1) / 16
    dense = {b: Slerp(key, R.from_quat(seq[b]))(t).as_quat() for b in core}
    dense["hip"] = np.stack([np.interp(t, key, v) for v in seq["hip"].T], axis=1)
    dense["time"] = t / 30
    m, d = fk(doc, arr, dense)
    ideal = Slerp(key, R.from_matrix(seq["rotation"]))(t).as_matrix()
    actual = []
    for side, s in [("Left", 1), ("Right", -1)]:
        w, r = prop.palm(s)
        center = np.array([0.0, prop.LEFT * s, 0.0])
        actual.append(
            m[side + "Hand"][:, :3, 3]
            + d[side + "Hand"][:, :3, :3] @ (r.T @ (center - w))
        )
    a, b = actual
    shaft = unit(a - b)
    x = unit(np.cross(shaft, ideal[:, :, 2]))
    M = np.stack([x, shaft, np.cross(x, shaft)], axis=2)
    o = 0.5 * (a + b)
    # Preserve every reference key exactly, including the FX trigger.
    check(np.max(abs(M[::16] - seq["rotation"])) < 1e-5, "Axis")
    check(np.max(abs(o[::16] - seq["origin"])) < 1e-6, "Center")
    o[::16] = seq["origin"]
    M[::16] = seq["rotation"]
    out = OUT.parent / "arc_compare_240hz.npz"
    values = dict(time=dense["time"][::2], origin=o[::2], rotation=M[::2])
    M = Slerp(t[::2], R.from_matrix(values["rotation"]))(t).as_matrix()
    o = np.stack([np.interp(t, t[::2], a) for a in values["origin"].T], axis=1)
    xy = prop.geometry()[0][:96][:, [0, 2]]
    hull = ConvexHull(xy)
    prism = xy[hull.vertices], hull.equations[:, :2]
    report = {
        "body": ARC + "_34.npz",
        "prop": out.name,
        "sample_hz": 480,
        "samples": len(t),
    }
    for side in ("Left", "Right"):
        faces, _, groups, bases = surface(doc, arr, side)
        mm = []
        count = 0
        for i in range(len(t)):
            v = deform(groups, {k: d[k][i] for k in groups}, len(bases)) * 0.001
            gap, hits = handgap((v - o[i]) @ M[i], faces, prism)
            mm.append(gap)
            count += int(hits > 0)
        report[side] = {"min_radial_mm": min(mm), "samples_with_hits": count}
    print(report)
    (OUT.parent / "arc_comparison.json").write_text(
        json.dumps(report, indent=2), encoding="utf8"
    )
    check(
        all(report[s]["samples_with_hits"] == 0 for s in ("Left", "Right")),
        "Do not use comparison helper",
    )
    np.savez(out, **values)


if __name__ == "__main__":
    run()
