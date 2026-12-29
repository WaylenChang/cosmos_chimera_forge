"""Compare saved actors in rig space. No old take enters the solve."""

import numpy as np
import csv
from motion654_body import NAME, OUT, require
import motion654_check as trial
import motion625_check as control


def compare():
    rows = []
    for n, checker in [(625, control), (654, trial)]:
        data, w, skin, f, labels, q, xyz, rot = checker.load(NAME)
        if n == 625:
            prev = data
        else:
            require(set(data) == set(prev), "Fields")
            for key in ["mount", "left_mount", "time"]:
                require(np.array_equal(prev[key], data[key]), key)
        length = np.linalg.norm(np.diff(data["nodes"], axis=1), axis=2).sum(1)
        for k in range(30):
            i = 16 * k
            row = dict(
                study=n,
                frame=k,
                length_m=round(length[4 * k], 4),
                pitch_deg=round(np.degrees(np.arcsin(data["aim"][4 * k, 1])), 2),
            )
            for j in [
                "Hips",
                "Head",
                "LeftUpperArm",
                "LeftLowerArm",
                "LeftHand",
                "RightUpperArm",
                "RightLowerArm",
                "RightHand",
            ]:
                row[j] = " ".join(
                    str(x) for x in np.round(w[j][i, :3, 3] * 1000).astype(int)
                )
            for s in ["Right", "Left"]:
                A, E, W = [w[s + t][i, :3, 3] for t in ("UpperArm", "LowerArm", "Hand")]
                a, b = A - E, W - E
                row[s + "_elbow_deg"] = round(
                    np.degrees(
                        np.arccos(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))
                    ),
                    2,
                )
            rows.append(row)
        print(n, "max post-impact cord increase mm", np.diff(length[40:]).max() * 1000)
    with (OUT.parent / "comparison.csv").open("w", encoding="utf8", newline="") as fp:
        writer = csv.DictWriter(fp, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    for r in rows:
        if r["frame"] in [7, 10, 18, 20, 29]:
            print(
                *[
                    r[k]
                    for k in [
                        "study",
                        "frame",
                        "length_m",
                        "pitch_deg",
                        "Hips",
                        "RightLowerArm",
                        "Left_elbow_deg",
                        "Right_elbow_deg",
                    ]
                ]
            )


if __name__ == "__main__":
    compare()
