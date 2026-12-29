"""Targeted contact groups across table and floor retrieval."""

import json
import numpy as np
from motion462_ground import pack as floor
from motion462_verify import pack as table, pose, OUT
from scipy.spatial import cKDTree
from motion430_fist import crossing


def overlap(v, a, lab, b):
    def sparse(faces):
        verts = v[faces]
        lo = verts.min(1)
        hi = verts.max(1)
        return lo, hi, (lo + hi) * 0.5, np.max(hi - lo) * 0.5

    lo, hi, center, rad = sparse(a)
    upper, lower, d, rad2 = sparse(b)
    i = np.flatnonzero(((hi >= upper.min(0)) & (lo <= lower.max(0))).all(1))
    if not len(i):
        return {}
    j = np.flatnonzero(((lower >= lo[i].min(0)) & (upper <= hi[i].max(0))).all(1))
    if not len(j):
        return {}
    pairs = cKDTree(center[i]).sparse_distance_matrix(
        cKDTree(d[j]), rad + rad2, p=np.inf, output_type="coo_matrix"
    )
    ii = i[pairs.row]
    jj = j[pairs.col]
    ok = ((lo[ii] <= lower[jj]) & (upper[jj] <= hi[ii])).all(1)
    if not ok.any():
        return {}
    p = a[ii[ok]]
    q = b[jj[ok]]
    hits = crossing(v[p] * 1000, v[q] * 1000) | crossing(v[q] * 1000, v[p] * 1000)
    u, n = np.unique(lab[p[hits, 0]], return_counts=True)
    return {str(k): int(c) for k, c in zip(u, n)}


def run(source, frames):
    q, delta, data = source()
    names, x, n, c, faces, j, w = data
    lab = np.asarray(names)[j[np.arange(len(j)), w.argmax(1)]]

    def matching(words):
        return faces[np.isin(lab[faces], words).any(1)]

    legs = matching(["LeftUpperLeg", "LeftLowerLeg", "RightLowerLeg", "RightUpperLeg"])
    trunk = matching(["UpperChest", "Chest", "Neck", "Head"])
    arms = matching(
        [
            k
            for k in names
            if any(
                t in k
                for t in (
                    "Hand",
                    "Thumb",
                    "Middle",
                    "Index",
                    "Ring",
                    "Little",
                    "LowerArm",
                    "UpperArm",
                )
            )
        ]
    )
    distal = matching(
        [
            k
            for k in names
            if any(
                t in k
                for t in (
                    "Hand",
                    "Thumb",
                    "Middle",
                    "Index",
                    "Ring",
                    "Little",
                    "LowerArm",
                )
            )
        ]
    )
    checks = [
        ("legs_arm", legs, arms),
        ("torso_forearm", trunk, distal),
        ("chest_leg", trunk, legs),
    ]
    report = {}
    for i in frames:
        v = pose(q, delta, data, i)[0]
        for k, a, b in checks:
            hits = overlap(v, a, lab, b)
            if hits:
                report.setdefault(k, {})[i] = hits
    print({k: list(v) for k, v in report.items()}, flush=True)
    return dict(samples=list(frames), crossings=report)


if __name__ == "__main__":
    for kind, source, frames in [
        ("floor", floor, range(83)),
        ("table", table, range(74)),
    ]:
        (OUT / (kind + "_sparse.json")).write_text(
            json.dumps(run(source, frames), indent=2), encoding="utf8"
        )
