"""Reconstruct skin from saved 539 channels and audit field guide and hand contact."""

import json
import hashlib
import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial.transform import Rotation as R, Slerp
import motion430_skin as sk
import motion430_fist as hand
from motion430_axe import tool_hits
from motion433_check import surface
from motion449_check import order_all

from motion539_body import h, require, read, SOURCE, OUT, NAME
import motion539_prop as prop


def load(count=237):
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
        and np.allclose(hip, p["Hips"][:: 236 // (count - 1)]),
        "Channels",
    )
    order, inv, _ = h.rig(doc, arr)
    order_all(doc, order)
    times = np.arange(945) * (count - 1) / 944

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
                np.abs(w[k][:: 944 // (count - 1), :3, 3] - v[:: 236 // (count - 1)])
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


def distance(t, p):
    # Shortest distance between probe and a skin triangle, including edges.
    def dot(x, y):
        return np.sum(x * y, axis=-1)

    a, b, c = t.transpose(1, 0, 2)
    normal = np.cross(b - a, c - a)
    dst = dot(normal, normal)
    value = dot(p - a, normal) ** 2 / np.maximum(dst, 1.0e-32)
    inside = dst > 1.0e-30
    best = np.full(len(t), np.inf)
    for x, y in [(a, b), (b, c), (c, a)]:
        d = y - x
        inside &= dot(np.cross(d, p - x), normal) >= 0.0
        u = np.clip(dot(p - x, d) / np.maximum(dot(d, d), 1.0e-30), 0.0, 1.0)
        v = p - x - d * u[:, None]
        best = np.minimum(best, dot(v, v))
    return np.sqrt(np.where(inside, value, best))


def views(sheet, draw, col, i, v, faces, w, data, meshes, mask):
    groups = [(v, np.tile([0.76, 0.82, 0.88], (len(v), 1)), faces)]
    for k, (pts, c, f) in meshes.items():
        if k == "page":
            if not data["page_visible"][i]:
                continue
            pts = data["page_position"][i]
        pts = pts @ data["rotation"][i].T + data["origin"][i]
        groups.append((pts, c, f))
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
    target = [0, 0.84, 0.12]
    r, u, out = data["rotation"][i].T
    book = data["origin"][i]
    focus = w["RightIndexDistal"][i * 4, :3, 3]
    shots = [
        ([1, 0, 0], [-0.1, 0.06, 1], target, 1.82),
        ([0, 0, 1], [-1, 0.08, 0.03], target, 1.82),
        ([0, 0, -1], [1, 0.14, 0.07], target, 1.82),
        (r, out, book, 0.352),
        (-r, -out, book, 0.362),
        (r, -u + 0.14 * out, book, 0.447),
        (u, r + 0.4 * out, focus, 0.266),
        ([-1, 0, 0], [0.12, 0.37, -1], book, 0.880),
    ]
    for row, (right, z, p, width) in enumerate(shots):
        used = (
            ix
            if row < 3 or row == 7
            else np.ascontiguousarray(
                ix[np.r_[mask, np.ones(len(ix) - len(mask), dtype=bool)]]
            )
        )
        tile = sk.tile(draw, x, normals, (None, used, c * 255), right, z, p, width)
        ImageDraw.Draw(tile).text((6, 5), f"f{i / 4:g}", fill="white")
        sheet.paste(tile, (col * sk.W, row * sk.H))


SAMPLES = [0, 44, 64, 72, 88, 100, 116, 124, 132, 140, 148, 156, 172, 188, 236]


def preview(data, w, skin_at, f, labels):
    mask = np.isin(
        labels,
        [s + "Hand" for s in h.SIDES]
        + [s + "LowerArm" for s in h.SIDES]
        + [s + d + k for s in h.SIDES for d in h.DIGITS for k in h.LINKS],
    )
    draw = sk.renderer()
    sk.W = sk.H = 210
    sheet = Image.new("RGB", (len(SAMPLES) * sk.W, 8 * sk.H))
    meshes = prop.geometry()
    for j, i in enumerate(SAMPLES):
        views(sheet, draw, j, i, skin_at(i * 4), f, w, data, meshes, mask)
    sheet.save(OUT.parent / (NAME + ".jpg"), quality=94)


def verify():
    from motion472_check import nearest
    from motion527_check import assemble

    report = {"variants": {}}
    mesh = prop.geometry()
    book, bc, bf = mesh["book"]
    page, pc, pf = mesh["page"]
    for n in [60, 237]:
        data, w, skin_at, f, labels, q = load(n)
        tools = w["LeftHand"] @ data["left_mount"]
        stride = 944 // (n - 1)
        require(
            np.allclose(tools[::stride, :3, 3], data["origin"], atol=1.0e-6)
            and np.allclose(tools[::stride, :3, :3], data["rotation"], atol=1.0e-6),
            "Mount",
        )
        require(
            np.allclose(data["page_position"][0], page)
            and all(np.allclose(v[0], v[-1]) for v in q.values())
            and np.allclose(data["hip"][0], data["hip"][-1]),
            "Loop",
        )
        page_tris = data["page_position"][:, pf]
        e1, e2 = (
            page_tris[:, :, 1] - page_tris[:, :, 0],
            page_tris[:, :, 2] - page_tris[:, :, 0],
        )
        area = np.linalg.norm(np.cross(e1, e2), axis=2).min() * 5e5
        require(area > 1e-6, "Page degeneracy")
        drift = max(
            np.linalg.norm(
                w[s + "Foot"][:, :3, 3] - w[s + "Foot"][0, :3, 3], axis=1
            ).max()
            for s in h.SIDES
        )
        report["variants"][n] = dict(
            foot_drift_mm=float(drift * 1000),
            min_page_triangle_mm2=float(area),
            max_step_deg=float(
                np.rad2deg(
                    max(
                        (R.from_quat(a[:-1]).inv() * R.from_quat(a[1:]))
                        .magnitude()
                        .max()
                        for a in q.values()
                    )
                )
            ),
        )
        print(report["variants"][n], flush=True)
    preview(data, w, skin_at, f, labels)
    at, af, ag, _ = assemble()
    hair = np.unique(af[np.isin(ag, [8, 9])])
    main = np.unique(
        f[np.isin(labels, ["Hips", "Spine", "Chest", "UpperChest", "Head", "Neck"])]
    )
    keep = {
        s: np.isin(
            labels, [s + "Hand"] + [s + d + link for d in h.DIGITS for link in h.LINKS]
        )
        for s in h.SIDES
    }
    arms = {s: np.unique(f[keep[s] | (labels == s + "LowerArm")]) for s in h.SIDES}
    rows = []
    crossings = {}
    fingers = {}
    for i in range(0, 945, 4):
        j = i // 4
        v = skin_at(i)
        m = tools[i]
        b = (v - m[:3, 3]) @ m[:3, :3]
        pages = data["page_position"][j]
        row = dict(key=i / 16, hand_pair_mm=nearest(v, arms["Left"], arms["Right"]))
        row["foot_height_mm"] = float(v[:, 1].min() * 1000)
        row["reading_angle"] = float(
            np.degrees(np.arccos(m[:3, 2] @ sk.unit(w["Head"][i, :3, 3] - m[:3, 3])))
        )
        for k in ("Thumb", "Index", "Middle", "Ring", "Little"):
            t = b[np.unique(f[labels == "Left" + k + "Distal"])]
            if k == "Thumb":
                thumb = b[f[labels == "LeftThumbDistal"]] * 1000
                require(
                    thumb[:, :, 1].min() > -49 and thumb[:, :, 1].max() < -6,
                    "Tab overrun",
                )
                thumb[:, :, 1] = 0
                row["hold_" + k] = float(
                    distance(thumb, np.array([-119, 0, 6.4])).min()
                )
            else:
                row["hold_" + k] = float(-9.7 - t[:, 2].max() * 1000)
        edge = pages[4 * (prop.SEG - 1) * 2 + 1].astype(float)
        pad = b[np.unique(f[labels == "RightIndexDistal"])]
        edge[1] = np.clip(pad[pad[:, 2].argmin(), 1], -0.081, 0.081)
        row["turn_index_mm"] = float(
            distance(b[f[labels == "RightIndexDistal"]], edge).min() * 1000
        )
        for s in h.SIDES:
            row[s + "_arm_body_mm"] = nearest(v, arms[s], main)
            if i % 64 == 0 or 288 <= i <= 576 and i % 32 == 0:
                sub = f[keep[s]]
                hits = hand.intersections(
                    v * 1000, sub, labels[keep[s]], hand.candidates(v * 1000, sub)
                )
                if hits:
                    fingers[f"{s}_{i}"] = dict(hits)
        if i % 16 == 0:
            hh = (at(w, i)[hair] - m[:3, 3]) @ m[:3, :3]
            row["book_hair_aabb_mm"] = float(
                np.linalg.norm(
                    np.maximum(0, np.abs(hh) - [0.119, 0.089, 0.010]), axis=1
                ).min()
                * 1000
            )
            row["page_hair_aabb_mm"] = float(
                np.linalg.norm(
                    np.maximum(0, np.maximum(pages.min(0) - hh, hh - pages.max(0))),
                    axis=1,
                ).min()
                * 1000
            )
        # Keep every triangle intersecting a prop bounding box.
        bt = b[f]
        lo, hi = bt.min(1), bt.max(1)
        for name, pts, tri in [("book", book, bf), ("page", pages, pf)]:
            if name == "page" and not data["page_visible"][j]:
                continue
            near = (
                np.minimum(pts.max(0) + 0.001, hi) >= np.maximum(pts.min(0) - 0.001, lo)
            ).all(1)
            if np.any(near):
                allowed = (
                    (pts[tri].min(1) <= hi[near].max(0))
                    & (pts[tri].max(1) >= lo[near].min(0))
                ).all(1)
                hit = tool_hits(b * 1000, f[near], labels[near], pts, tri[allowed])
                if hit:
                    crossings[f"{name}_{i}"] = dict(hit)
        if i % 160 == 0:
            print("skin", i, flush=True)
        rows.append(row)
    report["min"] = {
        k: min(r[k] for r in rows if k in r) for k in rows[0] if k != "key"
    }
    report["max_turn_mm"] = max(
        r["turn_index_mm"] for r in rows if 18 <= r["key"] <= 31
    )
    report["max_reading_angle"] = max(r["reading_angle"] for r in rows)
    report.update(
        skin_samples=len(rows),
        hair_keys=sum("book_hair_aabb_mm" in r for r in rows),
        crossings=crossings,
        hand_self=fingers,
    )
    (OUT.parent / "samples.json").write_text(
        json.dumps(rows, indent=2), encoding="utf8"
    )
    (OUT.parent / "validation.json").write_text(
        json.dumps(report, indent=2), encoding="utf8"
    )
    print(str(report)[:1700])
    require(
        not crossings
        and not fingers
        and report["max_turn_mm"] < 0.8
        and report["max_reading_angle"] < 35,
        "Contacts",
    )


if __name__ == "__main__":
    verify()
