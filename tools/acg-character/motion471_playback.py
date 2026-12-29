"""Sample GLB LINEAR quaternion playback at 120 Hz in the local forearm system."""

import csv
import numpy as np
from scipy.spatial.transform import Rotation as R, Slerp
from motion471_palm import (
    OUT,
    STAGE,
    MODEL,
    NAMES,
    read,
    clips,
    rig,
    SIDES,
    check,
    axis_rotation,
)
from motion432_extra import unit


def compare(doc, arr):
    order, inv, _ = rig(doc, arr)
    rows = []
    for k, t, data in clips(doc, arr, order):
        if k not in NAMES:
            continue
        patch = np.load(OUT / (k + ".npz"))
        samples = np.linspace(t[0], t[-1], 4 * (len(t) - 1) + 1)

        def slerp(q):
            return Slerp(t, R.from_quat(q))(samples)

        for side in SIDES:
            arm, fore, hand = [side + r for r in ["UpperArm", "LowerArm", "Hand"]]
            if fore not in patch:
                continue
            a, f, h = [
                R.from_matrix(np.linalg.inv(inv[v])[:3, :3]) for v in [arm, fore, hand]
            ]
            centre = doc["nodes"][order[hand][0]]["translation"]
            axis = unit(np.tile(f.apply(centre), (len(samples), 1)))
            before = slerp(data[fore, "rotation"])
            after = slerp(patch[fore])
            shift = (
                np.linalg.norm(before.apply(centre) - after.apply(centre), axis=1)
                * 1000
            )
            row = dict(
                clip=k,
                side=side,
                n=len(t),
                max_sub_mm=float(shift.max()),
                frame=float(shift.argmax() / 4),
            )
            for prefix, X, Y in [
                ("old", before, slerp(data[hand, "rotation"])),
                ("new", after, slerp(patch[hand])),
            ]:
                _, roll = axis_rotation(a * X * f.inv(), axis)
                swing, twist = axis_rotation(f * Y * h.inv(), axis)
                for name, raw in [
                    ("roll", roll),
                    ("swing", swing.magnitude()),
                    ("axial", twist),
                ]:
                    row[prefix + "_" + name] = float(np.rad2deg(abs(raw).max()))
            check(shift.max() < 1.5, "sub-frame offset")
            print(
                k,
                side,
                round(shift.max(), 3),
                round(row["new_roll"], 2),
                round(row["new_swing"], 2),
            )
            rows.append(row)
    with (OUT / "playback.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    _, doc, arr = read(STAGE / MODEL)
    compare(doc, arr)
