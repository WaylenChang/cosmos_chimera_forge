"""Reconstruct skin from saved 505 channels and audit striking face and stock support."""

import json
import hashlib
import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial.transform import Rotation as R, Slerp
import motion430_skin as sk
import motion430_fist as hand
from motion433_check import surface
from motion449_check import order_all

from motion505_body import h, require, read, SOURCE, OUT, NAME
import motion505_prop as prop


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
    # Shortest distance between food center and a skin triangle, including edges.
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


def views(sheet, draw, col, i, v, faces, w, data, meshes):
    groups = [(v, np.tile([0.76, 0.82, 0.88], (len(v), 1)), faces)]
    for k, (pts, c, f) in meshes.items():
        if k == "food":
            if not data["visible"][i]:
                continue
            pts = pts @ data["rotation"][i].T + data["origin"][i]
        else:
            pts = pts + data["pot_origin"]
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
    target = [0, 0.82, 0.56]
    handtarget = (
        w["LeftMiddleProximal"][i * 4, :3, 3] + w["RightMiddleProximal"][i * 4, :3, 3]
    ) * 0.5
    shots = [
        ([1, 0, 0], [-0.5, 0.29, 1], [0, 0.818, 0.29], 1.84),
        ([0, 0, 1], [-1, 0.12, 0.03], target, 1.96),
        ([0, 0, -1], [1, 0.14, 0.07], target, 1.96),
        ([1, 0, 0], [0.12, 0.26, 1], handtarget, 0.51),
        ([1, 0, 0], [0.12, -0.86, 0.29], handtarget, 0.49),
        ([1, 0, 0], [0.15, 1, 0.05], handtarget, 0.49),
        ([1, 0, 0], [0.01, 0.49, 1], prop.SPLASH + [0, 0.175, 0], 0.953),
        ([1, 0, 0], [0, 1, 0.05], target, 1.865),
    ]
    for row, (right, z, p, width) in enumerate(shots):
        faces = (
            ix
            if row != 4
            else ix[
                ~((ix[:, 0] >= len(v)) & (ix[:, 0] < len(v) + len(meshes["pot"][0])))
            ]
        )
        tile = sk.tile(draw, x, normals, (None, faces, c * 255), right, z, p, width)
        ImageDraw.Draw(tile).text((6, 5), f"f{i / 4:g}", fill="white")
        sheet.paste(tile, (col * sk.W, row * sk.H))


