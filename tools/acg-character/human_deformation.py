"""Character GLB preflight and repair primitives. Distances are in glTF units, angles in degrees."""

import argparse
import hashlib
import json
import struct
from pathlib import Path

import numpy as np


def read(path):
    raw = bytearray(path.read_bytes())
    magic, version, size, offset, tag = struct.unpack_from("<5I", raw)
    if (magic, version, size, tag) != (0x46546C67, 2, len(raw), 0x4E4F534A):
        raise ValueError("Expected GLB 2.0 with JSON first")
    g = json.loads(raw[20 : 20 + offset])

    def array(i):
        a = g["accessors"][i]
        if "sparse" in a or a.get("normalized"):
            raise ValueError(f"Unsupported accessor {i}")
        v = g["bufferViews"][a["bufferView"]]
        if v["buffer"] != 0:
            raise ValueError("External data")
        dtype = np.dtype(
            {5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}[a["componentType"]]
        )
        k = {"SCALAR": 1, "VEC3": 3, "VEC4": 4, "MAT4": 16}[a["type"]]
        return np.ndarray(
            (a["count"], k),
            dtype,
            raw,
            28 + offset + v.get("byteOffset", 0) + a.get("byteOffset", 0),
            (v.get("byteStride", k * dtype.itemsize), dtype.itemsize),
        )

    return raw, g, array


def unit(x):
    x = np.asarray(x, float)
    n = np.linalg.norm(x, axis=-1, keepdims=True)
    if not np.isfinite(n).all() or (n < 1e-10).any():
        raise ValueError("Undefined direction or rotation")
    return x / n


def multiply(a, b):
    v = (
        np.cross(a[..., :3], b[..., :3])
        + a[..., 3:] * b[..., :3]
        + b[..., 3:] * a[..., :3]
    )
    w = a[..., 3:] * b[..., 3:] - (a[..., :3] * b[..., :3]).sum(-1, keepdims=True)
    return np.concatenate((v, w), -1)


def swing_twist(q, axis):
    q, axis = unit(q), unit(axis)
    projection = (q[..., :3] * axis).sum(-1, keepdims=True)
    twist = unit(np.concatenate((axis * projection, q[..., 3:]), -1))
    twist = np.where(twist[..., 3:] < 0, -twist, twist)
    return multiply(q, twist * [-1, -1, -1, 1]), twist


def distribute_twist(twist, fractions):
    """Absolute rotations from the reference pose. Convert to parent space before writing."""
    f = np.asarray(fractions, float)
    if (
        f.ndim != 1
        or not np.isfinite(f).all()
        or np.any(np.diff(f) < 0)
        or f[0] < 0
        or f[-1] > 1
    ):
        raise ValueError("Expected increasing fractions in [0,1]")
    q = unit(twist)
    q = np.where(q[..., 3:] < 0, -q, q)
    theta = np.arccos(q[..., 3:].clip(-1, 1))[..., None]
    t = theta * f[:, None]
    return np.concatenate(
        (q[..., None, :3] * np.sin(t) / np.maximum(np.sin(theta), 1e-12), np.cos(t)), -1
    )


def regional_weights(weights, allowed):
    w = np.where(allowed, weights, 0.0).astype(float)
    if (w < 0).any() or not np.isfinite(w).all() or (w.sum(-1) <= 0).any():
        raise ValueError("Missing or invalid anatomical influences")
    return w / w.sum(-1, keepdims=True)


def topology(points, faces):
    a, b, c = points[faces].transpose(1, 0, 2)
    area2 = np.linalg.norm(np.cross(b - a, c - a), axis=1)
    edges = np.stack([faces, np.roll(faces, -1, axis=1)], -1).reshape(-1, 2)
    codes = np.sort(edges.astype(np.int64), axis=1) @ [len(points), 1]
    counts = np.unique(codes, return_counts=True)[1]
    return dict(
        degenerate=int((area2 <= 1e-12).sum()),
        boundary=int((counts == 1).sum()),
        nonmanifold=int((counts > 2).sum()),
    )


