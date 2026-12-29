"""432 closed bare fists. Retain the 429 wrist, arm and authored sample grid."""

import json
from hashlib import sha256


import numpy as np
from scipy.spatial.transform import Rotation as R
from scipy.spatial import cKDTree

from human_deformation import read
import motion429_hands as h
import motion430_fist as base

OUT = h.BASE / "motion432/fist"
CURL = {
    "Index": (71, 90, 70),
    "Middle": (78, 97, 68),
    "Ring": (77, 97, 66),
    "Little": (82, 99, 61),
}
THUMB = ((10, 24, 13), (16, 22, -8), (5, 5, -14))
ADDUCT = {"Index": -4, "Middle": -1.5, "Ring": 1, "Little": 4}


def hand_pose(side, inv):
    pose = base.hand_pose(side, inv, CURL, THUMB)
    mirror = np.diag([1 if side == "Left" else -1, -1.0, 1.0])
    basis = inv[side + "Hand"][:3, :3] @ mirror
    for digit, degrees in ADDUCT.items():
        name = side + digit + "Proximal"
        close = basis @ R.from_euler("x", degrees, degrees=True).as_matrix() @ basis.T
        pose[name] = (R.from_matrix(close) * R.from_quat(pose[name])).as_quat()
    for digit, deg in zip(CURL, [8, 2.5, -2.5, -8]):
        name = side + digit + "Intermediate"
        T = inv[name][:3, :3] @ mirror
        pose[name] = (
            R.from_quat(pose[name])
            * R.from_matrix(T @ R.from_euler("y", deg, degrees=True).as_matrix() @ T.T)
        ).as_quat()
    return pose


def solve(doc, arr):
    _, inv, _ = h.rig(doc, arr)
    rotations = {k: q for side in h.SIDES for k, q in hand_pose(side, inv).items()}
    results = {}
    for clip in doc["animations"]:
        name = clip["name"]
        if name not in base.ACTIONS:
            continue
        channels = {}
        for ch in clip["channels"]:
            target = ch["target"]
            key = doc["nodes"][target["node"]].get("name")
            if key in rotations and target["path"] == "rotation":
                sampler = clip["samplers"][ch["sampler"]]
                count = len(arr(sampler["input"]))
                h.check(
                    key not in channels and len(arr(sampler["output"])) == count,
                    "Track layout",
                )
                channels[key] = np.tile(rotations[key], (count, 1)).astype("<f4")
        h.check(len(channels) == 30 and name not in results, "Digit layout")
        results[name] = channels
    h.check(set(results) == base.ACTIONS, "Clip count")
    return results


def tile_view(xyz, normals, part, right, front, center):
    from PIL import Image

    z = h.unit(front)
    y = h.unit(np.cross(z, right))
    axes = np.stack([np.cross(y, z), -y, z], axis=1)
    uv = (xyz - center) @ axes
    uv[:, :2] = uv[:, :2] * 672 / 0.185 + [336, 196]
    light = (normals @ axes) @ [-0.41, -0.56, 0.72]
    colors = part[2] * (0.43 + 0.56 * light.clip(0, 1))[:, None]
    triangles = part[1]
    tri = uv[triangles]
    lo = np.maximum(tri[:, :, :2].min(1).astype(int), [0, 0])
    hi = np.minimum(tri[:, :, :2].max(1).astype(int), [671, 391])
    size = hi - lo + 1
    ids = np.where((size > 0).all(1))[0]
    counts = np.prod(size[ids], axis=1)
    idx = np.repeat(ids, counts)
    k = np.arange(len(idx)) - np.repeat(np.cumsum(counts) - counts, counts)
    px, py = lo[idx, 0] + k % size[idx, 0], lo[idx, 1] + k // size[idx, 0]
    a, b, c = tri[idx].transpose(1, 0, 2)

    def edge(a, b, x, y):
        return (b[:, 0] - a[:, 0]) * (y - a[:, 1]) - (b[:, 1] - a[:, 1]) * (x - a[:, 0])

    area = edge(a, b, c[:, 0], c[:, 1])
    area[abs(area) < 1e-10] = np.nan
    u = edge(b, c, px + 0.5, py + 0.5) / area
    v = edge(c, a, px + 0.5, py + 0.5) / area
    w = 1 - u - v
    keep = np.where((u >= 0) & (v >= 0) & (w >= 0))[0]
    depth = u * a[:, 2] + v * b[:, 2] + w * c[:, 2]
    chosen = keep[np.argsort(depth[keep])]
    rgb = np.empty((392, 672, 3), dtype=np.uint8)
    rgb[:] = [19, 28, 43]
    bary = np.stack([u[chosen], v[chosen], w[chosen]], axis=1)
    rgb[py[chosen], px[chosen]] = np.einsum(
        "ij,ijk->ik", bary, colors[triangles[idx[chosen]]]
    )
    return Image.fromarray(rgb).resize((336, 196), Image.Resampling.LANCZOS)