SAMPLES = [0, 40, 56, 60, 64, 72, 88, 104, 116, 120, 125, 138, 168, 200, 236]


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
    from motion505_body import plan
    from scipy.spatial.transform import Rotation as Rotation

    report = {"comparisons": {}}
    grid = np.arange(945) / 16
    keys = np.where(grid < 31.5)[0]
    expected = prop.flight(grid, plan(grid))[0]
    meshes = prop.geometry()
    pot, c, tri = meshes["pot"]
    triangles = pot[tri] + prop.POT
    body = triangles[triangles[:, :, 1].min(1) >= prop.POT[1] - 0.000001]
    vessel = body[~np.all(abs(body[:, :, 1] - prop.SPLASH[1]) < 1.0e-7, axis=1)]
    require(
        np.isclose(triangles[:, :, 1].min(), 0)
        and np.isclose(vessel[:, :, 1].min(), prop.POT[1]),
        "Pot support",
    )
    for n in [60, 237]:
        data, w, skin_at, f, labels, q = load(n)
        channels = np.linspace(0, 59, n)
        fruit = np.stack(
            [np.interp(grid, channels, x) for x in data["origin"].T], axis=1
        )
        require(all(np.allclose(r[0], r[-1]) for r in w.values()), "Body loop")
        errors = np.linalg.norm(fruit - expected, axis=1) * 1000
        drift = max(
            np.linalg.norm(
                w[s + "Foot"][:, :3, 3] - w[s + "Foot"][0, :3, 3], axis=1
            ).max()
            for s in h.SIDES
        )
        min_gap = np.inf
        max_gap = 0.0
        keep = {
            s: np.isin(
                labels,
                [s + "Hand"] + [s + d + link for d in h.DIGITS for link in h.LINKS],
            )
            for s in h.SIDES
        }
        select = keep["Left"] | keep["Right"]
        labels_hand = labels[select]
        hf = f[select]
        split = []
        gap_digit = {s + d: [] for s in h.SIDES for d in ["Hand", *h.DIGITS]}
        valid = {k: np.char.startswith(labels_hand, k) for k in gap_digit}
        for i in range(0, 281, 1 if n == 237 else 4):
            v = skin_at(i)
            split.append(
                (v[f[keep["Left"]], 0].min() - v[f[keep["Right"]], 0].max()) * 1000
            )
            gaps = (distance(v[hf], fruit[i]) - prop.RADIUS) * 1000
            min_gap = min(min_gap, float(gaps.min()))
            if i <= 240:
                for k, ok in valid.items():
                    gap_digit[k].append(float(gaps[ok].min()))
                max_gap = max(max_gap, max(a[-1] for a in gap_digit.values()))
        step = max(
            np.max(
                (
                    Rotation.from_quat(a[:-1]).inv() * Rotation.from_quat(a[1:])
                ).magnitude()
            )
            for a in q.values()
        )
        report["comparisons"][n] = dict(
            hand_centerline_mm=float(min(split)),
            foot_drift_mm=float(1000 * drift),
            max_step_deg=np.rad2deg(step),
            max_freeflight_interpolation_mm=float(errors[240:481].max()),
            max_carry_interpolation_mm=float(errors[:241].max()),
            min_food_clearance_mm=min_gap,
            max_hold_gap_mm=max_gap,
        )
        print(n, report["comparisons"][n], flush=True)
    report["digit_mm"] = {k: [min(v), max(v)] for k, v in gap_digit.items()}
    report["pot_clearance_mm"] = float(
        min(distance(vessel, p).min() - prop.RADIUS for p in fruit[keys][240:]) * 1000
    )
    report["food_above_liquid_mm_at_30"] = float(
        (fruit[480, 1] - prop.RADIUS - prop.SPLASH[1]) * 1000
    )
    report["submersion_mm_at_hide"] = float(
        (prop.SPLASH[1] - fruit[504, 1] - prop.RADIUS) * 1000
    )
    require(
        np.max(np.abs(fruit[480] - prop.HIT)) < 1.0e-6
        and np.min(fruit[:480, 1]) > prop.HIT[1],
        "Landing mismatch",
    )
    require(
        report["submersion_mm_at_hide"] > 0 and report["pot_clearance_mm"] > 0,
        "Pot collision",
    )
    preview(data, w, skin_at, f)
    samples = []
    crossings = {}
    torso = np.unique(
        f[
            np.isin(
                labels,
                [
                    "Spine",
                    "Chest",
                    "UpperChest",
                    "Neck",
                    "Head",
                    "Hips",
                    "LeftUpperLeg",
                    "RightUpperLeg",
                ],
            )
        ]
    )
    arms = {s: np.unique(f[keep[s] | (labels == s + "LowerArm")]) for s in h.SIDES}
    tested = set()
    for i in range(0, 945, 4):
        v = skin_at(i)
        row = dict(
            k=i / 16,
            hands_mm=nearest(v, arms["Left"], arms["Right"]),
            pot_z_mm=float((triangles[:, :, 2].min() - v[:, 2].max()) * 1000),
        )
        for s in h.SIDES:
            row[s + "_body_mm"] = nearest(v, arms[s], torso)
        if 280 < i < 504:
            row["post_release_mm"] = float(
                (distance(v[hf], fruit[i]).min() - prop.RADIUS) * 1000
            )
        samples.append(row)
        # Test the two full hand meshes at each unique authored finger configuration.
        distinct = tuple(
            tuple(q[s + d + "Proximal"][i // 4].round(5))
            for s in h.SIDES
            for d in h.DIGITS
        )
        if distinct not in tested and i % 16 == 0:
            tested.add(distinct)
            for s in h.SIDES:
                faces = f[keep[s]]
                hits = hand.intersections(
                    v * 1000, faces, labels[keep[s]], hand.candidates(v * 1000, faces)
                )
                if hits:
                    crossings[f"{i}_{s}"] = dict(hits)
    report["hand_checks"] = len(tested) * 2
    report["crossings"] = crossings
    report["skin_samples"] = len(samples)
    report["skin_min_mm"] = {
        k: min(row[k] for row in samples if k in row) for k in samples[80] if k != "k"
    }
    (OUT.parent / "validation.json").write_text(
        json.dumps(report, indent=2), encoding="utf8"
    )
    (OUT.parent / "samples.json").write_text(
        json.dumps(samples, indent=2), encoding="utf8"
    )
    print(report)
    require(
        not crossings
        and min(split) > 0
        and min_gap >= 0
        and max_gap < 2
        and min(report["skin_min_mm"].values()) > 0,
        "Geometry checks",
    )


if __name__ == "__main__":
    verify()
