"""Bake a verified jaw-width map into a matching skinned GLB, optionally dressing it.

The original BIN bytes, skin and expression/animation accessors are retained.
Only new base positions and shading normals are appended. Requires NumPy.
"""
import argparse
from collections import Counter
import json
from pathlib import Path
import struct
import sys

import numpy as np

from character_face import DEFAULT_NODES
from character_outfit import _read, apply_outfit
from character_profile import parse
from character_variant import settings, sha

# Metres. Strictly below the identity tolerance used for the native stack test.
TOLERANCE = 1e-7
MARKER = "jawWidthTrial"


def load_map(path, profile):
    face, width = settings(profile)
    node = face.get("nodes", {}).get("head", DEFAULT_NODES["head"])
    with np.load(path, allow_pickle=False) as data:
        meta = json.loads(str(data["metadata"].item()))
        base, delta = data["base"], data["delta"]
        corners, sizes = data["corners"], data["sizes"]
    if (meta.get("version") != 1 or meta.get("id") != profile["id"]
            or meta.get("jaw_width") != width or meta.get("node") != node):
        raise ValueError("transfer identity, width, node or version mismatch")
    if (base.ndim != 2 or base.shape[1] != 3 or not len(base) or base.shape != delta.shape
            or base.dtype != "<f4" or delta.dtype != "<f4"
            or not np.isfinite(base).all() or not np.isfinite(delta).all()):
        raise ValueError("invalid native position or identity delta array")
    if (corners.ndim != 1 or sizes.ndim != 1 or not len(sizes)
            or corners.dtype != "<i4" or sizes.dtype != "<i4" or sizes.min() < 3
            or sizes.sum() != len(corners) or corners.min() < 0 or corners.max() >= len(base)):
        raise ValueError("invalid native polygon map")
    if np.linalg.norm(delta, axis=1).max() > abs(width) * np.ptp(base[:, 0]) + 1e-9:
        raise ValueError("identity displacement exceeds the requested width")
    if width and not delta.any():
        raise ValueError("empty nonzero identity map")
    return meta, base, delta, corners, sizes


def match_vertices(base, points):
    """Allow seam duplicates but never choose between competing native vertices."""
    lookup = {tuple(point): i for i, point in enumerate(base)}
    if len(lookup) != len(base):
        raise ValueError("coincident native vertices are ambiguous")
    ids = np.array([lookup.get(tuple(point), -1) for point in points])
    missing = np.flatnonzero(ids < 0)
    if len(missing):
        # Sorting by X bounds the candidate set even for an entirely wrong asset.
        order = base[:, 0].argsort()
        xs = base[order, 0].astype(float)
        for i in missing:
            value = points[i].astype(float)
            low, high = np.searchsorted(xs, [value[0] - TOLERANCE, value[0] + TOLERANCE])
            candidates = order[low:high]
            hits = candidates[np.linalg.norm(base[candidates] - value, axis=1) <= TOLERANCE]
            if len(hits) != 1:
                raise ValueError(f"head vertex {i} has {len(hits)} matches within tolerance")
            ids[i] = hits[0]
    if len(np.unique(ids)) != len(base):
        raise ValueError("native head is not fully represented")
    return ids


def _oriented(a, b, c):
    if a == b or b == c or a == c:
        raise ValueError("repeated triangle vertex")
    return min((a, b, c), (b, c, a), (c, a, b))


def check_topology(corners, sizes, triangles):
    """Peel oriented ears so only in-polygon diagonal changes are accepted."""
    if int(np.sum(sizes, dtype=np.int64)) - 2 * len(sizes) != len(triangles):
        raise ValueError("different triangle count")
    remaining = Counter(_oriented(*tri) for tri in triangles.tolist())
    start = 0
    for size in sizes.tolist():
        polygon = corners[start:start + size].tolist()
        start += size
        if len(set(polygon)) != size:
            raise ValueError("repeated polygon vertex")
        while len(polygon) >= 3:
            for i in range(len(polygon)):
                key = _oriented(polygon[i-2], polygon[i-1], polygon[i])
                if remaining[key]:
                    remaining[key] -= 1
                    polygon.pop(i-1)
                    break
            else:
                raise ValueError(f"polygon topology or winding differs at corner {start-size}")


