"""Check posed 428 skin, hand mount and contact at authored keys. Render diagnostic sheets."""

import json
import hashlib
import argparse
import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial.transform import Slerp, Rotation as R
import motion430_skin as skin
from motion433_check import surface
from motion430_axe import tool_hits
from motion430_fist import deform
from motion433_grip import geometry
from motion449_sword import h, require, solve, EVENT, FRONT, OUT, SOURCE, read, payload


def order_all(doc, order):
    parents = {
        j: i for i, node in enumerate(doc["nodes"]) for j in node.get("children", [])
    }

    def visit(i):
        node = doc["nodes"][i]
        if node["name"] in order:
            return
        parent = parents.get(i)
        if parent is not None:
            visit(parent)
        order[node["name"]] = (
            i,
            doc["nodes"][parent]["name"] if parent is not None else None,
        )

    for i in doc["skins"][0]["joints"]:
        visit(i)


def paint(raster, sheet, col, i, xyz, faces, surfaces, matrices):
    vertices = [xyz / 1000]
    tris = [faces]
    colors = [np.tile([197, 205, 220], (len(xyz), 1))]
    for side, (points, indices) in surfaces.items():
        tris.append(indices + sum(map(len, vertices)))
        vertices.append(points[i])
        colors.append(
            np.tile(
                [248, 166, 72] if side == "Left" else [94, 209, 242],
                (len(points[i]), 1),
            )
        )
    v = np.vstack(vertices)
    f = np.ascontiguousarray(np.vstack(tris), dtype=np.int32)
    a, b, c = v[f].transpose(1, 0, 2)
    cross = np.cross(b - a, c - a)
    normal = skin.unit(
        np.column_stack(
            [
                np.bincount(f.ravel(), weights=np.repeat(j, 3), minlength=len(v))
                for j in cross.T
            ]
        )
    )
    views = [
        ([1, 0, 0], [0, 0, 1], [0, 1, 0], 2.65),
        ([0, 0, 1], [-1, 0.13, 0], [0, 1, 0.25], 2.6),
        ([-1, 0, 0], [0, 0.22, -1], [0, 1, 0], 2.65),
    ]
    for side, s in [("Left", 1), ("Right", -1)]:
        r = matrices[side][i, :3, :3]
        center = matrices[side][i, :3, 3]
        for sideview in (-1, 1):
            view = r @ np.array([s * sideview * 1.5, 0.5, -1.3])
            views.append((np.cross(r[:, 1], view), view, center, 0.26))
    for row, (right, front, center, width) in enumerate(views):
        tile = skin.tile(
            raster, v, normal, (None, f, np.vstack(colors)), right, front, center, width
        )
        ImageDraw.Draw(tile).text((8, 6), f"f{i}", fill="white")
        sheet.paste(tile, (col * skin.W, row * skin.H))


def quarters(doc, order, props, hips, q, hit):
    # Sample the actual local-quaternion interpolation and recompute the tool poses.
    key = np.arange(len(hips))
    t = np.linspace(0, len(hips) - 1, 4 * (len(hips) - 1) + 1)
    tracks = {
        (k, "rotation"): Slerp(key, R.from_quat(a))(t).as_quat() for k, a in q.items()
    }
    tracks["Hips", "translation"] = np.array([np.interp(t, key, v) for v in hips.T]).T
    world = h.pose(doc["nodes"], order, tracks, len(t))
    shield, sword = [
        world[s + "Hand"] @ np.reshape(props[s]["mount"], (4, 4)).T for s in h.SIDES
    ]
    target = np.array([0.0, 1.3, 1.0])
    delta = target - sword[:, :3, 3]
    depth = np.sum(delta * sword[:, :3, 1], axis=1).clip(0.16, 0.86)
    distance = np.linalg.norm(delta - depth[:, None] * sword[:, :3, 1], axis=1)
    require(
        np.argmin(distance) == 4 * hit and distance[4 * hit] < 0.025,
        "Strike target missed",
    )
    require(
        np.array_equal(np.flatnonzero(distance < 0.05), [4 * hit]),
        "Unintended secondary pass",
    )
    probe = sword[:, :3, 3] + depth[4 * hit] * sword[:, :3, 1]
    edge = []
    for i in range(4 * hit - 1, 4 * hit + 2):
        vel = (probe[i + 1] - probe[i - 1]) * 60
        speed = np.linalg.norm(vel)
        alignment = sword[i, :3, :3].T @ (vel / speed)
        edge.append(
            dict(
                frame=float(t[i]),
                speed_m_s=float(speed),
                velocity_local_unit=alignment.tolist(),
            )
        )
        require(alignment[0] > 0.90, "Flat or wrong edge on impact")
    p, _, _, j, _ = geometry("Left")
    r, _, _, k, _ = geometry("Right")
    a = np.linalg.inv(shield) @ sword
    pts = r @ a[:, :3, :3].transpose(0, 2, 1) + a[:, None, :3, 3]
    pairs = []
    for i, x in enumerate(pts):
        if (x.min(0) < p.max(0)).all() and (x.max(0) > p.min(0)).all():
            if tool_hits(p * 1000, j, ["shield"] * len(j), x, k):
                pairs.append(float(t[i]))
    require(not pairs, f"Tool crossings during interpolation {pairs}")
    return dict(
        edge=edge,
        samples=len(t),
        prop_pairs=pairs,
        probe_m=target.tolist(),
        event_frame=hit,
        distance_at_hit_mm=float(distance[4 * hit] * 1000),
        blade_depth_m=float(depth[4 * hit]),
        next_closest_mm=float(np.partition(distance, 1)[1] * 1000),
    )


