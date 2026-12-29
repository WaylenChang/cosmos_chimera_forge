"""Reconstruct skin from saved 497 channels and audit striking face and stock support."""

import json
import hashlib
import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation as R, Slerp
import motion430_skin as sk
import motion430_fist as hand
from motion430_axe import tool_hits
from motion433_check import surface
from motion449_check import order_all

from motion497_body import h, require, read, SOURCE, OUT, NAME
import motion497_prop as prop


def load(count=189):
    raw, doc, arr = read(SOURCE)
    require(hashlib.sha256(raw).hexdigest() == h.MODEL, "Wrong model")
    data = dict(np.load(OUT / (NAME + f"_{count}.npz")))
    p = dict(np.load(OUT / "world.npz"))
    time, hip, q = (
        data["time"],
        data["hip"],
        {
            k: data[k]
            for k in json.loads((h.BASE / "motion429/rig.json").read_bytes())["core"]
        },
    )
    require(
        len(q) == 53
        and len(time) == count
        and np.allclose(hip, p["Hips"][:: 188 // (count - 1)]),
        "Channels",
    )
    order, inv, _ = h.rig(doc, arr)
    order_all(doc, order)
    times = np.arange(753) * (count - 1) / 752

    def sample(v):
        return Slerp(np.arange(count), R.from_quat(v))(times).as_quat()

    params = {(k, "rotation"): sample(v) for k, v in q.items()}
    params["Hips", "translation"] = np.stack(
        [np.interp(times, np.arange(count), x) for x in hip.T], axis=1
    )
    w = h.pose(doc["nodes"], order, params, len(times))
    require(
        max(
            np.max(
                np.abs(w[k][:: 752 // (count - 1), :3, 3] - v[:: 188 // (count - 1)])
            )
            for k, v in p.items()
        )
        < 1e-5,
        "FK mismatch",
    )
    g, n, f, labels = surface(doc, arr)

    def skin_at(i):
        return hand.deform(g, {k: w[k][i] @ inv[k] for k in g}, n) / 1000

    return data, w, skin_at, f, labels, q


def tools(data, w):
    hammer = w["RightHand"] @ data["mount"]
    tongs = w["LeftHand"] @ data["left_mount"]
    meshes = prop.geometry()
    x = (
        meshes["hammer"][0] @ hammer[:, :3, :3].transpose(0, 2, 1)
        + hammer[:, None, :3, 3]
    )
    t = meshes["tongs"][0] @ tongs[:, :3, :3].transpose(0, 2, 1) + tongs[:, None, :3, 3]
    y = (x[:, :, 1].min(1) - prop.RIM[1]) * 1000
    return x, t, y


def grip(data, w, skin_at, faces, labels):
    meshes = prop.geometry()
    report = {}
    for side, key, mount in [
        ("Right", "hammer", "mount"),
        ("Left", "tongs", "left_mount"),
    ]:
        pts, col, ix = meshes[key]
        r = w[side + "Hand"][0] @ data[mount]
        accepted = np.isin(
            labels, [side + "Hand"] + [side + d + t for d in h.DIGITS for t in h.LINKS]
        )
        v = (skin_at(0) - r[:3, 3]) @ r[:3, :3] * 1000
        hf = faces[accepted]
        hl = labels[accepted]
        hits = tool_hits(v, hf, hl, pts, ix)
        selfhits = hand.intersections(v, hf, hl, hand.candidates(v, hf))
        tri = v[hf]
        samples = np.stack(
            [
                *tri.transpose(1, 0, 2),
                tri.mean(1),
                *((tri + np.roll(tri, 1, 1)) * 0.5).transpose(1, 0, 2),
            ]
        )
        support = [pts[:60]] if side == "Right" else [pts[:72], pts[288:360]]
        offsets = []
        for g in support:
            planes = ConvexHull(g * 1000).equations
            offsets.append((samples @ planes[:, :3].T + planes[:, 3]).max(2).min(0))
        gap = np.minimum.reduce(offsets)
        report[side] = dict(
            crossings=dict(hits),
            self_crossings=dict(selfhits),
            support_mm={
                d: float(gap[hl == side + d + "Distal"].min()) for d in h.DIGITS
            },
            rails_mm=[float(o.min()) for o in offsets],
        )
    return report


def views(sheet, draw, col, i, v, faces, w, data, meshes):
    groups = [(v, np.tile([0.76, 0.82, 0.88], (len(v), 1)), faces)]
    for k, (pts, c, f) in meshes.items():
        if k == "hammer":
            pts = pts @ data["rotation"][i].T + data["origin"][i]
        elif k == "tongs":
            pts = pts @ data["left_rotation"][i].T + data["left_origin"][i]
        else:
            pts = pts + data[k + "_origin"]
        groups.append((pts, c, f))
    groups.append(
        (
            np.array([[-2, 0, -2], [2, 0, -2], [-2, 0, 2], [2, 0, 2]]),
            np.tile([0.19, 0.26, 0.30], (4, 1)),
            np.array([[0, 2, 1], [2, 3, 1]]),
        )
    )
    x = np.vstack([g[0] for g in groups])
    c = np.vstack([g[1] for g in groups])
    ix = np.ascontiguousarray(
        np.vstack(
            [g[2] + sum(len(k[0]) for k in groups[:j]) for j, g in enumerate(groups)]
        ),
        dtype=np.int32,
    )
    a, b, d = x[ix].transpose(1, 0, 2)
    normals = sk.unit(
        np.column_stack(
            [
                np.bincount(ix.ravel(), weights=np.repeat(y, 3), minlength=len(x))
                for y in np.cross(b - a, d - a).T
            ]
        )
    )
    target = [0, 0.815, 0.31]
    hammer = data["rotation"][i]
    right = data["origin"][i] - hammer[:, 1] * 0.105
    tong = prop.TONGS + prop.FORWARD[:, 1] * 0.131
    shots = [
        ([1, 0, 0], [0.1, 0.25, 1], target, 1.85),
        ([0, 0, 1], [-1, 0.22, 0.05], target, 1.85),
        ([0, 0, -1], [1, 0.12, 0.15], target, 1.85),
        ([1, 0, 0], [-0.48, 0.16, 1], right, 0.293),
        ([1, 0, 0], [0.48, 0.34, 1], tong, 0.282),
        ([0, 0, 1], [-1, 0.23, 0.04], prop.RIM + [0, 0.109, 0], 0.612),
        (
            [0, 0, -1],
            [1, 0.04, 0.18],
            prop.TONGS + prop.FORWARD[:, 1] * prop.JAW,
            0.223,
        ),
        ([1, 0, 0], [0, 1, 0.05], prop.RIM + [0, 0, -0.201], 0.76),
    ]
    for row, (right, z, p, width) in enumerate(shots):
        tile = sk.tile(draw, x, normals, (None, ix, c * 255), right, z, p, width)
        ImageDraw.Draw(tile).text((6, 5), f"f{i / 4:g}", fill="white")
        sheet.paste(tile, (col * sk.W, row * sk.H))


SAMPLES = [0, 28, 40, 52, 60, 64, 68, 72, 76, 84, 120, 188]


def preview(data, w, skin_at, f):
    draw = sk.renderer()
    sk.W = sk.H = 210
    sheet = Image.new("RGB", (len(SAMPLES) * sk.W, 8 * sk.H))
    meshes = prop.geometry()
    for j, i in enumerate(SAMPLES):
        views(sheet, draw, j, i, skin_at(i * 4), f, w, data, meshes)
    sheet.save(OUT.parent / (NAME + ".jpg"), quality=94)


def verify():
    from motion472_check import nearest

    report = dict(comparison={})
    meshes = prop.geometry()
    for n in [48, 189]:
        data, w, skin_at, faces, labels, q = load(n)
        x, t, y = tools(data, w)
        tong = meshes["tongs"][0] @ prop.FORWARD.T + prop.TONGS
        tip = np.where(meshes["tongs"][0][:, 1] > 0.36)[0]
        slip = np.linalg.norm(t[:, tip] - tong[tip], axis=2)
        stride = 752 // (n - 1)
        for name, key in [("Left", "left_"), ("Right", "")]:
            m = w[name + "Hand"][::stride] @ data[key + "mount"]
            require(
                np.max(abs(m[:, :3, :3] - data[key + "rotation"])) < 1e-5
                and np.max(abs(m[:, :3, 3] - data[key + "origin"])) < 1e-5,
                "Mount mismatch",
            )
        face = meshes["hammer"][0][:, 2] > 0.11658
        pts = x[18 * 16, face]
        impact = pts.mean(0)
        sample = dict(
            max_jaw_drift_mm=float(slip.max() * 1000),
            impact_key=float(np.argmin(y) / 16),
            lowest_mm=float(y.min()),
            face_vertical_err_mm=float(np.abs(pts[:, 1] - prop.RIM[1]).max() * 1000),
            centroid_mm=float(np.linalg.norm(impact - prop.RIM) * 1000),
            support_foot_drift_mm=max(
                float(
                    np.linalg.norm(
                        w[s + "Foot"][:, :3, 3] - w[s + "Foot"][0, :3, 3], axis=1
                    ).max()
                    * 1000
                )
                for s in h.SIDES
            ),
            max_step_deg=float(
                max(
                    np.degrees(
                        (R.from_quat(v[1:]) * R.from_quat(v[:-1]).inv())
                        .magnitude()
                        .max()
                    )
                    for v in q.values()
                )
            ),
        )
        report["comparison"][n] = sample
        if n == 48:
            low = data
        else:
            for k in low:
                require(
                    np.array_equal(
                        low[k], data[k][::4] if len(data[k]) == 189 else data[k]
                    ),
                    "Mismatched subset " + k,
                )
    preview(data, w, skin_at, faces)
    report["grips"] = grip(data, w, skin_at, faces, labels)
    report["impact"] = data["impact"].tolist()
    report["keys"] = [j / 4 for j in SAMPLES]
    anvil = meshes["anvil"][0] + prop.BED
    stock = meshes["stock"][0] + prop.BED
    report["geometry_mm"] = dict(
        anvil_ground=float(anvil[:, 1].min() * 1000),
        blank_base=float((stock[:, 1].min() - anvil[:, 1].max()) * 1000),
        across_face=float(
            (0.049 - np.abs(((pts - prop.RIM) @ prop.BASIS)[:, 0]).max()) * 1000
        ),
    )
    # Each jaw approaches the thin tongue from an opposite side. Check that they
    # stay inside the rectangular tongue footprint while straddling it.
    local = (t - prop.TONGS) @ prop.FORWARD
    tc = meshes["tongs"][0]
    edges = np.where((tc[:, 1] > 0.36) & (np.abs(tc[:, 0]) < 0.0031))[0]
    require(len(edges) > 1, "Jaw points")
    gap = (abs(local[:, edges, 0]) - prop.WIDTH) * 1000
    report["geometry_mm"]["tongue_gap_range"] = [float(gap.min()), float(gap.max())]
    require(
        np.max(np.abs(local[:, edges, 2])) < 0.006
        and np.max(abs(local[:, edges, 1] - prop.JAW)) < 0.009,
        "Lost blank",
    )
    # Face and lower stock planes stay horizontal. Only the hammer face touches.
    require(
        np.allclose(stock[:, 1].min(), anvil[:, 1].max())
        and np.allclose(stock[:, 1].max(), prop.RIM[1]),
        "Support mismatch",
    )
    require(
        np.allclose(pts[:, 1], prop.RIM[1], atol=2e-6)
        and report["geometry_mm"]["across_face"] > 0,
        "Off-center",
    )
    hits = {}
    rows = []
    digit = [d + link for d in h.DIGITS for link in h.LINKS]
    groups = {
        s: np.unique(
            faces[np.isin(labels, [s + k for k in ["Hand", "LowerArm"] + digit])]
        )
        for s in h.SIDES
    }
    torso = np.unique(
        faces[np.isin(labels, ["Spine", "Chest", "UpperChest", "Neck", "Head"])]
    )
    head = np.unique(faces[labels == "Head"])
    skip = {s: np.isin(labels, [s + k for k in ["Hand"] + digit]) for s in h.SIDES}
    samples = sorted(set(range(0, 753, 4)) | set(range(224, 321)))
    for i in samples:
        v = skin_at(i)
        row = {
            "key": i / 16,
            "hot_bar_mm": float(
                (
                    stock[:, 2].min()
                    - max(v[groups["Left"], 2].max(), v[groups["Right"], 2].max())
                )
                * 1000
            ),
            "hammer_head_mm": nearest(
                np.vstack([v, x[i]]), head, len(v) + np.arange(len(x[i]))
            ),
            "left_core_mm": nearest(v, groups["Left"], torso),
            "right_core_mm": nearest(v, groups["Right"], torso),
            "pair_mm": nearest(v, groups["Left"], groups["Right"]),
        }
        rows.append(row)
        for name, geom, side in [
            ("hammer", x[i], "Right"),
            ("tongs", t[i], "Left"),
            ("anvil", anvil, None),
            ("stock", stock, None),
        ]:
            near = ((v > geom.min(0) - 0.01) & (v < geom.max(0) + 0.01)).all(1)
            mask = near[faces].any(1)
            if side:
                mask &= ~skip[side]
            if not mask.any():
                continue
            candidates = faces[mask]
            local_labels = labels[mask]
            if side:
                mat = (
                    w[side + "Hand"][i]
                    @ data["mount" if side == "Right" else "left_mount"]
                )
                vl = (v - mat[:3, 3]) @ mat[:3, :3]
                h0 = meshes[name][0]
                valid = ((vl > h0.min(0) - 0.009) & (vl < h0.max(0) + 0.009)).all(1)
                sub = valid[candidates].any(1)
                candidates = candidates[sub]
                local_labels = local_labels[sub]
            if len(candidates):
                cross = tool_hits(
                    v * 1000, candidates, local_labels, geom, meshes[name][2]
                )
                if cross:
                    hits[f"{i}_{name}"] = dict(cross)
        if i % 100 == 0:
            print("skin", i, flush=True)
    # Nearest sampled vertices of both tools.
    from scipy.spatial import cKDTree

    report["geometry_mm"]["tool_vertex_gap"] = float(
        min(cKDTree(b).query(a)[0].min() for a, b in zip(x, t)) * 1000
    )
    report["samples"] = len(rows)
    report["minima"] = {k: min(x[k] for x in rows) for k in rows[0] if k != "key"}
    report["crossings"] = hits
    (OUT.parent / "samples.json").write_text(
        json.dumps(rows, indent=2), encoding="utf8"
    )
    (OUT.parent / "validation.json").write_text(
        json.dumps(report, indent=2), encoding="utf8"
    )
    print(report)
    require(
        y.min() > -0.01 and y.argmin() == 288 and gap.min() > 0 and gap.max() < 0.2,
        "Support error",
    )
    require(
        not hits
        and all(
            not a["crossings"] and not a["self_crossings"]
            for a in report["grips"].values()
        ),
        "Contact",
    )


if __name__ == "__main__":
    verify()
