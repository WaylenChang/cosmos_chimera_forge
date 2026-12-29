"""Compare live hand poses on the bare 428 skin. Accessories and secondary drivers excluded."""

import json
import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation
from human_deformation import read
from motion434_screen import fk, skin_mesh
from motion430_fist import crossing
from motion429_rig import require
from motion445_stage import OUT, STAGE, MODEL, HANDS


def bounds(p):
    lo = p.min(1)
    hi = p.max(1)
    return lo, hi, (hi + lo) * 0.5, (hi - lo).max(1) * 0.5


def test(a, b):
    lo, hi, c, r = bounds(a)
    l2, h2, c2, r2 = bounds(b)
    m = np.flatnonzero(((hi >= l2.min(0)) & (lo <= h2.max(0))).all(1))
    if not len(m):
        return 0
    n = np.flatnonzero(((h2 >= lo[m].min(0)) & (l2 <= hi[m].max(0))).all(1))
    if not len(n):
        return 0
    pairs = cKDTree(c[m]).sparse_distance_matrix(
        cKDTree(c2[n]), r[m].max() + r2[n].max(), p=np.inf, output_type="coo_matrix"
    )
    i = m[pairs.row]
    j = n[pairs.col]
    keep = ((hi[i] >= l2[j]) & (lo[i] <= h2[j])).all(1)
    if not keep.any():
        return 0
    aa, bb = a[i[keep]] * 1000, b[j[keep]] * 1000
    return int((crossing(aa, bb) | crossing(bb, aa)).sum())


def classify(name):
    for side in ["Left", "Right"]:
        if name.startswith(side):
            tail = name[len(side) :]
            if tail.startswith(
                ("Hand", "Thumb", "Little", "Middle", "Index", "Ring", "LowerArm")
            ):
                return side
            if tail in ("UpperLeg", "LowerLeg"):
                return side + "Leg"
    if name in ["Head", "Neck"]:
        return "Head"
    if name in ["Hips", "Spine", "Chest", "UpperChest"]:
        return "Trunk"
    return ""


def deform_blocks(mats, j, w, x):
    # Keep the four-influence gather below 1.6 MiB per batch on the 428 surface.
    v = np.empty_like(x, dtype=np.result_type(mats, w, x))
    for start in range(0, len(x), 4096):
        span = slice(start, start + 4096)
        mm = np.einsum("ntij,nt->nij", mats[j[span]], w[span])
        v[span] = np.einsum("nij,nj->ni", mm[:, :, :3], x[span]) + mm[:, :, 3]
    return v


def analyze(d, a, parts, path):
    receipt = json.loads(path.read_bytes())
    frames = receipt["frames"]
    keys = list(frames[0]["joints"])
    g = {k: np.array([r["joints"][k] for r in frames]) for k in keys}
    q = {k: v[:, 3:] for k, v in g.items()}
    q.update(time=np.arange(len(frames)), hip=np.zeros((len(frames), 3)))
    m, delta = fk(d, a, q)
    keys.remove("Root")
    # Compare all 52 hip-relative centres up to the room's single rigid placement.
    target = np.stack([g[k][:, :3] - g["Hips"][:, :3] for k in keys], axis=1)
    actual = np.stack([m[k][:, :3, 3] - m["Hips"][:, :3, 3] for k in keys], axis=1)

    # Some fitted translations differ from the rest pose. Fit the view rotation
    # to rigid phalanges, then restore the exact observed joint translations.
    def spans(z):
        return np.stack(
            [
                z[:, i] - z[:, keys.index(k.replace("Distal", "Intermediate"))]
                for i, k in enumerate(keys)
                if "Distal" in k
            ],
            axis=1,
        )

    turn = Rotation.align_vectors(
        spans(target).reshape(-1, 3), spans(actual).reshape(-1, 3)
    )[0]
    shift = target @ turn.as_matrix() - actual
    names0 = [d["nodes"][i]["name"] for i in d["skins"][0]["joints"]]
    parent = {
        d["nodes"][i]["name"]: node["name"]
        for node in d["nodes"]
        if "name" in node
        for i in node.get("children", [])
        if "name" in d["nodes"][i]
    }
    for k in names0:
        p = k
        while p not in keys and p in parent:
            p = parent[p]
        if p in keys:
            delta[k][:, :3, 3] += shift[:, keys.index(p)]
    actual = spans(actual)
    target = spans(target)
    diff = np.linalg.norm(actual @ turn.as_matrix().T - target, axis=-1)
    worst = float(diff.max() * 1000)
    print(path.name, "FK error mm", round(worst, 4), "digit link", flush=True)
    require(worst < 0.1, "landmarks do not match")
    names, x, _, _, faces, j, w = parts
    tags = np.asarray(names)[j[np.arange(len(j)), w.argmax(1)]]
    lab = np.array([classify(k) for k in tags])
    groups = ["Left", "Right", "Head", "Trunk", "LeftLeg", "RightLeg"]
    idx = {k: faces[(lab[faces] == k).any(1)] for k in groups}
    checks = [(s, k) for s in groups[:2] for k in groups[2:]] + [("Left", "Right")]
    hits = {s + "-" + k: {} for s, k in checks}
    for i in range(len(frames)):
        mats = np.stack([delta[k][i, :3] for k in names])
        v = deform_blocks(mats, j, w, x)
        tri = {k: v[rows] for k, rows in idx.items()}
        for s, k in checks:
            n = test(tri[s], tri[k])
            if n:
                hits[s + "-" + k][i] = n
    print({k: v for k, v in hits.items() if v}, flush=True)
    return dict(digit_span_mm=worst, frames=len(frames), crossings=hits)


if __name__ == "__main__":
    _, d, a = read(STAGE / MODEL)
    parts = skin_mesh(d, a)
    store = OUT / "focus"
    for path in sorted((store / "views").glob("chr_*.json")):
        for name, folder in [("445", store), ("432", HANDS)]:
            dst = store / (name + "_" + path.name)
            if dst.exists():
                continue
            report = analyze(d, a, parts, folder / "views" / path.name)
            dst.write_text(json.dumps(report, indent=2))
