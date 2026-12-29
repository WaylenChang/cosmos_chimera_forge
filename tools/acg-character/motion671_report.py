"""Evaluate 671 support phases from the 667 control, raw rise and posed surfaces."""

import csv
import json
from hashlib import sha256
from motion671_climb import (
    raw_data,
    LEDGE,
    support,
    OUT,
    CLIP,
    SIDES,
    np,
    R,
    h,
    TOP,
    EDGE,
    skin_mesh,
    fk,
)
from motion671_verify import live, load, projector
from motion430_fist import deform, surface
from motion502_digits import test_points


def compare():
    doc, arr, inv, q, patch = load()
    assert len(patch["time"]) == 105 and patch.keys() <= q.keys()
    archive = (
        h.BASE
        / "astraArt18/fitting/drive83/cache/Batch53_Expansion_OpenSource_CC0"
        / (CLIP + ".glb")
    )
    raw = raw_data(archive)
    orig = dict(np.load(h.BASE / "motion485" / (CLIP + ".npz")))
    summary = {
        "sha256": sha256((OUT / (CLIP + ".npz")).read_bytes()).hexdigest(),
        "source_sha256": sha256(archive.read_bytes()).hexdigest(),
        "keys": 105,
        "samples_120hz": 417,
        "unchanged": sorted(q.keys() - patch.keys()),
        "source_at_key_m": {},
        "local_step_deg": {},
    }
    for i in (0, 24, 30, 34, 37, 40, 42, 44, 48, 53, 64, 104):
        summary["source_at_key_m"][i] = {
            k: raw[k][i, :3, 3].round(5).tolist()
            for k in ["pelvis", "hand_l", "hand_r", "foot_l", "foot_r"]
        }

    def angle(a, b):
        return np.degrees((R.from_quat(a) * R.from_quat(b).inv()).magnitude())

    summary["max_485_to_667_deg"] = float(
        max(angle(q[k], orig[k]).max() for k in orig if k not in ["time", "hip"])
    )
    for k, v in (q | patch).items():
        if k not in ["time", "hip"]:
            mag = angle(v[1:], v[:-1])
            summary["local_step_deg"][k] = [
                round(float(mag.max()), 3),
                int(mag.argmax() + 1),
            ]
    base, _ = fk(doc, arr, q)
    dense, delta = fk(doc, arr, live(q | patch, 4))

    def wrists(m):
        return np.stack([m[side + "Hand"][:, :3, 3] for side in SIDES], axis=1)

    cur = wrists(dense)
    old = wrists(base)
    assert np.max(abs(old[24] - np.asarray(LEDGE["anchors"]))) < 1e-5

    def residual(v, a, b):
        shift = v - v[24]
        return float(
            np.linalg.norm(shift - shift.mean(1, keepdims=True), axis=2)[
                a : b + 1
            ].max()
            * 1000
        )

    summary["fixed_f24_centre_residual_mm"] = {
        f"{a}_{b}": {"667": residual(old, a, b), "671": residual(cur[::4], a, b)}
        for a, b in [(24, 30), (24, 53)]
    }
    summary["contact"] = {}
    with (OUT / "steps_4.csv").open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 417

    def span(rows, k):
        v = [float(r[k]) for r in rows]
        return [min(v), max(v)]

    summary["vertex_clearance_mm"] = span(rows, "min_mm")
    for j, s in enumerate(SIDES):
        _, _, target = support(s)
        windows = [(12, 30), (34, 42)] if j == 0 else [(12, 33), (37, 40)]
        summary["contact"][s] = info = {}
        for a, b in windows:
            region = slice(a * 4, b * 4 + 1)
            error = np.linalg.norm(cur[region, j] - target[a], axis=1)
            info[f"{a}_{b}"] = {
                "anchor_xyz_m": target[a].tolist(),
                "max_wrist_error_mm": float(error.max() * 1000),
                "surface_clearance_mm": span(rows[region], s + "Hand_mm"),
                "palm_error_deg": span(rows[region], s + "_palm_error"),
            }
        info["angles_deg"] = {
            k: span(rows, s + "_" + k)
            for k in ["roll", "bend", "spin", "elbow_flex", "elbow_plane"]
        }
        info["foot_mm"] = span(rows[(64 if j == 0 else 50) * 4 :], s + "Foot_mm")
    print(
        summary["fixed_f24_centre_residual_mm"],
        summary["contact"],
        summary["max_485_to_667_deg"],
        flush=True,
    )
    summary["digit_contacts"] = {}
    for s in SIDES:
        f, labels, g, x = surface(doc, arr, s)
        ids = [
            np.flatnonzero([k.startswith(b) for k in labels])
            for b in (*h.DIGITS, "Hand")
        ]
        hits = {}
        for i in range(len(rows)):
            posed = deform(g, {k: delta[k][i] for k in g}, len(x))
            counts = test_points(posed, f, ids, labels)
            if counts:
                hits[i / 4] = dict(counts)
        summary["digit_contacts"][s] = hits
    print("digit contacts", summary["digit_contacts"], flush=True)
    names, x, n, c, faces, idx, w = skin_mesh(doc, arr)
    place = projector(x, idx, w, len(names))
    # The fixture is conservatively extended to infinity in X, +Z and -Y.
    # Crossing the corner between otherwise clear vertices needs a separate edge test.
    edges = np.unique(
        np.sort(
            np.concatenate((faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 0]])),
            axis=1,
        ),
        axis=0,
    )
    a, b = edges.T
    edge_min = []
    for i in range(len(rows)):
        v = place(np.stack([delta[b][i, :3] for b in names]))
        y = v[:, 1] - TOP
        z = EDGE - v[:, 2]
        gap = float(np.maximum(y, z).min())
        t = y - z
        pick = t[a] * t[b] < 0
        if pick.any():
            u, d = a[pick], b[pick]
            hit = (t[u] * y[d] - t[d] * y[u]) / (t[u] - t[d])
            gap = min(gap, float(hit.min()))
        edge_min.append(round(1000 * gap, 4))
    summary["skin_min_mm"] = edge_min
    with (OUT / "steps_1.csv").open() as f:
        original = list(csv.DictReader(f))
    assert len(original) == 105
    summary["native_crossings"] = {
        r["frame"]: r["hits"] for r in original if r["hits"] != "{}"
    }
    print(
        "edge gap mm",
        min(edge_min),
        max(edge_min),
        "native crossings",
        summary["native_crossings"],
        flush=True,
    )
    (OUT / "summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf8"
    )


if __name__ == "__main__":
    compare()
