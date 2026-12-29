"""Resolve upper-arm axial twist without disturbing native hand and elbow transforms."""

import json
import sys
import numpy as np
import motion671_verify as verify
import motion671_report as report
from motion671_climb import R, OUT, CLIP, SIDES, continuous, fk, plane, unit
from motion652_check import live

STUDY = OUT / "hinge"


def correct():
    doc, arr, inv, q, patch = verify.load()
    control = q | patch
    m, d = fk(doc, arr, control)
    for s in SIDES:
        a, b, c = [s + k for k in ["UpperArm", "LowerArm", "Hand"]]
        axis = unit(m[b][:, :3, 3] - m[a][:, :3, 3])
        _, off = plane(m, inv, s)
        # Limit the lateral residual to six degrees while sharing twist with the forearm.
        axial = R.from_rotvec(axis * np.radians(off - 6 * np.tanh(off / 18))[:, None])
        parent = R.from_matrix(m[s + "Shoulder"][:, :3, :3])
        twist = parent.inv() * axial * parent
        u = R.from_quat(patch[a])
        upper = twist * u
        lower = upper.inv() * u * R.from_quat(patch[b])
        patch[a] = continuous(upper.as_quat()).astype("<f4")
        patch[b] = continuous(lower.as_quat()).astype("<f4")
    after, _ = fk(doc, arr, q | patch)
    err = max(
        float(np.linalg.norm(after[k][:, :3, 3] - v[:, :3, 3], axis=1).max())
        for k, v in m.items()
        if k in control
    )
    print(
        [
            k
            for k, v in m.items()
            if np.linalg.norm(after[k][:, :3, 3] - v[:, :3, 3], axis=1).max() > 1e-5
        ]
    )
    assert err < 5e-7
    print("native position difference metres", err, flush=True)
    STUDY.mkdir(exist_ok=True)
    np.savez(STUDY / (CLIP + ".npz"), **patch)


def measure():
    doc, arr, inv, q, patch = verify.load()
    original = dict(np.load(OUT / (CLIP + ".npz")))
    angles = {}
    for key, data in [("control", original), ("hinge", patch)]:
        world, delta = fk(doc, arr, live(q | data, 16))
        if key == "control":
            control = world
        angles[key] = {}
        for s in SIDES:
            w = world[s + "Hand"][:, :3, 3]
            gap = np.linalg.norm(w - control[s + "Hand"][:, :3, 3], axis=1)
            flex, off = plane(world, inv, s)
            angles[key][s] = dict(
                maximum_wrist_shift_mm=1000 * float(gap.max()),
                exchange_wrist_shift_mm=1000 * float(gap[30 * 16 : 37 * 16 + 1].max()),
                max_elbow_plane_deg=float(np.abs(off).max()),
                max_elbow_step_deg=float(np.max(abs(np.diff(off)))),
                min_flex_deg=float(flex.min()),
                max_flex_deg=float(flex.max()),
            )
    print(angles, flush=True)
    (STUDY / "elbow.json").write_text(json.dumps(angles, indent=2) + "\n")


if __name__ == "__main__":
    if "solve" in sys.argv:
        correct()
    verify.OUT = report.OUT = STUDY
    if "solve" in sys.argv:
        measure()
    if "keys" in sys.argv:
        verify.review(1, False, True)
    if "views" in sys.argv:
        verify.review(1, True, False)
    if "dense" in sys.argv:
        verify.review(4, False, False)
    if "summary" in sys.argv:
        report.compare()