def accessor(doc, stream, offset, index, kind):
    if type(index) is not int or not 0 <= index < len(doc["accessors"]):
        raise ValueError("invalid accessor index")
    acc = doc["accessors"][index]
    view_index = acc.get("bufferView")
    if type(view_index) is not int or not 0 <= view_index < len(doc["bufferViews"]):
        raise ValueError("missing or invalid buffer view")
    view = doc["bufferViews"][view_index]
    allowed = {5126: "<f4"} if kind == "VEC3" else {5121: "u1", 5123: "<u2", 5125: "<u4"}
    dtype = allowed.get(acc["componentType"])
    if (not dtype or acc["type"] != kind or "sparse" in acc or acc.get("normalized")
            or view.get("extensions") or view.get("buffer") != 0):
        raise ValueError("expected plain, uncompressed head data")
    width = 3 if kind == "VEC3" else 1
    stride = np.dtype(dtype).itemsize * width
    start, local, count = view.get("byteOffset", 0), acc.get("byteOffset", 0), acc["count"]
    size = stride * count
    if (view.get("byteStride", stride) != stride or min(start, local) < 0 or count < 1
            or local + size > view["byteLength"]
            or start + local + size > doc["buffers"][0]["byteLength"]):
        raise ValueError("invalid head accessor range or stride")
    stream.seek(offset + start + local)
    return np.frombuffer(stream.read(size), dtype=dtype).reshape(count, width)


def adjusted_normals(old, new, normal, faces):
    """Transport existing split normals by the local change of surface direction."""
    def aggregate(points):
        a, b, c = points.astype(float)[faces].transpose(1, 0, 2)
        cross = np.cross(b - a, c - a)
        vector = np.zeros_like(points, dtype=float)
        for i in range(3):
            np.add.at(vector, faces[:, i], cross)
        return cross, vector / np.maximum(1e-20, np.linalg.norm(vector, axis=1, keepdims=True))

    before, a = aggregate(old)
    after, b = aggregate(new)
    if np.any((np.linalg.norm(before, axis=1) > 1e-12) & ((before * after).sum(1) <= 0)):
        raise ValueError("jaw adjustment reverses or collapses a triangle")
    axis = np.cross(a, b)
    dot = (a * b).sum(1)
    if np.any(dot < -.999):
        raise ValueError("unstable normal rotation")
    first = np.cross(axis, normal)
    return (normal + first + np.cross(axis, first) / (1 + dot[:, None])).astype("<f4")


def patch(doc, stream, offset, mapping):
    meta, base, delta, corners, sizes = mapping
    nodes = [n for n in doc["nodes"] if n.get("name") == meta["node"] and "mesh" in n]
    if len(nodes) != 1 or "skin" not in nodes[0]:
        raise ValueError("expected one skinned head mesh")
    index = nodes[0]["mesh"]
    skin = nodes[0]["skin"]
    if type(skin) is not int or not 0 <= skin < len(doc.get("skins", [])):
        raise ValueError("invalid head skin")
    if type(index) is not int or not 0 <= index < len(doc["meshes"]):
        raise ValueError("invalid head mesh")
    if sum(n.get("mesh") == index for n in doc["nodes"]) != 1:
        raise ValueError("shared head mesh")
    parts = doc["meshes"][index]["primitives"]
    positions, normals, triangles = [], [], []
    start = 0
    for prim in parts:
        attrs = prim["attributes"]
        if (prim.get("mode", 4) != 4 or "TANGENT" in attrs or prim.get("extensions")
                or not {"JOINTS_0", "WEIGHTS_0", "POSITION", "NORMAL"} <= attrs.keys()):
            raise ValueError("unsupported head primitive")
        pos = accessor(doc, stream, offset, attrs["POSITION"], "VEC3")
        normal = accessor(doc, stream, offset, attrs["NORMAL"], "VEC3")
        tri = accessor(doc, stream, offset, prim["indices"], "SCALAR").reshape(-1, 3)
        if (tri.max() >= len(pos) or normal.shape != pos.shape or not np.isfinite(pos).all()
                or not np.isfinite(normal).all()):
            raise ValueError("invalid head coordinates or indices")
        triangles.append(tri.astype(np.int64) + start)
        start += len(pos)
        positions.append(pos)
        normals.append(normal)
    points = np.vstack(positions)
    ids = match_vertices(base, points)
    check_topology(corners, sizes, ids[np.vstack(triangles)])
    error = np.linalg.norm(points - base[ids], axis=1)
    new = points + delta[ids]
    payload = bytearray()
    original = doc["buffers"][0]["byteLength"]
    payload.extend(bytes(-original % 4))

    def append(values):
        doc["bufferViews"].append(dict(buffer=0, byteOffset=original+len(payload),
                                       byteLength=values.nbytes, target=34962))
        doc["accessors"].append(dict(bufferView=len(doc["bufferViews"])-1, count=len(values),
                                     componentType=5126, type="VEC3", min=values.min(0).tolist(),
                                     max=values.max(0).tolist()))
        payload.extend(values.astype("<f4", copy=False).tobytes())
        return len(doc["accessors"]) - 1

    start = 0
    for prim, pos, norm, tri in zip(parts, positions, normals, triangles):
        updated = new[start:start+len(pos)]
        if not np.array_equal(pos, updated):
            mapped = adjusted_normals(pos, updated, norm, tri-start)
            prim["attributes"].update(POSITION=append(updated), NORMAL=append(mapped))
        start += len(pos)
    doc["buffers"][0]["byteLength"] += len(payload)
    facts = dict(meta, native_vertices=len(base), export_vertices=len(points),
                 changed_vertices=int((points != new).any(axis=1).sum()), triangles=sum(map(len, triangles)),
                 max_match_mm=float(error.max()*1000), max_shift_mm=float(np.linalg.norm(new-points, axis=1).max()*1000))
    doc.setdefault("extras", {})[MARKER] = facts
    return payload, facts


