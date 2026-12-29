"""Offline 472 skin views and contact checks on the 428 fitting surface."""

import json
import hashlib
import numpy as np
from scipy.spatial.transform import Rotation as R
from PIL import Image, ImageDraw
import motion430_skin as sk
from motion472_body import SOURCE, NAME, OUT, COUNT, read, require, h, skin
import motion472_prop as prop
from motion450_replace import tracks

SAMPLE = [0, 17, 28, 32, 37, 39, 41, 47, 50, 53, 59, 69, 82]


def views(sheet, draw, col, i, v, faces, w, data, meshes):
    groups = [(v, np.tile([0.76, 0.82, 0.88], (len(v), 1)), faces)]
    for k, (pts, c, f) in meshes.items():
        if k == "seed":
            pts = pts @ data["rotation"][i].T + data["origin"][i]
        elif k == "bed":
            pts = pts + data["bed_origin"]
        else:
            pts = pts + data["cover_origin"][i]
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
    center = w["RightHand"][i, :3, 3]
    knee = w["RightLowerLeg"][i, :3, 3]
    target = [0, 0.76, 0.26]
    seed = data["origin"][i]
    if i > 55:
        seed = center + [0.01, -0.066, 0.055]
    elif i > 42:
        seed = data["cover_origin"][i] + [0, 0.042, 0]
    shots = [
        ([1, 0, 0], [0, 0.12, 1], target, 1.78),
        ([0, 0, 1], [-1, 0.07, 0.05], target, 1.78),
        ([0, 0, -1], [1, 0.04, 0.15], target, 1.78),
        ([0, 0, 1], [-1, 0.07, 0.13], knee + [0, 0.08, -0.12], 0.68),
        ([1, 0, 0], [-0.35, 0.18, 1], seed, 0.225),
        (
            [0, 0, -1],
            [1, 0.03, 0.52],
            center + data["rotation"][i] @ prop.SEED if i < 38 else seed,
            0.152,
        ),
        ([1, 0, 0], [0.34, 0.72, 1], data["bed_origin"] + [0, 0.127, 0], 0.43),
    ]
    for row, (right, z, p, width) in enumerate(shots):
        tile = sk.tile(draw, x, normals, (None, ix, c * 255), right, z, p, width)
        ImageDraw.Draw(tile).text((6, 5), f"f{i}", fill="white")
        sheet.paste(tile, (col * sk.W, row * sk.H))


def load():
    raw, doc, arr = read(SOURCE)
    require(hashlib.sha256(raw).hexdigest() == h.MODEL, "Wrong model")
    data = dict(np.load(OUT / (NAME + ".npz")))
    p = dict(np.load(OUT / "world.npz"))
    t, hips, q = tracks({NAME: data})[NAME]
    require(
        len(q) == 53 and len(t) == COUNT and np.allclose(hips, p["Hips"]), "Channels"
    )
    return data, p, q, skin(doc, arr, p, None, q)


def sheet(data, skinner):
    v, faces, labels, w = skinner
    draw = sk.renderer()
    sk.W = sk.H = 226
    sheet = Image.new("RGB", (sk.W * len(SAMPLE), 7 * sk.H))
    meshes = prop.geometry()
    for j, i in enumerate(SAMPLE):
        views(sheet, draw, j, i, v(i), faces, w, data, meshes)
    sheet.save(OUT.parent / (NAME + ".jpg"), quality=94)


def seed_gap(v, faces, seed):
    # Shortest point-to-triangle distance, including the projected interior.
    tri = v[faces] - seed
    a, b, c = tri.transpose(1, 0, 2)
    n = np.cross(b - a, c - a)
    n /= np.maximum(1e-16, np.linalg.norm(n, axis=1, keepdims=True))
    outside = np.zeros(len(a), bool)
    closest = np.inf
    for x, y in ((a, b), (b, c), (c, a)):
        edge = y - x
        t = -np.sum(edge * x, axis=1) / np.maximum(1e-16, np.sum(edge * edge, axis=1))
        closest = min(
            closest, np.linalg.norm(x + t.clip(0, 1)[:, None] * edge, axis=1).min()
        )
        outside |= np.sum(np.cross(edge, -x) * n, axis=1) < 0
    interior = ~outside & (np.linalg.norm(n, axis=1) > 0.99)
    if interior.any():
        closest = min(closest, np.abs((a * n).sum(1)[interior]).min())
    return float(1000 * (closest - prop.RADIUS))


def nearest(v, x, y):
    from scipy.spatial import cKDTree

    a, b = v[x], v[y]
    tree = cKDTree(b)
    upper = tree.query(a[::41])[0].min() + 1e-6
    return float(tree.query(a, distance_upper_bound=upper)[0].min() * 1000)


