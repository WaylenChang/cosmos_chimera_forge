"""Recheck anatomical hand orientation and material folds against fitted 723."""

from hashlib import sha256
import numpy as np
from scipy.spatial.transform import Rotation as R
from scipy.spatial import cKDTree
import motion429_hands as h
from motion666_roll import tracks, order_all, ROOT
import motion430_fist as surf
import motion430_skin as sk
import motion432_fist as orig
from PIL import Image, ImageDraw
import csv
import json

OUT = ROOT / "motion726"
PACK = ROOT / "motion630/667/weapons"
SRC = {
    "428": h.SRC / "amemori_sumiha.glb",
    "667": PACK / "Amemori-428-motions.glb",
    "723": ROOT / "astraArt18/fitting/motion723/amemori_sumiha.glb",
}
ALL = sorted(surf.ACTIONS)


def prepare():
    inputs = {}
    sha = {}
    for id, file in SRC.items():
        raw, doc, arr = h.read(file)
        inputs[id] = {k: tracks(doc, arr, k) for k in ALL}
        sha[id] = sha256(raw).hexdigest()
        if id == "428":
            source_rig = h.rig(doc, arr)[1]
        if id == "667":
            assert sha[id] == json.loads((PACK / "manifest.json").read_text())["sha256"]
        if id == "723":
            order, inv, patches = h.rig(doc, arr)
            order_all(doc, order)
            assert (
                max(np.max(abs(inv[b] - source_rig[b])) for b in inv if b in source_rig)
                < 1e-6
            )
    assert sha["723"] == json.loads((PACK / "manifest.json").read_text())["source"]
    return doc, arr, order, inv, patches, inputs, sha


def max_deg(a, b):
    return float(np.degrees((R.from_quat(a) * R.from_quat(b).inv()).magnitude()).max())


def record(k, s, ver, stats, var, q, t, m, iv):
    areas = [s + d + "_palm_mm" for d in h.DIGITS]
    tips = np.stack([var[b] for b in areas], axis=1)
    order = -np.diff(tips[:, 1:, 2], axis=1)
    bends = np.stack([var[s + d + "_bend_deg"] for d in h.DIGITS[1:]], axis=1)
    dors = (m[s + "Hand"] @ iv[s + "Hand"])[:, :3, 1]
    ref = KEYS[ALL.index(k)][2]
    return dict(
        clip=k,
        version=ver,
        side=s,
        keys=len(t),
        frame=ref,
        tip_order_min_mm=order.min(),
        thumb_out_mm=np.min(tips[:, 0, 1] - tips[:, 1:, 1].max(axis=1)),
        wrist_peak_step_deg=stats["wrist_step_deg"],
        forearm_twist_peak_deg=stats["forearm_twist_abs_deg"],
        wrist_twist_peak_deg=stats["wrist_twist_abs_deg"],
        dorsal_step_peak_deg=np.degrees(
            np.arccos(np.clip(np.sum(dors[1:] * dors[:-1], 1), -1, 1))
        ).max(),
        dorsal_xyz=dors[ref].round(4).tolist(),
        tips_palm_mm=tips[ref].round(3).tolist(),
        flexion_deg=bends[ref].round(2).tolist(),
    )