def screen(g, array, limits):
    valid = {side + kind for side in ("Left", "Right") for kind in ("elbow", "knee")}
    if (
        not isinstance(limits, dict)
        or not set(limits) <= valid
        or any(
            type(limit) not in (int, float) or not 0 <= limit <= 180
            for limit in limits.values()
        )
    ):
        raise ValueError("Invalid flexion limit")
    nodes = g["nodes"]
    parent = {c: i for i, n in enumerate(nodes) for c in n.get("children", [])}
    joints = g["skins"][0]["joints"]
    names = {nodes[i]["name"]: i for i in joints}
    chains = {}
    for side in ("Left", "Right"):
        for part, keys in [
            ("elbow", ("UpperArm", "LowerArm", "Hand")),
            ("knee", ("UpperLeg", "LowerLeg", "Foot")),
        ]:
            chains[side + part] = [
                names[side + k] if side + k in names else names[k + "." + side[0]]
                for k in keys
            ]
    required = set(sum(chains.values(), []))
    for j in list(required):
        while j in parent:
            j = parent[j]
            required.add(j)
    if any("matrix" in nodes[i] for i in required):
        raise ValueError("TRS joints required")
    rows = []
    for clip in [None, *g["animations"]]:
        data = {}
        count = 1
        if clip:
            if len({s["input"] for s in clip["samplers"]}) != 1:
                raise ValueError("Resample independent channels first")
            count = len(array(clip["samplers"][0]["input"]))
            for ch in clip["channels"]:
                t = ch["target"]
                if t["node"] in required:
                    seq = array(clip["samplers"][ch["sampler"]]["output"])
                    if len(seq) != count or not np.isfinite(seq).all():
                        raise ValueError("Invalid TRS track")
                    data[t["node"], t["path"]] = seq
        cache = {}

        def world(i):
            if i in cache:
                return cache[i]

            def track(key, fallback):
                return np.broadcast_to(
                    data.get((i, key), nodes[i].get(key, fallback)),
                    (count, len(fallback)),
                )

            x, y, z, w = unit(track("rotation", [0, 0, 0, 1])).T
            r = np.array(
                [
                    [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                    [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                    [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
                ]
            ).transpose(2, 0, 1)
            r *= track("scale", [1, 1, 1])[:, None, :]
            p = track("translation", [0, 0, 0])
            if i in parent:
                a, b = world(parent[i])
                r, p = a @ r, (a @ p[..., None])[..., 0] + b
            cache[i] = r, p
            return r, p

        row = dict(clip=clip["name"] if clip else "bind", samples=count, joints={})
        for key, chain in chains.items():
            a, b, c = [world(i)[1] for i in chain]
            u, v = b - a, c - b
            angle = np.rad2deg(np.arccos((unit(u) * unit(v)).sum(-1).clip(-1, 1)))
            lengths = np.stack([np.linalg.norm(d, axis=-1) for d in (u, v)], 1)
            ref = rows[0]["joints"][key]["lengths"] if rows else lengths[0]
            deviation = np.abs(lengths / ref - 1)
            item = dict(
                max_flex=float(angle.max()),
                frame0=int(angle.argmax()),
                length_drift=float(deviation.max()),
                length_frame0=int(deviation.max(1).argmax()),
            )
            if not clip:
                item["lengths"] = lengths[0].tolist()
            if key in limits:
                item["outside"] = np.flatnonzero(angle > limits[key]).tolist()
            row["joints"][key] = item
        rows.append(row)
    return rows


def audit(path, limits):
    raw, g, a = read(path)
    meshes = []
    for i, m in enumerate(g["meshes"]):
        for j, p in enumerate(m["primitives"]):
            x = p["attributes"]
            if "WEIGHTS_0" not in x:
                continue
            w = a(x["WEIGHTS_0"]).astype(float)
            if not np.isfinite(w).all() or "WEIGHTS_1" in x or p.get("mode", 4) != 4:
                raise ValueError("Expected finite four-influence triangle skin")
            xyz = a(x["POSITION"]).astype(float)
            if not np.isfinite(xyz).all():
                raise ValueError("Invalid position")
            joint_ids = a(x["JOINTS_0"])
            if (
                joint_ids.shape != w.shape
                or len(w) != len(xyz)
                or joint_ids.max() >= len(g["skins"][0]["joints"])
            ):
                raise ValueError(f"Invalid skin indices in mesh {i}, primitive {j}")
            t = topology(xyz, a(p["indices"]).reshape(-1, 3))
            meshes.append(
                dict(
                    mesh=i,
                    name=m.get("name"),
                    primitive=j,
                    **t,
                    bad_weights=int(
                        ((np.abs(w.sum(1) - 1) > 1e-4) | (w.min(1) < 0)).sum()
                    ),
                )
            )
    if not meshes or len(g["skins"]) != 1:
        raise ValueError("Expected a single character skin")
    return dict(
        sha256=hashlib.sha256(raw).hexdigest(),
        status="screen_only",
        limits=limits,
        primitives=meshes,
        poses=screen(g, a, limits),
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("model", type=Path)
    cli.add_argument("report", type=Path)
    cli.add_argument("--limits", type=Path)
    opt = cli.parse_args()
    if opt.model.resolve() == opt.report.resolve():
        cli.error("Report must be separate")
    report = audit(opt.model, json.loads(opt.limits.read_text()) if opt.limits else {})
    opt.report.parent.mkdir(parents=True, exist_ok=True)
    opt.report.write_text(
        json.dumps(report, allow_nan=False, indent=1), encoding="utf8"
    )
    print(opt.model.name, len(report["poses"]) - 1, len(report["primitives"]))
    if any(x["bad_weights"] for x in report["primitives"]) or any(
        item.get("outside")
        for row in report["poses"]
        for item in row["joints"].values()
    ):
        raise SystemExit("Skin or configured flexion limit failed. See report.")
