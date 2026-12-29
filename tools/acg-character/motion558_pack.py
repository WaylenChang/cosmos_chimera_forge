"""Measure the equipped 428 pack. Preserve the original player and all outfit meshes."""

from motion551_audit import (
    h,
    read,
    order_all,
    require,
    hand,
    surface,
    sk,
    Image,
    ImageDraw,
    sha256,
)
from scipy.spatial import cKDTree
import numpy as np
import json

NAME = "chr_backpack_open"
OUT = h.BASE / "motion558"
SOURCE = h.SRC / "amemori_sumiha.glb"
SAMPLES = [0, 6, 10, 14, 20, 25, 30, 35, 40, 45, 55, 60]


def capture(doc, arr):
    names = [doc["nodes"][i]["name"] for i in doc["skins"][0]["joints"]]
    meshes = {}
    for n in doc["nodes"]:
        if n.get("extras", {}).get("wardrobeSlot") != "pack":
            continue
        mesh = doc["meshes"][n["mesh"]]
        (p,) = mesh["primitives"]
        attr = p["attributes"]
        xyz = arr(attr["POSITION"])
        rgb = doc["materials"][p["material"]]["pbrMetallicRoughness"].get(
            "baseColorFactor", [0.5, 0.4, 0.3]
        )[:3]
        f = arr(p["indices"]).astype("i4").reshape(-1, 3)
        ix = arr(attr["JOINTS_0"])
        weights = arr(attr["WEIGHTS_0"])
        parts = {}
        for i in np.unique(ix[weights > 0]):
            parts[names[int(i)]] = np.sum(weights * (ix == i), axis=1)
        require(set(parts) == {"Chest", "UpperChest"}, "Rigid pack changed")
        meshes[n["name"]] = xyz, np.tile(rgb, (len(xyz), 1)), f, parts["UpperChest"]
    return meshes


def joined(meshes):
    v, c, f, a = [], [], [], []
    labels = []
    for label, (p, rgb, indices, alpha) in meshes.items():
        f.append(indices + sum(map(len, v)))
        labels.extend([label] * len(p))
        v.append(p)
        c.append(rgb)
        a.append(alpha)
    return (
        np.vstack(v),
        np.vstack(c),
        np.vstack(f),
        np.hstack(a)[:, None],
        np.array(labels),
    )


def posed(pack, w, inv, i):
    a = []
    for k in ["Chest", "UpperChest"]:
        T = w[k][i] @ inv[k]
        a.append(pack[0] @ T[:3, :3].T + T[:3, 3])
    return a[0] + (a[1] - a[0]) * pack[3]


def observe():
    raw, doc, arr = read(SOURCE)
    require(sha256(raw).hexdigest() == h.MODEL, "Wrong control")
    OUT.mkdir(exist_ok=True)
    m = capture(doc, arr)
    pack = joined(m)
    order, inv, patch = h.rig(doc, arr)
    order_all(doc, order)
    _, t, tr = next(v for v in h.clips(doc, arr, order) if v[0] == NAME)
    w = h.pose(doc["nodes"], order, tr, len(t))
    require(len(t) == 61 and np.allclose(t, np.arange(61) / 30), "Time")
    g, n, f, labels = surface(doc, arr)
    record = {
        k: dict(
            vertices=len(v),
            min_mm=(v.min(0) * 1000).tolist(),
            max_mm=(v.max(0) * 1000).tolist(),
            weight_upper_chest=[float(alpha.min()), float(alpha.max())],
        )
        for k, (v, c, ix, alpha) in m.items()
    }
    (OUT / "pack.json").write_text(json.dumps(record, indent=2), encoding="utf8")
    fingers = {
        s: np.unique(
            f[
                np.isin(
                    labels,
                    [s + "Hand"] + [s + d + k for d in h.DIGITS for k in h.LINKS],
                )
            ]
        )
        for s in h.SIDES
    }
    draw = sk.renderer()
    sk.W = sk.H = 222
    sheet = Image.new("RGB", (len(SAMPLES) * sk.W, 6 * sk.H))
    vp, col, fp, alpha, lab = pack
    rows = []
    focus = np.isin(lab, ["Sternum plate", "Buckle.002", "Latch", "Sternum belt"])
    pockets = np.char.startswith(lab, "Pouch lip")
    rear = np.isin(lab, ["Rucksack", "Fold over", "Lock", "Lock.001", "Outer pocket"])
    for i in range(len(t)):
        v = hand.deform(g, {k: w[k][i] @ inv[k] for k in g}, n) * 0.001
        p = posed(pack, w, inv, i)
        row = {"frame": i}
        for s in h.SIDES:
            tree = cKDTree(v[fingers[s]])
            ds = tree.query(p)[0] * 1000
            row[s] = dict(
                buckle_mm=float(ds[focus].min()),
                closest_mm=float(ds.min()),
                nearest=str(lab[ds.argmin()]),
                side_pockets_mm=float(ds[pockets].min()),
                rear_mm=float(ds[rear].min()),
            )
        rows.append(row)
        if i in SAMPLES:
            colors = np.tile([0.79, 0.85, 0.91], (n, 1))
            colors[fingers["Left"]] = [0.3, 0.8, 0.95]
            colors[fingers["Right"]] = [1, 0.62, 0.38]
            C = np.vstack([colors, np.maximum(0.065, np.sqrt(col))])
            verts = np.vstack([v, p])
            ix = np.ascontiguousarray(np.vstack([f, n + fp]), dtype="i4")
            a, b, d = verts[ix].transpose(1, 0, 2)
            normal = sk.unit(
                np.column_stack(
                    [
                        np.bincount(
                            ix.ravel(), weights=np.repeat(y, 3), minlength=len(verts)
                        )
                        for y in np.cross(b - a, d - a).T
                    ]
                )
            )
            shots = [
                ([1, 0, 0], [0, 0.04, 1], [0, 0.83, 0.04], 1.84),
                ([0, 0, 1], [-1, 0.12, 0], [0, 0.83, 0.03], 1.84),
                ([-1, 0, 0], [0, 0.07, -1], [0, 1.14, -0.16], 0.89),
                ([1, 0, 0], [0, 0.12, 1], [0, 1.17, 0.08], 0.75),
                ([0, 0, -1], [1, 0.18, 0], [0, 1.17, 0.0], 0.87),
                ([1, 0, 0], [0.0, 1, 0.05], [0, 1.19, 0.0], 0.98),
            ]
            for j, (r, z, o, width) in enumerate(shots):
                tile = sk.tile(draw, verts, normal, (None, ix, C * 255), r, z, o, width)
                ImageDraw.Draw(tile).text((4, 4), f"f{i}", fill="white")
                sheet.paste(tile, (SAMPLES.index(i) * sk.W, j * sk.H))
    (OUT / "native.json").write_text(json.dumps(rows, indent=2), encoding="utf8")
    sheet.save(OUT / "native.jpg", quality=95)
    for s in h.SIDES:
        print(
            s,
            {
                k: min((r[s][k], r["frame"]) for r in rows)
                for k in rows[0][s]
                if k != "nearest"
            },
        )


if __name__ == "__main__":
    observe()
