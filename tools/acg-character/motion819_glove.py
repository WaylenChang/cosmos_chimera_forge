"""Evaluate the actual palm, fingers, wrist and glove on the greatsword."""

from functools import lru_cache
import numpy as np
from motion813_hammer import triangle, skin_mesh, linear, skin_fk


@lru_cache(2)
def _meshes(s, side):
    assert side in ("Left", "Right")
    names, x, _, _, faces, j, w = skin_mesh(s.d, s.a)
    strongest = np.array(names)[j[np.arange(len(w)), w.argmax(1)]]
    palm = strongest == side + "Hand"
    digits = np.isin(
        strongest,
        [
            n
            for n in names
            if n.startswith(
                tuple(side + n for n in ("Thumb", "Little", "Ring", "Middle", "Index"))
            )
        ],
    )
    H = s.b[side + "Hand"]
    rest = (x - H[:3, 3]) @ H[:3, :3]
    wrist = (abs(rest[:, 1] + 0.009) < 0.023) & (
        np.linalg.norm(rest[:, [0, 2]], axis=1) < 0.046
    )
    vertices, joint_ids, weights_list, faces_list, regions = [], [], [], [], []
    count = 0
    for node in s.d["nodes"]:
        if node.get("extras", {}).get("studyPart") != side + " glove":
            continue
        assert node["skin"] == 0
        for p in s.d["meshes"][node["mesh"]]["primitives"]:
            a = p["attributes"]
            points = s.a(a["POSITION"])
            vertices.append(points)
            joint_ids.append(s.a(a["JOINTS_0"]).astype(int))
            weights_list.append(s.a(a["WEIGHTS_0"]))
            faces_list.append(count + s.a(p["indices"]).astype(int).reshape(-1, 3))
            regions.extend([node["name"].split(".")[0]] * len(points))
            count += len(points)
    glove, joints, weights, gf = map(
        np.concatenate, (vertices, joint_ids, weights_list, faces_list)
    )
    selected = palm | digits | wrist
    keep = faces[selected[faces].any(1)]
    selected[keep.ravel()] = True
    remap = np.cumsum(selected) - 1
    masks = {
        "palm": palm[selected],
        "fingers": digits[selected],
        "wrist": wrist[selected],
    }
    return (
        names,
        linear(names, x[selected], j[selected], w[selected]),
        remap[keep],
        masks,
        linear(names, glove, joints, weights),
        gf,
        np.asarray(regions),
    )


def _skin(s, q, ticks, side, bone=False):
    sample = np.asarray(ticks, dtype=float) * 4
    indices = np.rint(sample).astype(int)
    if (
        sample.ndim != 1
        or not len(sample)
        or np.any(abs(indices - sample) > 1e-6)
        or indices.min() < 0
        or indices.max() >= len(q["time"])
    ):
        raise ValueError("Use 30 Hz tick numbers on the 120 Hz sample grid.")
    names, body, _, _, glove, _, _ = _meshes(s, side)
    sub = {b: v[indices] for b, v in q.items()}
    W, D = skin_fk(s.d, s.a, sub)
    if bone:
        p = W[side + "Hand"][:, :3, 3]
        R = W[side + "Hand"][:, :3, :3]
    else:
        p = sub["origin"]
        R = sub["rotation"]
    G = np.concatenate([D[n][:, :3].transpose(0, 2, 1) for n in names], axis=1)
    M = (G @ R).transpose(1, 0, 2).reshape(len(names) * 4, -1)
    delta = np.einsum("ti,tij->tj", p, R)

    def projected(mesh):
        return (mesh @ M).reshape(-1, len(indices), 3).transpose(1, 0, 2) - delta[
            :, None, :
        ]

    return projected(body), projected(glove)


def local_points(s, q, ticks, side="Right"):
    """Skinned coordinates in weapon metres, returned as (sample,vertex,xyz)."""
    points, glove = _skin(s, q, ticks, side)
    return dict(
        glove=glove, **{k: points[:, mask] for k, mask in _meshes(s, side)[3].items()}
    )


