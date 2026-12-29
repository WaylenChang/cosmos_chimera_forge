"""Measurements on world-space support vertices, in mm and degrees."""

import sys
import numpy as np
from measure328 import read
from stage427 import release


def norm(x):
    return np.linalg.norm(x, axis=-1)


def unit(x):
    return x / np.maximum(1e-9, norm(x)[..., None])


def pct(x):
    return np.round(np.percentile(x, [5, 50, 95, 100]), 2)


def analyze(folder, detail=False):
    d = read(folder, "result")
    a = d["snapshots"]
    cut = np.array(a[0]["cut"]) * 1000
    print(d["summary"], [(p["side"], p["name"], p.get("trim")) for p in a[0]["panels"]])
    print(
        "cut gaps",
        norm(cut[0] - cut[1])[::4].round(1),
        "lengths",
        norm(np.diff(cut, axis=1)).sum(1).round(1),
    )
    grid = np.array([[p["grid"] for p in r["panels"]] for r in a]) * 1000
    arm = (
        np.array([r["joints"] for r in a])[
            :, [int(p["side"] == "Right") for p in a[0]["panels"][::2]]
        ]
        * 1000
    )
    hips = np.array([r["hips"] for r in a]) * 1000
    print("border gap max", 1000 * max(p["gap"] for r in a for p in r["panels"]))
    for k, r in enumerate(a):
        if k and not r["j"]:
            step = norm(
                np.diff(
                    grid[k - 1 : k + 1, :, :, -2] - hips[k - 1 : k + 1, None, None],
                    axis=0,
                )
            )
            print(
                k,
                r["clip"],
                r["actor"] == a[k - 1]["actor"],
                "switch wrist,lip max",
                norm(
                    np.diff(
                        arm[k - 1 : k + 1, :, 2] - hips[k - 1 : k + 1, None], axis=0
                    )
                ).round(1),
                step.max().round(1),
            )
    assert np.isfinite(grid).all()
    for clip in dict.fromkeys(r["clip"] for r in a):
        ids = [k for k, r in enumerate(a) if r["clip"] == clip]
        g = grid[ids]
        lip = g[:, :, :, -2]
        vec = np.diff(lip, axis=2)
        t = unit(vec)
        bend = np.degrees(np.arccos((t[:, :, 1:] * t[:, :, :-1]).sum(-1).clip(-1, 1)))
        gap = norm(lip[:, ::2] - lip[:, 1::2])
        maxidx = np.unravel_index(bend.argmax(), bend.shape)
        print(
            clip,
            "r32",
            pct(gap[:, :, 32]),
            "edge worst/face",
            pct(bend.max(-1)),
            maxidx,
            "length error",
            pct(abs(norm(vec).sum(-1) - norm(np.diff(cut, axis=1)).sum(1))),
        )
        print(
            "median gaps",
            np.median(gap, axis=(0, 1))[::4].round(1),
            "peak bends",
            np.round(bend.max((0, 1)), 0),
        )
        j = arm[ids]
        elbow = j[:, :, 1]
        forward = unit(j[:, :, 2] - elbow)
        local = lip.reshape(len(ids), 2, 2, 41, 3) - elbow[:, :, None, None, :]
        dist = (local * forward[:, :, None, None, :]).sum(-1)
        radial = norm(local - dist[..., None] * forward[:, :, None, None, :])
        print(
            "fore-axis / radius",
            np.median(dist, axis=(0, 1, 2))[::4].round(1),
            np.median(radial, axis=(0, 1, 2))[::4].round(1),
        )
        if detail:
            i, f, r = maxidx
            print("worst", ids[i], f, r + 1, "joints", j[i, f // 2].round(2))
            print("x,y,z relative elbow, along, radial,loft,turn")
            print(
                np.column_stack(
                    [
                        local[i, f // 2, f % 2],
                        dist[i, f // 2, f % 2],
                        radial[i, f // 2, f % 2],
                        gap[i, f // 2],
                        np.r_[0, bend[i, f], 0],
                    ]
                ).round(1)
            )


if __name__ == "__main__":
    analyze(release.BASE / sys.argv[1], len(sys.argv) > 2)
