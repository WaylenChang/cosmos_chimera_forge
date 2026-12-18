"""Track material contours through a baked single-skin GLB, in native glTF coordinates."""

import argparse
import hashlib
import json
import struct
from collections import defaultdict
from pathlib import Path

import numpy as np

from human_deformation import read, unit


def joint_samples(g, array, clip, joints):
    tracks = {}
    count = 1
    if clip:
        inputs = {sampler["input"] for sampler in clip["samplers"]}
        if len(inputs) != 1:
            raise ValueError("Pre-bake asynchronous tracks")
        count = len(array(next(iter(inputs))))
        for channel in clip["channels"]:
            target = channel["target"]
            sampler = clip["samplers"][channel["sampler"]]
            if target["path"] == "weights":
                continue
            if sampler.get("interpolation", "LINEAR") == "CUBICSPLINE":
                raise ValueError("Bake cubic tracks first")
            tracks[target["node"], target["path"]] = array(sampler["output"])
    parents = {j: i for i, o in enumerate(g["nodes"]) for j in o.get("children", [])}
    cache = {}

    def world(i):
        if i in cache:
            return cache[i]
        obj = g["nodes"][i]
        if "matrix" in obj:
            raise ValueError("Expected TRS joints")

        def get(k, default):
            return np.broadcast_to(
                tracks.get((i, k), obj.get(k, default)), (count, len(default))
            ).astype(float)

        x, y, z, w = unit(get("rotation", [0, 0, 0, 1])).T
        mat = np.tile(np.eye(4), (count, 1, 1))
        mat[:, :3, :3] = (
            np.array(
                [
                    [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                    [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                    [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
                ]
            ).transpose(2, 0, 1)
            * get("scale", [1, 1, 1])[:, None, :]
        )
        mat[:, :3, 3] = get("translation", [0, 0, 0])
        cache[i] = world(parents[i]) @ mat if i in parents else mat
        return cache[i]

    return np.stack([world(j) for j in joints], axis=1)


def contours(v, f, center, axis):
    # Edge pairs along a plane. Join UV/material splits only where cut positions coincide.
    dist = (v - center) @ axis
    cuts = f[((dist[f] > 0).sum(axis=1) % 3) != 0]
    edge_pairs = np.stack([cuts, np.roll(cuts, -1, axis=1)], axis=2)
    edges = edge_pairs[
        (dist[edge_pairs[:, :, 0]] > 0) != (dist[edge_pairs[:, :, 1]] > 0)
    ]
    if not len(edges):
        return []
    a, b = edges.T
    w = dist[a] / (dist[a] - dist[b])
    pts = v[a] + w[:, None] * (v[b] - v[a])
    _, rep, ids = np.unique(
        pts.round(6), axis=0, return_index=True, return_inverse=True
    )
    neighbors = defaultdict(set)
    for i, j in ids.reshape(-1, 2):
        if i != j:
            neighbors[i].add(j)
            neighbors[j].add(i)
    unseen = set(neighbors)
    rings = []
    while unseen:
        seed = next(iter(unseen))
        pending = [seed]
        component = set()
        while pending:
            i = pending.pop()
            if i in component:
                continue
            component.add(i)
            pending.extend(neighbors[i])
        unseen -= component
        if len(component) < 6 or any(len(neighbors[k]) != 2 for k in component):
            continue
        order = [seed]
        while len(order) < len(component):
            order.append(next(iter(neighbors[order[-1]] - set(order[-2:]))))
        indices = rep[order]
        p = pts[indices]
        length = np.linalg.norm(np.roll(p, -1, axis=0) - p, axis=1)
        ctr = np.average(p, axis=0, weights=length + np.roll(length, 1))
        radius = np.average(
            np.linalg.norm(p - ctr, axis=1), weights=length + np.roll(length, 1)
        )
        if 0.009 < radius < 0.095 and np.linalg.norm(center - ctr) < radius * 1.25:
            rings.append(
                (
                    np.linalg.norm(center - ctr) / radius,
                    edges[indices],
                    w[indices],
                    p,
                    radius,
                )
            )
    return sorted(rings, key=lambda q: q[0])


def metrics(p):
    # Translation invariant vector area and arc-length weighted covariance of the full polygon.
    mid = p.mean(1, keepdims=True)
    a = p - mid
    b = np.roll(a, -1, axis=1)
    area = 0.5 * np.linalg.norm(np.cross(a, b).sum(1), axis=1)
    length = np.linalg.norm(b - a, axis=2)
    weights = length / length.sum(1, keepdims=True)
    center = ((a + b) * weights[:, :, None]).sum(1, keepdims=True) / 2
    m = (a + b) * 0.5 - center
    diff = b - a
    cov = (
        m.transpose(0, 2, 1) @ (m * weights[:, :, None])
        + diff.transpose(0, 2, 1) @ (diff * weights[:, :, None]) / 12
    )
    minor, short, long = np.sqrt(np.maximum(0, np.linalg.eigvalsh(cov))).T
    return np.stack([area, short, minor / short], axis=1)


def sparse_positions(raw, g, array, index):
    acc = g["accessors"][index]
    if "sparse" not in acc and "bufferView" in acc:
        return array(index)
    offset = 28 + struct.unpack_from("<I", raw, 12)[0]

    def extract(desc, count, width, dtype):
        view = g["bufferViews"][desc["bufferView"]]
        if "byteStride" in view:
            raise ValueError("Interleaved sparse attributes not supported")
        return np.frombuffer(
            raw,
            dtype,
            count * width,
            offset + view.get("byteOffset", 0) + desc.get("byteOffset", 0),
        ).reshape(count, width)

    if acc["componentType"] != 5126:
        raise ValueError("Expected float32 morph positions")
    xyz = (
        extract(acc, acc["count"], 3, "<f4").copy()
        if "bufferView" in acc
        else np.zeros((acc["count"], 3), "f")
    )
    if "sparse" in acc:
        s = acc["sparse"]
        key = s["indices"]
        dtype = {5121: "u1", 5123: "<u2", 5125: "<u4"}[key["componentType"]]
        xyz[extract(key, s["count"], 1, dtype).ravel()] = extract(
            s["values"], s["count"], 3, "<f4"
        )
    return xyz


def measure(path, out, dense):
    raw, g, arr = read(path)
    if len(g["skins"]) != 1:
        raise ValueError("Expected a single skin")
    skin = g["skins"][0]
    joint_ids = skin["joints"]
    ids = {g["nodes"][n]["name"]: i for i, n in enumerate(joint_ids)}
    inv = (
        arr(skin["inverseBindMatrices"])
        .reshape(-1, 4, 4)
        .transpose(0, 2, 1)
        .astype(float)
    )
    bind = np.linalg.inv(inv)[:, :3, 3]
    vs = []
    fs = []
    ws = []
    js = []
    offset = 0
    targets = []
    for node_id, node in enumerate(g["nodes"]):
        if node.get("skin") != 0 or node.get("extras", {}).get("reviewLayer") != "body":
            continue
        if any(word in node["name"] for word in ("shorts", "elastic", "undershirt")):
            continue
        mesh_id = node.get("extras", {}).get("uncoveredMesh", node["mesh"])
        for primitive in g["meshes"][mesh_id]["primitives"]:
            attrs = primitive["attributes"]
            if "WEIGHTS_1" in attrs:
                raise ValueError("Expected up to four weights")
            p = arr(attrs["POSITION"]).astype(float)
            fs.append(arr(primitive["indices"]).reshape(-1, 3).astype(int) + offset)
            vs.append(p)
            ws.append(arr(attrs["WEIGHTS_0"]).astype(float))
            js.append(arr(attrs["JOINTS_0"]).astype(int))
            if primitive.get("targets"):
                targets.append((node_id, offset, len(p), primitive["targets"]))
            offset += len(p)
    v = np.vstack(vs)
    f = np.vstack(fs)
    W = np.vstack(ws)
    J = np.vstack(js)
    sections = []
    missing = []
    for side in ["Left", "Right"]:

        def find(part):
            return next(ids[n] for n in (side + part, part + "." + side[0]) if n in ids)

        for part, end in [("UpperArm", "LowerArm"), ("LowerArm", "Hand")]:
            start = bind[find(part)]
            direction = bind[find(end)] - start
            # Restrict the broad phase to triangles near the sampled limb.
            mask = (
                np.linalg.norm(v - (start + direction / 2), axis=1)
                < 0.11 + np.linalg.norm(direction) / 2
            )
            local = f[mask[f].any(1)]
            fractions = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]
            if dense:
                fractions = sorted(
                    fractions
                    + ([0.95, 0.98, 1.0] if part == "UpperArm" else [0.02, 0.05])
                )
            for fraction in fractions:
                label = f"{side}{part}_{round(100 * fraction)}"
                choices = contours(
                    v, local, start + fraction * direction, unit(direction)
                )
                if not choices:
                    missing.append(label)
                    continue
                offset, edges, w, p, r = choices[0]
                base = metrics(p[None])[0]
                sections.append(
                    dict(
                        label=label,
                        edge=edges,
                        w=w,
                        base=base,
                        radius_mm=r * 1000,
                        offset_r=offset,
                        options=len(choices),
                    )
                )
    if not sections:
        raise ValueError("No closed contours on the requested limbs")
    used, remap = np.unique(
        np.vstack([s["edge"] for s in sections]), return_inverse=True
    )
    morphs = {}
    for node_id, first, size, deltas in targets:
        loc = np.where((used >= first) & (used < first + size))[0]
        if not len(loc):
            continue
        delta = morphs.setdefault(node_id, np.zeros((len(deltas), len(used), 3)))
        for k, t in enumerate(deltas):
            if "POSITION" in t:
                delta[k, loc] = sparse_positions(raw, g, arr, t["POSITION"])[
                    used[loc] - first
                ]
    mapping = {j: i for i, j in enumerate(used)}
    for s in sections:
        s["edge"] = np.array([[mapping[a], mapping[b]] for a, b in s["edge"]])
    weights = W[used]
    weights /= weights.sum(1, keepdims=True)
    indices = J[used]
    joints, rev = np.unique(indices, return_inverse=True)
    indices = rev.reshape(indices.shape)
    rest = np.column_stack([v[used], np.ones(len(used))])
    frames = []
    logs = []
    for clip in g["animations"]:
        M = joint_samples(g, arr, clip, [joint_ids[j] for j in joints]) @ inv[joints]
        pose = np.zeros((len(M), len(used), 3))
        if morphs:
            morphed = np.broadcast_to(rest, (len(M), *rest.shape)).copy()
            for node_id, delta in morphs.items():
                node = g["nodes"][node_id]
                active = node.get(
                    "weights",
                    g["meshes"][node["mesh"]].get("weights", [0.0] * len(delta)),
                )
                for ch in clip["channels"]:
                    if ch["target"] == dict(node=node_id, path="weights"):
                        active = arr(clip["samplers"][ch["sampler"]]["output"]).reshape(
                            len(M), len(delta)
                        )
                morphed[:, :, :3] += np.einsum(
                    "ft,tvi->fvi", np.broadcast_to(active, (len(M), len(delta))), delta
                )
        for k in range(4):
            valid = weights[:, k] > 0
            if valid.any():
                pose[:, valid] += (
                    np.einsum(
                        "fvij,fvj->fvi" if morphs else "fvij,vj->fvi",
                        M[:, indices[valid, k], :3, :],
                        morphed[:, valid] if morphs else rest[valid],
                    )
                    * weights[valid, k, None]
                )
        frames.extend((clip["name"], frame) for frame in range(len(M)))
        values = []
        for s in sections:
            a, b = s["edge"].T
            material = pose[:, a] + s["w"][None, :, None] * (pose[:, b] - pose[:, a])
            metric = metrics(material)
            metric[:, :2] /= s["base"][:2]
            values.append(metric)
        logs.append(np.stack(values, axis=1))
    values = np.concatenate(logs)
    assert np.isfinite(values).all()
    np.savez_compressed(
        out / (path.stem + "-series.npz"),
        values=values,
        labels=[s["label"] for s in sections],
        clips=[c for c, i in frames],
        frame0=[i for c, i in frames],
    )
    report = dict(
        morphs={g["nodes"][i]["name"]: len(d) for i, d in morphs.items()},
        model=path.name,
        sha256=hashlib.sha256(raw).hexdigest(),
        clips=len(logs),
        frames=len(frames),
        missing=missing,
        stations=[
            dict(
                label=s["label"],
                bind_mm2=s["base"][0] * 1e6,
                bind_short_mm=s["base"][1] * 1000,
                edges=len(s["edge"]),
                radius_mm=s["radius_mm"],
                offset_r=s["offset_r"],
                options=s["options"],
            )
            for s in sections
        ],
        metrics=["area_ratio", "short_axis_ratio", "out_of_plane_ratio"],
        results={},
    )
    for selection in ["all", "chr_crouch_roll"]:
        frame_ix = np.array(
            [
                i
                for i, (c, t) in enumerate(frames)
                if selection == "all" or c == selection
            ],
            int,
        )
        if not len(frame_ix):
            continue
        result = {}
        for group in ["LeftUpperArm", "RightUpperArm", "LeftLowerArm", "RightLowerArm"]:
            subset = np.array(
                [i for i, s in enumerate(sections) if s["label"].startswith(group)], int
            )
            if not len(subset):
                continue
            sub = values[frame_ix][:, subset]

            def worst(column):
                loc = np.unravel_index(
                    (
                        sub[:, :, column].argmax()
                        if column == 2
                        else sub[:, :, column].argmin()
                    ),
                    sub.shape[:2],
                )
                c, frame = frames[frame_ix[loc[0]]]
                return dict(
                    clip=c,
                    frame0=frame,
                    station=sections[subset[loc[1]]]["label"],
                    measurements=sub[loc].tolist(),
                )

            result[group] = dict(
                min_area=worst(0),
                min_short=worst(1),
                max_nonplanarity=worst(2),
                area_percentiles=np.percentile(
                    sub[:, :, 0], [1, 5, 50, 95, 99]
                ).tolist(),
            )
        report["results"][selection] = result
    (out / (path.stem + "-sections.json")).write_text(
        json.dumps(report, indent=2, allow_nan=False), encoding="utf8"
    )
    print(path.name, len(logs), len(frames), missing, flush=True)
    for group, result in report["results"]["all"].items():
        print(group, result["min_area"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("models", nargs="+", type=Path)
    parser.add_argument("--dense", action="store_true")
    parser.add_argument("--out", default=Path(__file__).parent, type=Path)
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    for model in args.models:
        measure(model, args.out, args.dense)