def check(data, p, q, skinner):
    from motion430_fist import intersections, candidates

    v_at, faces, labels, w = skinner
    report = dict(keys=COUNT, frames=SAMPLE, source=h.MODEL)
    delta = {
        k: np.degrees(
            (R.from_quat(a[1:]) * R.from_quat(a[:-1]).inv()).magnitude()
        ).max()
        for k, a in q.items()
    }
    report["max_step_deg"] = max(delta.values())
    report["max_step_no_fingers_deg"] = max(
        v for k, v in delta.items() if not any(d in k for d in h.DIGITS)
    )
    hand_names = ["Hand"] + [d + t for d in h.DIGITS for t in h.LINKS]
    mask = {s: np.isin(labels, [s + k for k in hand_names]) for s in h.SIDES}
    groups = {
        s: np.unique(faces[mask[s] | (labels == s + "LowerArm")]) for s in h.SIDES
    }
    groups["leg"] = np.unique(faces[np.isin(labels, ["LeftUpperLeg", "LeftLowerLeg"])])
    groups["core"] = np.unique(
        faces[np.isin(labels, ["Chest", "UpperChest", "Spine", "Neck", "Head"])]
    )
    groups["knee"] = np.unique(faces[labels == "RightLowerLeg"])
    for s in h.SIDES:
        groups[s + "Foot"] = np.unique(faces[labels == s + "Foot"])
    pinch = {d: faces[labels == "Right" + d + "Distal"] for d in ["Index", "Thumb"]}
    seedmask = faces[mask["Right"] | mask["Left"]]
    flight = []
    pairs = [
        ("Right", "Left"),
        ("leg", "core"),
        ("Left", "leg"),
        ("Left", "core"),
        ("Right", "core"),
    ]
    rows = []
    hits = {}
    for i in range(COUNT):
        v = v_at(i)
        row = {"key": i, "floor": float(v[:, 1].min() * 1000)}
        for s in ["knee", "RightFoot", "LeftFoot"]:
            row[s] = float(v[groups[s], 1].min() * 1000)
        for x, y in pairs:
            row[x + "_" + y] = nearest(v, groups[x], groups[y])
        seed = data["origin"][i]
        for d, f in pinch.items():
            row[d] = seed_gap(v, f, seed)
        row["seed"] = seed_gap(v, seedmask, seed)
        for s in h.SIDES:
            pts = v[groups[s]]
            bed = pts[:, [0, 2]] - data["bed_origin"][[0, 2]]
            bed_dist = np.linalg.norm(bed, axis=1)
            gap = pts[:, 1] - prop.SOIL
            dx = pts[:, [0, 2]] - data["cover_origin"][i, [0, 2]]
            gap -= (
                np.maximum(0, 1 - (np.linalg.norm(dx, axis=1) / prop.WIDTH) ** 2)
                * prop.HEIGHT
            )
            row[s + "Soil"] = (
                float(gap[bed_dist < 0.197].min() * 1000)
                if (bed_dist < 0.197).any()
                else None
            )
            # In the finger pose family the controls are unchanged outside this window.
            if i == 0 or 18 <= i <= 71 or i == 82:
                f = faces[mask[s]]
                hit = intersections(
                    v * 1000, f, labels[mask[s]], candidates(v * 1000, f)
                )
                if hit:
                    hits[f"{s}_{i}"] = dict(hit)
        rows.append(row)
        if i % 15 == 0:
            print("checked", i, flush=True)
    # Check linear playback near release against joint interpolation and gravity.
    _, doc, arr = read(SOURCE)
    for i in [37, 38]:
        samples = np.linspace(0, 1, COUNT)

        def blend(a):
            return (1 - samples[:, None]) * a[i] + samples[:, None] * a[i + 1]

        sub = {k: blend(a) for k, a in q.items()}
        for v in sub.values():
            v /= np.linalg.norm(v, axis=1)[:, None]
        skin_at = skin(doc, arr, {"Hips": blend(p["Hips"])}, None, sub)[0]
        for j in [8, 16, 24, 32, 40, 48, 56, 64, 72, 80]:
            v = skin_at(j)
            seed = blend(data["origin"])[j]
            falling = data["origin"][37] - [
                0,
                4.905 * ((i + samples[j] - 37) / 30) ** 2,
                0,
            ]
            flight.append(
                [
                    float(i + samples[j]),
                    seed_gap(v, seedmask, seed),
                    seed_gap(v, seedmask, falling),
                ]
            )

    def bounds(k, a=0, b=COUNT - 1):
        x = [r[k] for r in rows[a : b + 1] if r[k] is not None]
        return [min(x), max(x)]

    report.update(
        mm={k: bounds(k) for k in rows[0] if k != "key"},
        finger_crossings=hits,
        pinch_mm={d: bounds(d, 0, 37) for d in pinch},
        knee_support_mm=bounds("knee", 32, 53),
        sweep_mm={s: bounds(s + "Soil", 47, 53) for s in h.SIDES},
        release_samples_key_linear_gravity_mm=flight,
    )
    (OUT.parent / "validation.json").write_text(
        json.dumps(report, indent=2, allow_nan=False), encoding="utf8"
    )
    (OUT.parent / "samples.json").write_text(
        json.dumps(rows, indent=2, allow_nan=False), encoding="utf8"
    )
    print(report)
    require(not hits, "Finger crossing")
    require(bounds("floor")[0] > -0.01 and bounds("knee", 32, 53)[1] < 0.5, "Support")
    require(
        min(bounds(k)[0] for k in ["seed", "LeftSoil", "RightSoil"]) > 0,
        "Surface overlap",
    )
    require(min(min(x[1:]) for x in flight) > 0, "Seed interpolation")
    require(
        all(max(bounds(k, 47, 53)) < 1.5 for k in ["RightSoil", "LeftSoil"]),
        "Detached soil",
    )


if __name__ == "__main__":
    data, p, q, skinner = load()
    sheet(data, skinner)
    check(data, p, q, skinner)