def hand_cloud(s, q, tick=0, side="Right"):
    """Hand-space cloud in metres for a trial. Re-skin after any changes."""
    points, glove = _skin(s, q, [tick], side, True)
    return dict(
        glove=glove[0],
        **{k: points[0, mask] for k, mask in _meshes(s, side)[3].items()},
    )


@lru_cache(6)
def _blade(s, k):
    row = s.menu[k]
    assert row["stem"] == "sword_2h"
    part = s.kit(row["camera"])["parts"][s.track(k)["held"]]
    t = triangle(part)
    t = t[t[:, :, 1].min(1) > 0.22]
    v = t.reshape(-1, 3)
    y = np.unique(v[:, 1])
    bounds = np.array([abs(v[v[:, 1] == station][:, [0, 2]]).max(0) for station in y])
    return y, bounds, t


def profile(s, k, y):
    """Return the half thickness and half width in metres. NaN outside the blade."""
    grid, b, _ = _blade(s, k)
    return tuple(np.interp(y, grid, b[:, i], left=np.nan, right=np.nan) for i in (0, 1))


def surface(s, k, y, z):
    """Approximate positive X face. NaN outside the blade. Use audit for true faces."""
    height, width = profile(s, k, y)
    return np.where(
        abs(np.asarray(z)) <= width,
        height * (1 - abs(np.asarray(z)) / np.maximum(width, 1e-12)),
        np.nan,
    )


def _dot(a, b):
    return np.sum(a * b, axis=-1)


def _ratio(a, b):
    return np.divide(a, b, out=np.zeros_like(a, dtype=float), where=abs(b) > 1e-24)


def _line_to_faces(p, d, t):
    """Squared finite segment to triangle distance. Include interior, edge and vertex cases."""
    a, b, c = t.transpose(1, 0, 2)
    n = np.cross(b - a, c - a)
    nd = _dot(n, d)
    alpha = np.clip(_ratio(_dot(n, a - p), nd), 0, 1)
    best = np.full(len(t), np.inf)
    for y in (p, p + d, p + alpha[:, None] * d):
        inside = _dot(n, n) > 1e-23
        for u, v in ((a, b), (b, c), (c, a)):
            inside &= _dot(np.cross(v - u, y - u), n) >= -1e-20
        dist = _ratio(_dot(n, y - a) ** 2, _dot(n, n))
        best = np.minimum(best, np.where(inside, dist, np.inf))
    # The minimum over a pair of segments is either the unconstrained
    # minimum or an endpoint projected onto the other segment.
    dd = _dot(d, d)
    for u, v in ((a, b), (b, c), (c, a)):
        e = v - u
        w = p - u
        ee, de, dw, ew = _dot(e, e), _dot(d, e), _dot(d, w), _dot(e, w)
        det = dd * ee - de**2
        r = np.clip(_ratio(de * ew - ee * dw, det), 0, 1)
        z = np.clip(_ratio(ew + de * r, ee), 0, 1)
        r = np.clip(_ratio(de * z - dw, dd), 0, 1)
        dist = w + r[:, None] * d - z[:, None] * e
        best = np.minimum(best, _dot(dist, dist))
    return best


def _edge_distance(points, faces, segments):
    """Minimum 3D distance to an actual cutting edge, including crossings."""
    verts = points[faces]
    low, high = verts.min(1), verts.max(1)
    mid = points[faces[::32, 0]]
    begin, end = segments[:-1], segments[1:]
    ray = end - begin
    delta = mid[:, None] - begin
    w = np.clip(_dot(delta, ray) / _dot(ray, ray), 0, 1)
    upper = np.linalg.norm(delta - w[:, :, None] * ray, axis=2).min() + 1e-9
    pairs = []
    for i, (a, b) in enumerate(zip(begin, end)):
        gap = np.maximum(0, np.maximum(low - np.maximum(a, b), np.minimum(a, b) - high))
        ii = np.flatnonzero(_dot(gap, gap) <= upper**2)
        if len(ii):
            pairs.append((ii, np.full(len(ii), i)))
    rows, cols = map(np.concatenate, zip(*pairs))
    return float(np.sqrt(_line_to_faces(begin[cols], ray[cols], verts[rows]).min()))


