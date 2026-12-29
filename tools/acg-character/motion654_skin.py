"""Check separated skin regions during the pull on 428. Ignore contiguous joint seams."""

import json
import numpy as np
from scipy.spatial import cKDTree
from motion654_body import NAME, OUT, h
from motion654_check import load, crossing


def compare(v, f, g):
    x, y = v[f], v[g]
    lo = x.min(1)
    hi = x.max(1)
    a = y.min(1)
    b = y.max(1)
    centers = (a + b) * 0.5
    other = cKDTree(centers)
    mid = (lo + hi) * 0.5
    gap = float(other.query(mid)[0].min() * 1000.0)
    radius = (hi - lo).max(axis=1) * 0.5 + float((b - a).max() * 0.5)
    hits = other.query_ball_point(mid, radius, p=np.inf)
    counts = np.array(list(map(len, hits)))
    if counts.sum() == 0:
        return gap, 0
    ii = np.repeat(np.arange(len(x)), counts)
    jj = np.concatenate(hits).astype(np.int32)
    keep = ((lo[ii] <= b[jj]) & (hi[ii] >= a[jj])).all(1)
    if not keep.any():
        return gap, 0
    s = x[ii[keep]] * 1000
    t = y[jj[keep]] * 1000
    return gap, int((crossing(s, t) | crossing(t, s)).sum())


def run():
    d, w, skin, f, labels, q, xyz, rot = load(NAME)
    arm = {
        s: f[
            np.char.startswith(labels.astype(str), s + "Hand")
            | np.char.startswith(labels.astype(str), s + "LowerArm")
            | np.isin(labels, [s + i + j for i in h.DIGITS for j in h.LINKS])
        ]
        for s in ("Left", "Right")
    }
    trunk = f[
        np.isin(
            labels,
            [
                "Head",
                "Neck",
                "Chest",
                "Spine",
                "UpperChest",
                "Hips",
                "LeftUpperLeg",
                "RightUpperLeg",
            ],
        )
    ]
    groups = [
        ("arms", arm["Right"], arm["Left"]),
        ("left", arm["Left"], trunk),
        ("right", arm["Right"], trunk),
    ]
    out = {g: {"min_center_mm": 1e3, "crossings": {}} for g, x, y in groups}
    for k in range(30):
        v = skin(k * 16)
        for g, x, y in groups:
            gap, n = compare(v, x, y)
            out[g]["min_center_mm"] = min(gap, out[g]["min_center_mm"])
            if n:
                out[g]["crossings"][k] = n
    print(out)
    (OUT.parent / "arm_contact.json").write_text(
        json.dumps(out, indent=2), encoding="utf8"
    )


if __name__ == "__main__":
    run()