def overlap(parts, geometry, side):
    # Enclose all poses of each triangle in one conservative palm-space AABB.
    fc, labels, groups, rest = parts
    box = np.stack([geometry.min(0), geometry.max(0)], axis=1)
    corner = box[fc].reshape((len(fc), 6, 3))
    low = corner.min(axis=1)
    high = corner.max(axis=1)
    shape = np.stack([low, high, low], axis=1)
    ii, jj = surf.candidates(
        shape.reshape((-1, 3)), np.arange(shape.size // 3).reshape(-1, 3)
    )
    mask = ~(fc[ii, :, None] == fc[jj, None, :]).any((1, 2))
    return ii[mask], jj[mask]


def heatmap(side, part, iv, v, idx, target, row):
    # Red indicates any triangle participating in a local fold, even at hidden edge.
    faces, labels, groups, rest = part
    col = np.tile([166.0, 194.0, 219.0], (len(faces), 1))
    col[np.char.startswith(np.array(labels), "Thumb")] = [250, 188, 72]
    col[idx] = [255, 40, 55]
    p = v[faces].reshape(-1, 3) * 0.001
    a, b, c = p.reshape(-1, 3, 3).transpose(1, 0, 2)
    normals = np.repeat(sk.unit(np.cross(b - a, c - a)), 3, axis=0)
    dummy = (
        None,
        np.arange(len(p), dtype=np.int32).reshape(-1, 3),
        np.repeat(col, 3, axis=0),
    )
    sign = 1 if side == "Left" else -1
    center = np.linalg.inv(iv[side + "Hand"])[:3, 3] + [sign * 0.05, -0.02, 0]
    sk.W, sk.H = 280, 213
    for i, (label, front, right) in enumerate(
        [
            ("Palm", [0, -1, 0.14], [sign, 0, 0]),
            ("Thumb side", [0, -0.25, 1], [sign, 0, 0]),
            ("Knuckles", [sign, -0.16, 0], [0, 0, sign]),
            ("Back", [0, 1, 0], [sign, 0, 0]),
            ("Little side", [0, -0.3, -1], [sign, 0, 0]),
        ]
    ):
        tile = sk.tile(sk.renderer(), p, normals, dummy, right, front, center, 0.151)
        ImageDraw.Draw(tile).text(
            (3, 3), side + " " + label, font=sk.font(15), fill="white"
        )
        target.paste(tile, (sk.W * i, sk.H * row))


def audit(d, arr, o, iv, pt, data, sha):
    report = dict(sha=sha, source={}, skins={})
    rows = []
    grids = {s: surf.surface(d, arr, s) for s in h.SIDES}
    image = Image.new("RGB", (1400, 426))
    allv = {s: [] for s in h.SIDES}
    centers = {}
    index = []
    for k in ALL:
        t, q = data["723"][k]
        src = data["428"][k][1]
        reduced = data["667"][k][1]
        assert all(np.array_equal(t, dataset[k][0]) for dataset in data.values())
        diff = {
            b: max_deg(q[b, r], v)
            for (b, r), v in reduced.items()
            if r == "rotation" and not np.array_equal(v, q[b, r])
        }
        assert all(b.endswith("UpperArm") or f < 0.001 for b, f in diff.items())
        assert all(
            np.allclose(q[b, "rotation"], v, atol=1e-6)
            or max_deg(q[b, "rotation"], np.tile(v, (len(t), 1))) < 0.001
            for s in h.SIDES
            for b, v in orig.hand_pose(s, iv).items()
        )
        report["source"][k] = dict(
            pack_versus_fitted_deg=diff,
            changed428=[str(b) for b in src if not np.array_equal(src[b], q[b])],
        )
        for ver in ("428", "667", "723"):
            u = data[ver][k][1]
            if ver == "667":
                u = q | u
            m = h.pose(d["nodes"], o, u, len(t))
            var = {}
            stats = h.measure(k, t, u, m, o, iv, pt, var)
            for side, z in zip(h.SIDES, stats):
                r = record(k, side, ver, z, var, u, t, m, iv)
                rows.append(r)
                if ver == "428":
                    continue
                assert r["tip_order_min_mm"] > 0 and r["thumb_out_mm"] > 0
                faces, labels, g, pts = grids[side]
                un = np.linalg.inv(m[side + "Hand"] @ iv[side + "Hand"])
                if side not in centers:
                    names = [
                        side + b + link for b in h.DIGITS[1:] for link in h.LINKS[:2]
                    ]
                    centers[side] = (
                        np.stack([(un[0] @ m[b][0])[:3, 3] for b in names]) * 1000
                    )
                stacked = {b: un @ m[b] @ iv[b] for b in g}
                allv[side].extend(
                    [
                        surf.deform(g, {b: p[i] for b, p in stacked.items()}, len(pts))
                        for i in range(len(t))
                    ]
                )
            if ver != "428":
                index.extend([(ver, k, i) for i in range(len(t))])
    with (OUT / "hands.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    for row, s in enumerate(h.SIDES):
        part = grids[s]
        fc, lb, g, pts = part
        vv = np.array(allv[s])
        i, j = overlap(part, vv, s)
        pairs = {}
        byclip = {}
        max_dist = 0
        for key, (v, (ver, k, num)) in enumerate(zip(vv, index)):
            tri = v[fc]
            a, b = tri[i], tri[j]
            hit = surf.crossing(a, b) | surf.crossing(b, a)
            ih, jh = i[hit], j[hit]
            counts = surf.intersections(v, fc, lb, (ih, jh))
            for pair, count in counts.items():
                pairs[pair] = max(pairs.get(pair, 0), count)
            center = (tri[ih].mean(1) + tri[jh].mean(1)) / 2
            dist = cKDTree(centers[s]).query(center)[0].max()
            max_dist = max(dist, max_dist)
            byclip.setdefault(ver + "_" + k, []).append(len(ih))
            if key == 31:
                heatmap(s, part, iv, v, np.unique(np.r_[ih, jh]), image, row)
                gaps = orig.proximity(v, fc, lb)
        report["skins"][s] = dict(
            frames=len(vv),
            broad_candidates=len(i),
            pairs=pairs,
            counts=byclip,
            max_triangle_midpoint_radius_mm=max_dist,
            sampled_gap_mm=gaps,
        )
        print(s, pairs, gaps, max_dist, flush=True)
    image.save(OUT / "folds.png")
    (OUT / "report.json").write_text(json.dumps(report, indent=2))


KEYS = [
    [0, 6, 9, 11, 21],
    [0, 5, 8, 10, 19],
    [0, 6, 10, 14, 23],
    [0, 6, 13, 21, 27],
    [0, 15, 30, 45, 59],
]


def view(d, arr, o, iv, pt, data, sha):
    cache = (
        sk.ART / "motion430/skin" / ("raster_" + sha256(sk.C.encode()).hexdigest()[:12])
    )
    assert all(cache.with_suffix(ext).exists() for ext in (".c", ".dll"))
    draw = sk.renderer()
    parts = [sk.surface(d, arr, s) for s in h.SIDES]
    sk.W, sk.H = 230, 160
    sheet = Image.new("RGB", (sk.W * 6, sk.H * 5))
    bar = ImageDraw.Draw(sheet)
    stages = Image.new("RGB", (sk.W * 5, sk.H * 5))
    export = stages.copy()
    for j, k in enumerate(ALL):
        for ver in ("428", "667", "723"):
            t, q = data[ver][k]
            if ver == "667":
                q = data["723"][k][1] | q
            m = h.pose(d["nodes"], o, q, len(t))
            for col, i in enumerate(KEYS[j]):
                points = [sk.posed(part, m, iv, i) for part in parts]
                if ver != "428":
                    xyz = np.vstack([p[0] for p in points])
                    norm = np.vstack([p[1] for p in points])
                    part = (
                        None,
                        np.vstack([parts[0][1], parts[1][1] + len(points[0][0])]),
                        np.vstack([p[2] for p in parts]),
                    )
                    target = (xyz.max(axis=0) + xyz.min(axis=0)) / 2
                    tile = sk.tile(
                        draw,
                        xyz,
                        norm,
                        part,
                        [0.7, 0, 0.7],
                        [-0.7, 0.4, 0.7],
                        target,
                        1.25,
                    )
                    ImageDraw.Draw(tile).text(
                        (4, 5),
                        f"{k.split('_')[-1]} k{i}",
                        font=sk.font(15),
                        fill="white",
                    )
                    (stages if ver == "723" else export).paste(
                        tile, (col * sk.W, j * sk.H)
                    )
                    if ver == "667":
                        continue
                if col != 2:
                    continue
                for n, (side, sign) in enumerate(zip(h.SIDES, [1, -1])):
                    part = parts[n]
                    hand = side + "Hand"
                    rot = (m[hand][i] @ iv[hand])[:3, :3]
                    palm = -rot[:, 1]
                    reach = rot[:, 0] * sign
                    thumb = rot[:, 2]
                    center = m[hand][i, :3, 3] + 0.055 * reach + 0.016 * palm
                    for c, front in enumerate(
                        [palm + 0.12 * thumb, thumb + 0.25 * palm, -palm]
                    ):
                        if ver == "428" and c > 0:
                            continue
                        if ver == "723" and c == 2:
                            continue
                        col2 = 3 * n + (0 if ver == "428" else c + 1)
                        tile = sk.tile(
                            draw,
                            *points[n][:2],
                            part,
                            reach,
                            front,
                            center,
                            0.21 if ver == "428" else 0.17,
                        )
                        sheet.paste(tile, (sk.W * col2, sk.H * j))
                        bar.text(
                            (sk.W * col2 + 2, sk.H * j + 2),
                            f"{side[0]} {ver} {k.split('_')[-1]} k{i}",
                            font=sk.font(14),
                            fill="white",
                        )
    sheet.save(OUT / "digits.png")
    stages.save(OUT / "arms.png")
    export.save(OUT / "export.png")


def main():
    OUT.mkdir(exist_ok=True)
    args = prepare()
    view(*args)
    audit(*args)


if __name__ == "__main__":
    main()