def render(doc, arr, order, inv):
    import motion430_skin as skin
    from PIL import Image, ImageDraw

    sheet = Image.new("RGB", (1456, 895), (11, 18, 30))
    pen = ImageDraw.Draw(sheet)
    for j, heading in enumerate(("Palm", "Thumb side", "Little side", "Knuckles")):
        pen.text((110 + j * 336, 16), heading, font=skin.font(20), fill="#DAE3EF")
    for i, (side, sign) in enumerate(zip(h.SIDES, (1, -1))):
        part = skin.surface(doc, arr, side)
        for k, pose in enumerate([base.hand_pose(side, inv), hand_pose(side, inv)]):
            tracks = {(n, "rotation"): q[None, :] for n, q in pose.items()}
            world = h.pose(doc["nodes"], order, tracks, 1)
            for n in part[0]:
                if n not in world:
                    world[n] = np.linalg.inv(inv[n])[None, :, :]
            xyz, normals, *_ = skin.posed(part, world, inv, 0)
            center = np.linalg.inv(inv[side + "Hand"])[:3, 3] + [
                0.048 * sign,
                -0.018,
                0,
            ]
            y = 53 + (2 * i + k) * 207
            pen.text((12, y + 60), side, font=skin.font(18), fill="white")
            pen.text(
                (12, y + 89), "432" if k else "430", font=skin.font(20), fill="#F9BC70"
            )
            for j, front in enumerate(
                ([0, -1, 0.10], [0, -0.15, 1], [0, -0.15, -1], [sign, -0.04, 0])
            ):
                right = [sign, 0, 0] if j < 3 else [0, 0, sign]
                tile = tile_view(xyz, normals, part, right, front, center)
                sheet.paste(tile, (102 + j * 338, y))
    sheet.save(OUT / "compare.png")


def proximity(v, faces, labels):
    names = np.asarray(labels)

    def samples(mask):
        a = v[faces[mask]]
        return np.vstack(
            [
                a.reshape(-1, 3),
                a.mean(1),
                ((a + np.roll(a, 1, axis=1)) / 2).reshape(-1, 3),
            ]
        )

    palm = cKDTree(samples(names == "Hand"))
    result = {
        d: float(palm.query(samples(names == d + "Distal"))[0].min()) for d in CURL
    }
    result["Thumb_to_index"] = float(
        cKDTree(samples(np.char.startswith(names, "Thumb")))
        .query(samples(np.char.startswith(names, "Index")))[0]
        .min()
    )
    return result


def verify():
    raw, doc, arr = read(base.SOURCE)
    digest = sha256(raw).hexdigest()
    h.check(
        digest == "c44458e8d0528a59d214ee69a5ee3e1bb5473ad7d670db5ba77f525ea9c75c3c",
        "Wrong 429",
    )
    order, inv, patches = h.rig(doc, arr)
    solution = solve(doc, arr)
    report = dict(
        source_sha256=digest,
        skin={},
        clips={},
        scope="Bare hands only. Distances sample vertices, edge midpoints and centroids. Local fold counts are nonadjacent triangle intersections at the same or adjacent bone. Not approval.",
    )
    cache = {}
    local = {"Hand/Hand"}
    for d in CURL:
        local.update({"Hand/" + d + "Proximal", d + "Intermediate/" + d + "Proximal"})
    for side in h.SIDES:
        fc, lb, grp, pts = base.surface(doc, arr, side)
        controls = []
        for pose in [base.hand_pose(side, inv), hand_pose(side, inv)]:
            w = h.pose(
                doc["nodes"],
                order,
                {(k, "rotation"): q[None, :] for k, q in pose.items()},
                1,
            )
            controls.append(
                base.deform(grp, {k: m[0] @ inv[k] for k, m in w.items()}, len(pts))
            )
        before, v = controls
        cache[side] = (fc, lb, grp, v, base.candidates(v, fc))
        report["skin"][side] = dict(
            keys=0,
            max_drift_mm=0,
            fold_peak={},
            other_crossings={},
            sample_gap430_mm=proximity(before, fc, lb),
            sample_gap432_mm=proximity(v, fc, lb),
        )
    for name, t, tracks in h.clips(doc, arr, order):
        if name not in solution:
            continue
        for k, q in solution[name].items():
            tracks[k, "rotation"] = q
        world = h.pose(doc["nodes"], order, tracks, len(t))
        report["clips"][name] = len(t)
        for side, sign in zip(h.SIDES, (1, -1)):
            info = report["skin"][side]
            fc, lb, grp, v, ij = cache[side]
            hand = side + "Hand"
            origin = np.linalg.inv(inv[hand])[:3, 3]
            unpose = np.linalg.inv(inv[hand]) @ np.linalg.inv(world[hand])
            tips = []
            for d in h.DIGITS:
                tip = sum(world[k] @ p for k, p in patches[side + d].items())
                xyz = ((unpose @ tip[..., None])[:, :3, 0] - origin) * [
                    sign * 1000,
                    -1000,
                    1000,
                ]
                tips.append(xyz)
                info[d + "_tip_mm"] = xyz[0].round(3).tolist()
            h.check(
                np.all(tips[0][:, 1] > np.max(np.array(tips[1:])[:, :, 1], 0)),
                "Thumb inside",
            )
            mats = {k: unpose @ world[k] @ inv[k] for k in grp}
            for i in range(len(t)):
                q = base.deform(grp, {k: m[i] for k, m in mats.items()}, len(v))
                drift = float(np.max(abs(v - q)))
                h.check(drift < 0.001, "Broad phase invalid")
                info["max_drift_mm"] = max(info["max_drift_mm"], drift)
                info["keys"] += 1
                hits = base.intersections(q, fc, lb, ij)
                for pair, count in hits.items():
                    if pair in local:
                        info["fold_peak"][pair] = max(
                            count, info["fold_peak"].get(pair, 0)
                        )
                    else:
                        info["other_crossings"][f"{name}/{i}/{pair}"] = count
    OUT.mkdir(exist_ok=True, parents=True)
    (OUT / "check.json").write_text(
        json.dumps(report, indent=2, allow_nan=False), encoding="utf8"
    )
    print(report["skin"], flush=True)
    h.check(
        not any(v["other_crossings"] for v in report["skin"].values()),
        "New nonlocal intersections",
    )
    render(doc, arr, order, inv)


if __name__ == "__main__":
    verify()
