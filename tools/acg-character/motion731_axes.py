"""Check the 428 bind-axis rolls and 120 Hz local changes in the current candidate."""

import csv
import json
import numpy as np
from scipy.spatial.transform import Rotation as R
from motion731_body import h, read, SRC, evidence, OUT, sha256, require
from motion430_free import axis_rotation
from motion431_legs import profile


def run():
    raw, d, a = read(SRC)
    require(sha256(raw).hexdigest() == h.MODEL, "bind")
    bind = profile(d, a)
    history = {}
    records = []
    for k, c in evidence().items():
        n = c["frames"]
        files = [OUT / "body" / (k + f"_{count}.npz") for count in [n, 4 * n - 3]]
        history[k] = {f.name: sha256(f.read_bytes()).hexdigest() for f in files}
        q = dict(np.load(files[1]))
        for s in h.SIDES:
            up, lo, hand = [s + name for name in ["UpperArm", "LowerArm", "Hand"]]
            axis = h.unit(bind[hand][:3, 3] - bind[lo][:3, 3])
            u = h.unit(bind[lo][:3, 3] - bind[up][:3, 3])

            def delta(p, b):
                return (
                    R.from_matrix(bind[p][:3, :3])
                    * R.from_quat(q[b])
                    * R.from_matrix(bind[b][:3, :3]).inv()
                )

            elbow = delta(up, lo)
            wrist = delta(lo, hand)
            _, roll = axis_rotation(elbow, axis)
            bend, twist = axis_rotation(wrist, axis)
            f = elbow.apply(axis)
            flex = np.arccos((f @ u).clip(-1, 1))
            radial = elbow.apply([0.0, 0.0, 1.0])
            angle = np.arctan2(
                np.sum(np.cross(-u, radial) * f, axis=1),
                radial @ (-u) + (f @ u) * np.sum(radial * f, axis=1),
            )
            rec = {"id": k, "side": s}
            for key, val in {
                "forearm": roll,
                "wrist_swing": bend.magnitude(),
                "wrist_twist": twist,
                "flex": flex,
                "plane": angle * (1 if s == "Left" else -1),
            }.items():
                v = np.degrees(val)
                rec[key + "_min"] = v.min()
                rec[key + "_max"] = v.max()
                rec[key + "_peak_30"] = np.argmax(abs(v)) / 4
                assert np.all(np.isfinite(v))
            records.append(rec)
        print(
            k,
            [
                [
                    round(z[g], 1)
                    for g in (
                        "forearm_min",
                        "forearm_max",
                        "wrist_swing_max",
                        "plane_min",
                        "plane_max",
                    )
                ]
                for z in records[-2:]
            ],
        )
    with (OUT / "axes.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)
    (OUT / "hashes.json").write_text(json.dumps(history, indent=2))


if __name__ == "__main__":
    run()
