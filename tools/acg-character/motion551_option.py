"""Optional local abduction only. The unchanged 428 file stays authoritative."""

from motion551_audit import (
    NAME,
    SOURCE,
    OUT,
    h,
    read,
    order_all,
    require,
    R,
    hand,
    surface,
    pairs,
    sk,
    Image,
    ImageDraw,
    sha256,
)
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree
import numpy as np
import json


def original(doc, arr):
    order, inv, patch = h.rig(doc, arr)
    order_all(doc, order)
    _, t, tr = next(v for v in h.clips(doc, arr, order) if v[0] == NAME)
    w = h.pose(doc["nodes"], order, tr, len(t))
    return order, inv, patch, t, tr, w


def nudge(w, order, tr, degrees):
    k = "LeftUpperArm"
    p = order[k][1]
    # Minimal-change outward swing in the plane of the wrist and +X.
    axis = np.cross(w["LeftHand"][:, :3, 3] - w[k][:, :3, 3], [1.0, 0, 0])
    delta = R.from_rotvec(sk.unit(axis) * np.radians(degrees)[:, None])
    par = R.from_matrix(w[p][:, :3, :3])
    q = (par.inv() * delta * par * R.from_quat(tr[k, "rotation"])).as_quat()
    q[np.sum(q * tr[k, "rotation"], axis=1) < 0] *= -1
    q[degrees == 0] = tr[k, "rotation"][degrees == 0]
    return q


def reach(v, tri):
    # Project the actual thigh surface along lateral X through each hand vertex.
    # A positive inward span requires a triangle both above and below the query in X.
    lo, hi = tri[:, :, 1:].min(1), tri[:, :, 1:].max(1)
    tree = cKDTree(v[:, 1:])
    ib = tree.query_ball_point(
        (lo + hi) * 0.5, (hi - lo).max(1) * 0.5 + 0.000001, p=np.inf
    )
    it, iv = (
        np.array([(i, j) for i, js in enumerate(ib) for j in js], dtype=int)
        .reshape(-1, 2)
        .T
    )
    if len(it) == 0:
        return 0, 0.0
    a, b, c = tri[it].transpose(1, 0, 2)
    u = b - a
    t = c - a
    r = v[iv] - a
    div = u[:, 1] * t[:, 2] - u[:, 2] * t[:, 1]
    den = np.where(abs(div) < 1.0e-10, np.inf, div)
    beta = (r[:, 1] * t[:, 2] - r[:, 2] * t[:, 1]) / den
    gamma = (u[:, 1] * r[:, 2] - u[:, 2] * r[:, 1]) / den
    keep = (beta >= 0) & (gamma >= 0) & (beta + gamma <= 1) & np.isfinite(den)
    offset = (u[:, 0] * beta + t[:, 0] * gamma - r[:, 0])[keep]
    high = np.full(len(v), -np.inf)
    low = -high
    np.maximum.at(high, iv[keep], offset)
    np.minimum.at(low, iv[keep], offset)
    inside = (high > 0) & (low < 0)
    return int(inside.sum()), float(high[inside].max(initial=0.0))


def angles():
    return PchipInterpolator(
        [0, 12, 19, 24, 27, 31, 37, 40, 43, 48],
        [0, 0, 1.6, 2.60, 2.6, 0.15, 2.20, 1.85, 1.15, 0],
    )(np.arange(49))


def solve(doc, arr):
    order, _, _, _, tr, w = original(doc, arr)
    return {NAME: {"LeftUpperArm": nudge(w, order, tr, angles())}}


def view(v, ix, labels, i, j, raster, sheet):
    good = np.isin(
        labels,
        ["LeftUpperLeg", "LeftLowerLeg", "LeftHand", "LeftLowerArm"]
        + ["Left" + d + k for d in h.DIGITS for k in h.LINKS],
    )
    faces = np.ascontiguousarray(ix[good], dtype=np.int32)
    colors = np.tile([0.71, 0.77, 0.84], (len(v), 1))
    colors[np.unique(ix[good & ~np.char.endswith(labels, "Leg")])] = [0.1, 0.78, 0.94]
    a, b, d = v[faces].transpose(1, 0, 2)
    norm = sk.unit(
        np.column_stack(
            [
                np.bincount(faces.ravel(), weights=np.repeat(y, 3), minlength=len(v))
                for y in np.cross(b - a, d - a).T
            ]
        )
    )
    for k, (right, front) in enumerate(
        [
            ([1, 0, 0], [0.13, 0.03, 1]),
            ([0, 0, -1], [1, 0.15, 0.2]),
            ([1, 0, 0], [0.08, 1, 0.09]),
        ]
    ):
        tile = sk.tile(
            raster,
            v * 0.001,
            norm,
            (None, faces, colors * 255),
            right,
            front,
            [0.097, 0.482, 0.197],
            0.395,
        )
        ImageDraw.Draw(tile).text(
            (4, 4), ("428" if j == 0 else "option") + f" / f{i}", fill="white"
        )
        sheet.paste(tile, (frames.index(i) * sk.W, (k * 2 + j) * sk.H))