def generate(source: Path, profile: Path, transfer: Path, out: Path) -> dict:
    if out.exists() or out.is_symlink():
        raise FileExistsError(out)
    if out.suffix.lower() != ".glb":
        raise ValueError("expected new GLB path")
    config = parse(profile.read_bytes())
    mapping = load_map(transfer, config)
    with source.open("rb") as stream:
        doc, tail = _read(stream)
        length, kind = struct.unpack("<I4s", stream.read(8))
        offset = stream.tell()
        if (kind != b"BIN\0" or tail != length + 8 or len(doc["buffers"]) != 1
                or "uri" in doc["buffers"][0] or not 0 <= length-doc["buffers"][0]["byteLength"] <= 3
                or any("uri" in x and not x["uri"].startswith("data:") for x in doc.get("images", []))):
            raise ValueError("expected a self-contained single BIN")
        if MARKER in doc.get("extras", {}):
            raise ValueError("identity already applied")
        doc, receipt = apply_outfit(doc, {"outfit_defaults": {}, **config})
        original = doc["buffers"][0]["byteLength"]
        payload, facts = patch(doc, stream, offset, mapping)
        raw = json.dumps(doc, ensure_ascii=False, allow_nan=False, separators=(",", ":")).encode()
        raw += b" " * (-len(raw) % 4)
        size = 28 + len(raw) + original + len(payload)
        header = struct.pack("<4sIIII", b"glTF", 2, size, len(raw), 0x4e4f534a)
        stream.seek(offset)
        out.parent.mkdir(parents=True, exist_ok=True)
        target = out.open("xb")
        try:
            with target:
                target.write(header)
                target.write(raw)
                target.write(struct.pack("<I4s", original + len(payload), b"BIN\0"))
                left = original
                while left:
                    block = stream.read(min(left, 1 << 20))
                    if not block:
                        raise ValueError("truncated source BIN")
                    target.write(block)
                    left -= len(block)
                target.write(payload)
                if target.tell() != size:
                    raise ValueError("output size mismatch")
        except BaseException:
            out.unlink(missing_ok=True)
            raise
    receipt["unverified"] = list(receipt["unverified"]) + ["face appearance, contact and expression playback"]
    return {**receipt, "face_transfer": facts, "output": str(out), "output_sha256": sha(out)}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("source", "profile", "transfer", "out"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        result = generate(args.source, args.profile, args.transfer, args.out)
    except (OSError, ValueError, KeyError, TypeError, struct.error) as exc:
        parser.error(str(exc))
    json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
    print()


if __name__ == "__main__":
    main()
