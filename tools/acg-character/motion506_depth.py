"""Localize upper-arm contact on the bind-space arm and estimate depth."""

from motion500_upper import (
    profile,
    read,
    SRC,
    OUT,
    CLIP,
    fk,
    prop,
    BASE,
    pose,
    skin_mesh,
    classify,
)
import numpy as np
from scipy.spatial import cKDTree
import json
from motion430_fist import crossing


def localize(folder, clip):
    _, doc, arr = read(SRC / "amemori_sumiha.glb")
    q = dict(np.load(folder / (clip + ".npz")))
    m, d = fk(doc, arr, q)
    bind = profile(doc, arr)
    data = skin_mesh(doc, arr)
    names, x, _, _, faces, j, w = data
    labels = np.asarray(names)[j[np.arange(len(j)), w.argmax(1)]]
    classes = np.array([classify(k) for k in labels])
    trunk = faces[(classes[faces] == "Trunk").any(1)]
    region = np.unique(trunk)
    out = {}
    for i in range(len(q["time"])):
        v, n, *_ = pose(q, d, data, i)
        tree = cKDTree(v[region])
        row = {}
        for s, sign in [("Left", 1), ("Right", -1)]:
            k = s + "UpperArm"
            along = (x[:, 0] - bind[k][0, 3]) * sign * 1000
            mask = (along > 63) & (labels == k)
            selected = faces[mask[faces].all(1)]
            a = v[selected]
            b = v[trunk]
            lo, hi = a.min(1), a.max(1)
            low, high = b.min(1), b.max(1)
            ac = (lo + hi) * 0.5
            bc = (low + high) * 0.5
            r1 = (hi - lo).max(1) * 0.5
            r2 = (high - low).max(1) * 0.5
            keep = ((hi >= low.min(0)) & (lo <= high.max(0))).all(1)
            if not keep.any():
                continue
            pick = ((high >= lo[keep].min(0)) & (low <= hi[keep].max(0))).all(1)
            if not pick.any():
                continue
            match = cKDTree(ac[keep]).sparse_distance_matrix(
                cKDTree(bc[pick]),
                r1[keep].max() + r2[pick].max(),
                p=np.inf,
                output_type="coo_matrix",
            )
            u = np.flatnonzero(keep)[match.row]
            t = np.flatnonzero(pick)[match.col]
            use = ((hi[u] >= low[t]) & (lo[u] <= high[t])).all(1)
            u, t = u[use], t[use]
            a1, b1 = a[u] * 1000, b[t] * 1000
            flag = crossing(a1, b1) | crossing(b1, a1)
            if not flag.any():
                continue
            crossing_verts = selected[u[flag]].ravel()
            bounds = along[crossing_verts]
            zz = x[trunk[t[flag]].ravel()]
            allarm = np.flatnonzero(mask & (along <= bounds.max() + 1))
            dist, idx = tree.query(v[allarm])
            depth = ((v[region[idx]] - v[allarm]) * n[region[idx]]).sum(1) * 1e3
            worst = allarm[depth.argmax()]
            row[s] = dict(
                pairs=int(flag.sum()),
                along_mm=[round(float(bounds.min()), 1), round(float(bounds.max()), 1)],
                max_plane_mm=round(float(depth.max()), 1),
                max_at_mm=round(float(along[worst]), 1),
                torso_bind_xyz_mm=np.array([zz.min(0), zz.max(0)]).round(4).tolist(),
            )
        if row:
            out[i] = row
    print(clip, flush=True)
    for s in ("Left", "Right"):
        print(
            s,
            [
                (i, r[s]["along_mm"][1], r[s]["max_plane_mm"])
                for i, r in out.items()
                if s in r
            ],
            flush=True,
        )
    return out


if __name__ == "__main__":
    result = {
        CLIP: localize(OUT, CLIP),
        prop.CLIP: localize(BASE / "motion493/body", prop.CLIP),
    }
    (BASE / "motion506/depth.json").write_text(
        json.dumps(result, indent=2), encoding="utf8"
    )