frames = [19, 21, 22, 24, 25, 27, 30, 35, 37, 39, 41, 43]


def verify():
    from scipy.spatial.transform import Slerp

    raw, doc, arr = read(SOURCE)
    require(sha256(raw).hexdigest() == h.MODEL, "Wrong control")
    order, inv, _, t, tr, w = original(doc, arr)
    q = solve(doc, arr)[NAME]["LeftUpperArm"]
    np.savez(OUT / "option_only.npz", time=t, LeftUpperArm=q.astype("<f4"))
    g, n, f, labels = surface(doc, arr)
    sel = np.isin(
        labels, ["LeftHand"] + ["Left" + d + k for d in h.DIGITS for k in h.LINKS]
    )
    arm = sel | (labels == "LeftLowerArm")
    leg = np.isin(labels, ["LeftUpperLeg", "LeftLowerLeg"])
    idx = np.unique(f[sel])
    index = np.unique(f[leg])
    grid = np.arange(193) / 4

    def interpolate(k, x):
        return (
            Slerp(np.arange(len(t)), R.from_quat(x))(grid).as_quat()
            if k[1] == "rotation"
            else np.array([np.interp(grid, np.arange(len(t)), v) for v in x.T]).T
        )

    tr["LeftUpperArm", "rotation"] = q.astype("<f4")
    ww = h.pose(
        doc["nodes"], order, {k: interpolate(k, x) for k, x in tr.items()}, len(grid)
    )
    require(np.allclose(w["RightHand"], ww["RightHand"][::4], atol=2e-6), "Cast drift")
    rows = []
    sk.W = sk.H = 206
    sheet = Image.new("RGB", (len(frames) * sk.W, 6 * sk.H))
    raster = sk.renderer()
    for i, u in enumerate(grid):
        row = {"key": u}
        if i % 4 == 0:
            v = hand.deform(g, {k: w[k][i // 4] @ inv[k] for k in g}, n)
            row["vertices_inside"], row["max_lateral_overlap_mm"] = reach(
                v[idx], v[f[labels == "LeftUpperLeg"]]
            )
            row["wrist_shift_mm"] = float(
                np.linalg.norm(w["LeftHand"][i // 4, :3, 3] - ww["LeftHand"][i, :3, 3])
                * 1000
            )
            if u in frames:
                view(v, f, labels, int(u), 0, raster, sheet)
        vv = hand.deform(g, {k: ww[k][i] @ inv[k] for k in g}, n)
        row["option_crossings"] = pairs(vv, f, labels, arm, leg)
        row["hand_leg_vertex_gap_mm"] = float(
            cKDTree(vv[index]).query(vv[idx])[0].min()
        )
        if u in frames:
            view(vv, f, labels, int(u), 1, raster, sheet)
        rows.append(row)
        if i % 48 == 0:
            print(i, flush=True)
    sheet.save(OUT / "contact.jpg", quality=95)
    report = dict(
        option_max_deg=float(angles().max()),
        native_max_lateral_mm=max(r.get("max_lateral_overlap_mm", 0) for r in rows),
        option_crossing_keys=[r["key"] for r in rows if r["option_crossings"]],
        max_wrist_shift_mm=max(r.get("wrist_shift_mm", 0) for r in rows),
        option_min_vertex_gap_mm=min(r["hand_leg_vertex_gap_mm"] for r in rows),
    )
    print(report)
    (OUT / "option.json").write_text(
        json.dumps(dict(report=report, rows=rows), indent=2), encoding="utf8"
    )
    require(not report["option_crossing_keys"], "Unresolved crossing")


if __name__ == "__main__":
    verify()