def _exact_face(points, blade, side):
    """Raycast the requested X face over its true YZ triangles."""
    p = points[:, 1:]
    height = np.full(len(points), np.nan)
    lo, hi = p.min(0), p.max(0)
    for tri in blade:
        if tri[:, 0].mean() * side <= 0:
            continue
        proj = tri[:, 1:]
        a, b = proj.min(0), proj.max(0)
        if np.any(a > hi) or np.any(b < lo):
            continue
        ids = np.flatnonzero(
            (p[:, 0] >= a[0])
            & (p[:, 0] <= b[0])
            & (p[:, 1] >= a[1])
            & (p[:, 1] <= b[1])
        )
        if not len(ids):
            continue
        uv = (p[ids] - proj[0]) @ np.linalg.inv(proj[1:] - proj[0])
        valid = (uv.min(1) >= -1e-9) & (uv.sum(1) <= 1 + 1e-9)
        height[ids[valid]] = tri[0, 0] + uv[valid] @ (tri[1:, 0] - tri[0, 0])
    return height


def _region(name, p, front, back, flags):
    x = p[:, 0]
    inside = (x < front) & (x > back)
    dist = np.maximum(x - front, back - x)
    sel = flags
    covered = sel & np.isfinite(dist)
    gap = float(1000 * np.min(dist[covered])) if covered.any() else None
    return dict(
        min_mm=(p[sel].min(0) * 1000).round(4).tolist(),
        max_mm=(p[sel].max(0) * 1000).round(4).tolist(),
        signed_x_mm=gap,
        inside=int(np.count_nonzero(inside & sel)),
        within_2_mm=int(np.count_nonzero(sel & (abs(dist) <= 0.002))),
    )


def audit(s, k, q, ticks, side="Right"):
    """Evaluate real blade triangles at native samples. All output lengths in mm."""
    from motion445_skin import test

    ticks = list(ticks)
    body, glove = _skin(s, q, ticks, side)
    _, _, faces, masks, _, gf, regions = _meshes(s, side)
    grid, bounds, blade = _blade(s, k)
    edges = {
        name: np.c_[np.zeros_like(grid), grid, z * bounds[:, 1]]
        for name, z in (("minus_z", -1), ("plus_z", 1))
    }
    cut = faces[masks["wrist"][faces].any(1)]
    rows = {}
    for tick, skin, cover in zip(ticks, body, glove):
        p = np.concatenate((skin, cover))
        pos, neg = (_exact_face(p, blade, sign) for sign in (1, -1))
        detail = {}
        for name, mask in masks.items():
            detail[name] = _region(name, skin, pos[: len(skin)], neg[: len(skin)], mask)
        for name, mask in (
            ("glove", np.ones(len(cover), bool)),
            ("glove_body", regions == "Fingerless glove"),
        ):
            detail[name] = _region(
                name, cover, pos[len(skin) :], neg[len(skin) :], mask
            )
        crossing = {
            name: test(points[tri], blade)
            for name, points, tri in (
                ("skin", skin, faces),
                ("glove", cover, gf),
                ("wrist", skin, cut),
            )
        }
        distance = {}
        for name, points, tri in (
            ("skin", skin, faces),
            ("glove", cover, gf),
            ("wrist", skin, cut),
        ):
            distance[name] = {
                tag: 1000 * _edge_distance(points, tri, edge)
                for tag, edge in edges.items()
            }
        min_edge = min(x for pair in distance.values() for x in pair.values())
        penetrates = bool(
            any(crossing.values()) or any(val["inside"] for val in detail.values())
        )
        patch = max(detail[region]["within_2_mm"] for region in ("palm", "glove_body"))
        state = (
            "crossing"
            if penetrates
            else "edge"
            if min_edge <= 2
            else "supported"
            if patch >= 3
            else "point_only"
            if patch
            else "unsupported"
        )
        rows[str(float(tick))] = dict(
            state=state,
            regions=detail,
            crossing_pairs=crossing,
            edge_mm=distance,
            edge_min_mm=min_edge,
            wrist_edge_min_mm=min(distance["wrist"].values()),
        )
    return dict(clip=k, side=side, samples=rows)