def main(render, skip):
    raw, doc, arr = read(SOURCE)
    require(hashlib.sha256(raw).hexdigest() == h.MODEL, "428 digest")
    order, inv, _ = h.rig(doc, arr)
    order_all(doc, order)
    groups, count, faces, labels = surface(doc, arr)
    props = payload(doc, arr)
    if render:
        raster = skin.renderer()
        skin.W = skin.H = 278
    validation = {}
    for clip, (time, hips, q) in solve(doc, arr).items():
        n = len(time)
        tracks = {(k, "rotation"): a for k, a in q.items()}
        tracks["Hips", "translation"] = hips
        world = h.pose(doc["nodes"], order, tracks, n)
        d = json.loads((OUT / (clip + ".json")).read_bytes())
        err = max(np.abs(world[k][:, :3, 3] - v).max() for k, v in d["body"].items())
        require(err < 1e-5, "Body FK")
        result = dict(
            keys=n,
            max_fk_m=float(err),
            peak_step_deg=max(d["max_steps"].values()),
            crossings=[],
            metrics={},
        )
        result["quarters"] = quarters(doc, order, props, hips, q, EVENT[clip])
        surfaces = {}
        matrices = {}
        for side in h.SIDES:
            mat = world[side + "Hand"] @ np.reshape(props[side]["mount"], (4, 4)).T
            require(np.max(abs(mat - d["props"][side])) < 1e-5, "Grip FK")
            matrices[side] = mat
            pos, _, _, idx, _ = geometry(side)
            x = pos @ mat[:, :3, :3].transpose(0, 2, 1) + mat[:, None, :3, 3]
            surfaces[side] = x, idx
            foot = world[side + "Foot"][:, :3, 3]
            planted = range(n) if clip != FRONT or side != "Left" else range(9, 17)
            drift = np.linalg.norm(foot[list(planted)] - foot[planted[0]], axis=1).max()
            require(drift < 1e-5, "Foot slide")
            m = dict(
                planted_foot_drift_m=float(drift),
                ground_clearance_m=float(x[:, :, 1].min()),
            )
            for key in ["wrist", "elbow", "knee", "twist"]:
                vals = [r[side][key] for r in d["joints"]]
                m[key + "_deg"] = [min(vals), max(vals)]
            result["metrics"][side] = m
        sword = matrices["Right"]
        hit = EVENT[clip]
        result["blade_point_at_600mm"] = (
            sword[hit, :3, 3] + 0.6 * sword[hit, :3, 1]
        ).tolist()
        samples = (
            [0, 6, 9, 10, 12, 17, 23] if clip == FRONT else [0, 6, 10, 12, 15, 19, 27]
        )
        if render:
            sheet = Image.new("RGB", (len(samples) * skin.W, 7 * skin.H))
        for i in range(n):
            if skip and i not in samples:
                continue
            v = deform(
                groups, {k: m[i] @ inv[k] for k, m in world.items() if k in inv}, count
            )
            if render and i in samples:
                paint(raster, sheet, samples.index(i), i, v, faces, surfaces, matrices)
            xyz = v[faces]
            lo, hi = xyz.min(1), xyz.max(1)
            for side, (x, idx) in surfaces.items():
                near = ((lo <= x[i].max(0) * 1000) & (hi >= x[i].min(0) * 1000)).all(1)
                hits = tool_hits(v, faces[near], labels[near], x[i], idx)
                if hits:
                    result["crossings"].append((i, side, dict(hits)))
            p, j = surfaces["Left"]
            r, k = surfaces["Right"]
            if tool_hits(p[i] * 1000, j, ["shield"] * len(j), r[i], k):
                result["crossings"].append((i, "prop_pair"))
        if render:
            sheet.save(OUT / (clip + ".jpg"), quality=93)
        validation[clip] = result
        print(clip, result["crossings"][:12], flush=True)
    if not skip:
        (OUT / "validation.json").write_text(
            json.dumps(validation, indent=2, allow_nan=False), encoding="utf-8"
        )
    require(not any(r["crossings"] for r in validation.values()), "Contact failure")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--render", action="store_true")
    parser.add_argument("--subset", action="store_true")
    args = parser.parse_args()
    main(args.render, args.subset)
