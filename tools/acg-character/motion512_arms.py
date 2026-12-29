"""Exact candidate-filtered upper arm / core crossing tests at every 512 key."""

import json
import numpy as np
from scipy.spatial import cKDTree
from motion430_fist import crossing
from motion434_screen import fk, skin_mesh
from motion512_body import OUT, SRC, read, CLIPS, prop, check


def contact(v, left, right, x):
    # AABB rejection followed by Chebyshev-radius broad phase. Triangles
    # sharing a vertex form the physical shoulder seam and are excluded.
    lo, hi = (v[left].min(axis=(0, 1)), v[left].max(axis=(0, 1)))
    for j in range(3):
        coords = v[right, j]
        right = right[(coords.min(1) <= hi[j]) & (coords.max(1) >= lo[j])]
        if not len(right):
            return []
    aa, bb = v[left], v[right]
    amin, amax = aa.min(1), aa.max(1)
    bmin, bmax = bb.min(1), bb.max(1)
    a, b = (amin + amax) / 2, (bmin + bmax) / 2
    dist = ((amax - amin).max(1) + (bmax - bmin).max()) * 0.5 + 1e-9
    ids = cKDTree(b).query_ball_point(a, dist, p=np.inf)
    i = np.repeat(np.arange(len(ids)), [len(row) for row in ids])
    if not len(i):
        return []
    j = np.concatenate([r for r in ids if r])
    ok = ((amin[i] <= bmax[j]) & (bmin[j] <= amax[i])).all(1)
    i, j = i[ok], j[ok]
    ok = ~(left[i, :, None] == right[j, None, :]).any((1, 2))
    i, j = i[ok], j[ok]
    hit = crossing(aa[i] * 1000, bb[j] * 1000) | crossing(bb[j] * 1000, aa[i] * 1000)
    return [
        round(float(z), 2) for z in (np.abs(x[left[i[hit]], 0]).mean(1) - 0.137) * 1000
    ]


def run():
    _, doc, arr = read(SRC / "amemori_sumiha.glb")
    names, x, n, c, faces, j, w = skin_mesh(doc, arr)
    labels = np.asarray(names)[j[np.arange(len(j)), w.argmax(1)]]
    core = np.isin(labels, ["Hips", "Spine", "Chest", "UpperChest", "Neck", "Head"])
    body = faces[core[faces].any(1)]
    sides = ["Left", "Right"]
    arms = {s: faces[(labels[faces] == s + "UpperArm").any(1)] for s in sides}
    fingers = {
        (s, d): np.flatnonzero(np.char.startswith(labels, s + d))
        for s in sides
        for d in ["Thumb", "Index", "Middle", "Ring", "Little"]
    }
    # Smaller weighted vertex blocks keep memory bounded across concurrent scans.
    batches = []
    for k, b in enumerate(names):
        ids, slot = np.nonzero(j == k)
        if not len(ids):
            continue
        keep = w[ids, slot] > 0
        sub = ids[keep]
        if not len(sub):
            continue
        check(len(sub) == len(set(sub)), "Duplicate skin influence")
        batches.append(
            (
                b,
                sub,
                w[sub, slot[keep], None] * np.column_stack([x[sub], np.ones(len(sub))]),
            )
        )
    result = {}
    for clip in CLIPS:
        q = dict(np.load(OUT / (clip + ".npz")))
        _, delta = fk(doc, arr, q)
        rows = []
        for i in range(len(q["time"])):
            v = np.zeros_like(x, dtype=float)
            for name, sub, weighted in batches:
                v[sub] += np.einsum("nj,ij->ni", weighted, delta[name][i, :3])
            local = (v - q["origin"][i]) @ q["rotation"][i]
            row = {s: contact(v, arms[s], body, x) for s in sides}
            row["digit_to_shaft_radial_mm"] = {
                s + d: round(
                    float(
                        (
                            np.linalg.norm(local[ids][:, [0, 2]], axis=1).min()
                            - prop.GRIP
                        )
                        * 1000
                    ),
                    4,
                )
                for (s, d), ids in fingers.items()
            }
            rows.append(row)
        result[clip] = rows
        print(
            clip,
            {
                s: (
                    sum(bool(r[s]) for r in rows),
                    max((z for r in rows for z in r[s]), default=0),
                )
                for s in sides
            },
            rows[0]["digit_to_shaft_radial_mm"],
            flush=True,
        )
    (OUT.parent / "arms.json").write_text(json.dumps(result, indent=1), encoding="utf8")


if __name__ == "__main__":
    run()