def review(s, side="Left", stride=1):
    """Audit the native motion buffer. A q override takes precedence over the file."""
    from collections import Counter

    result = {}
    for mode in ("guard", "block", "parry"):
        k = "chr_def_sword_2h_" + mode
        q = s.edits[k] if k in s.edits else s.read(k)
        n = len(q["time"])
        ticks = np.unique(np.r_[np.arange(0, n, stride), n - 1]) / 4
        result[k] = audit(s, k, q, ticks, side)
        samples = list(result[k]["samples"].values())
        print(k, len(samples), Counter(row["state"] for row in samples), flush=True)
    rows = [sample for clip in result.values() for sample in clip["samples"].values()]

    def extent(values):
        values = [v for v in values if v is not None]
        return [min(values), max(values)] if values else None

    summary = dict(
        side=side,
        samples=len(rows),
        states=dict(Counter(r["state"] for r in rows)),
        smallest_edge_mm=min(r["edge_min_mm"] for r in rows),
        smallest_wrist_edge_mm=min(r["wrist_edge_min_mm"] for r in rows),
        glove_x_gap_mm=extent(r["regions"]["glove_body"]["signed_x_mm"] for r in rows),
        glove_patch_vertices=extent(
            r["regions"]["glove_body"]["within_2_mm"] for r in rows
        ),
        skin_palm_gap_mm=extent(r["regions"]["palm"]["signed_x_mm"] for r in rows),
        crossing_poses=sum(any(r["crossing_pairs"].values()) for r in rows),
    )
    return dict(summary=summary, clips=result)


def _run():
    import argparse
    import hashlib
    import json
    import time
    from pathlib import Path
    from motion818_stage import c, STAGE, HOME, m, digest

    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument(
        "--candidate",
        action="store_true",
        help="Evaluate the isolated motion819_sword pass.",
    )
    source.add_argument(
        "--stage",
        type=Path,
        default=STAGE,
        help="Read the specified staged player and GLB.",
    )
    parser.add_argument("--side", choices=["Right", "Left"], default="Left")
    parser.add_argument("--stride", type=int, default=1)
    args = parser.parse_args()
    if args.stride < 1:
        parser.error("stride must be positive")
    path = args.stage
    origin = dict(
        stage=path.name,
        model=digest(path / m.MODEL),
        player=digest(path / "studio.js"),
        stride=args.stride,
    )
    if args.candidate:
        import motion819_sword

        origin["sword"] = digest(Path(motion819_sword.__file__))
    origin["audit"] = digest(Path(__file__))
    start = time.monotonic()
    s = c.Study(path)
    if args.candidate:
        motion819_sword.apply(s)
    report = review(s, args.side, args.stride)
    report["inputs"] = origin
    report["seconds"] = round(time.monotonic() - start, 2)
    out = HOME.with_name("motion819") / "glove"
    out.mkdir(exist_ok=True, parents=True)
    key = hashlib.sha256(json.dumps(origin, sort_keys=True).encode()).hexdigest()[:12]
    dest = out / f"{path.name}-{args.side}-{key}.json"
    with dest.open("x", encoding="utf8") as fp:
        json.dump(report, fp, allow_nan=False)
    print(dest, report["seconds"], report["summary"])


if __name__ == "__main__":
    _run()
