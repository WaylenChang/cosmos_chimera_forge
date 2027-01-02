"""Measure side-view normal reversals on one isolated GLB skin. Diagnostic only."""

import argparse
import hashlib
import json
import math
import struct
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter1d

from character_face_transfer import accessor
from character_outfit import _read


def unit(v):
    length = np.linalg.norm(v, axis=-1, keepdims=True)
    if not np.isfinite(length).all() or (length < 1e-10).any():
        raise ValueError("missing, invalid or opposing normals in sample")
    return v / length


def load_skin(path, name, weights):
    """Read mesh-local geometry. No rig, node matrix, skinning or material evaluation."""
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
        doc, tail = _read(stream)
        size, kind = struct.unpack("<I4s", stream.read(8))
        offset = stream.tell()
        if (kind != b"BIN\0" or tail != size + 8 or len(doc["buffers"]) != 1
                or "uri" in doc["buffers"][0] or not 0 <= size - doc["buffers"][0]["byteLength"] <= 3):
            raise ValueError("expected one embedded GLB buffer")
        nodes = [n for n in doc["nodes"] if n.get("name") == name and "mesh" in n]
        if len(nodes) != 1:
            raise ValueError("specify one unique skin node")
        mesh = doc["meshes"][nodes[0]["mesh"]]
        if len(mesh["primitives"]) != 1:
            raise ValueError("isolate the skin primitive before scanning")
        part = mesh["primitives"][0]
        if part.get("mode", 4) != 4 or "indices" not in part:
            raise ValueError("expected indexed triangles")

        def vector(key):
            return accessor(doc, stream, offset, key, "VEC3").astype(float)

        attrs = part["attributes"]
        points, normals = vector(attrs["POSITION"]), vector(attrs["NORMAL"])
        faces = accessor(doc, stream, offset, part["indices"], "SCALAR").reshape(-1, 3)
        if normals.shape != points.shape or faces.max() >= len(points):
            raise ValueError("inconsistent face or normal indices")
        names = mesh.get("extras", {}).get("targetNames", [])
        for key, weight in weights.items():
            if names.count(key) != 1 or not math.isfinite(weight):
                raise ValueError(f"invalid or ambiguous target {key}")
            target = part["targets"][names.index(key)]
            for attr, values in (("POSITION", points), ("NORMAL", normals)):
                if attr in target:
                    delta = vector(target[attr])
                    if delta.shape != values.shape:
                        raise ValueError("inconsistent morph count")
                    values += weight * delta
    if not np.isfinite(points).all() or not np.isfinite(normals).all():
        raise ValueError("non-finite skin data")
    return points * 1000, normals, faces, digest


def grid(bounds, step):
    lo, hi = bounds
    count = (hi - lo) / step
    if not 1 <= count <= 4095 or abs(round(count) - count) > 1e-6:
        raise ValueError("use increasing bounds spanning 1 to 4095 whole steps")
    return np.linspace(lo, hi, round(count) + 1)


def profiles(points, normals, faces, heights, depths):
    """Rasterize both outermost X surfaces on the same ordered Y,Z grid."""
    a, b, c = points[faces].transpose(1, 0, 2)
    area = np.cross(b - a, c - a)
    geo = np.zeros_like(points)
    for corner in faces.T:
        np.add.at(geo, corner, area)
    geo /= np.maximum(np.linalg.norm(geo, axis=1, keepdims=True), 1e-12)
    fields = np.column_stack((points[:, 0], geo, normals))
    low, high = np.minimum(np.minimum(a, b), c), np.maximum(np.maximum(a, b), c)
    rows = np.searchsorted(heights, low[:, 1])
    ends = np.searchsorted(heights, high[:, 1], "right")
    cols = np.searchsorted(depths, low[:, 2])
    stops = np.searchsorted(depths, high[:, 2], "right")
    images = {side: np.full((len(heights), len(depths), 7), np.nan) for side in (-1, 1)}
    for i in np.flatnonzero((rows < ends) & (cols < stops) & (np.abs(area[:, 0]) > 1e-10)):
        row, col = np.s_[rows[i]:ends[i]], np.s_[cols[i]:stops[i]]
        y = heights[row, None] - a[i, 1]
        z = depths[None, col] - a[i, 2]
        u, v = b[i] - a[i], c[i] - a[i]
        s = (y * v[2] - z * v[1]) / area[i, 0]
        t = (z * u[1] - y * u[2]) / area[i, 0]
        inside = (s >= -1e-9) & (t >= -1e-9) & (s + t <= 1 + 1e-9)
        samples = np.stack((1 - s - t, s, t), axis=-1) @ fields[faces[i]]
        for sign, image in images.items():
            region = image[row, col]
            take = inside & (np.isnan(region[..., 0]) | (sign * (samples[..., 0] - region[..., 0]) > 0))
            region[take] = samples[take]
    if any(np.isnan(im).any() or np.any(side * im[..., 0] <= 0) for side, im in images.items()):
        raise ValueError("incomplete bilateral coverage including filter margins, adjust the box")
    return images


def rebound(degrees):
    """Largest upward reversal while descending, independently at each depth."""
    return (degrees - np.minimum.accumulate(degrees, axis=0)).max(axis=0)


def measure(image, depths, margin, sigma):
    result = {}
    for label, start in (("geometry", 1), ("authored", 4)):
        ny = unit(image[::-1, :, start:start+3])[..., 1]
        angle = np.degrees(np.arcsin(np.clip(ny, -1, 1)))
        rows = slice(margin, -margin or None)
        raw = rebound(angle[rows])
        filtered = gaussian_filter1d(angle, sigma, axis=0) if sigma else angle
        rise = rebound(filtered[rows])
        result[label] = dict(raw_max_deg=float(raw.max()), max_deg=float(rise.max()),
                             worst_z_mm=float(depths[rise.argmax()]), median_deg=float(np.median(rise)),
                             p90_deg=float(np.percentile(rise, 90)), columns_deg=rise.round(6).tolist())
    return result


def scan(path, node, weights, y, z, step, sigma):
    if not (math.isfinite(step) and math.isfinite(sigma) and step > 0 and 0 <= sigma / step <= 256):
        raise ValueError("invalid spacing or smoothing scale")
    height, depth = grid(y, step), grid(z, step)
    pad = math.ceil(4 * sigma / step)
    height = y[0] + step * np.arange(-pad, len(height) + pad)
    if len(height) * len(depth) > 1_000_000:
        raise ValueError("use a smaller region or coarser step")
    points, normals, faces, digest = load_skin(path, node, weights)
    sides = profiles(points, normals, faces, height, depth)
    return dict(sha256=digest, node=node, weights=weights, y_mm=y, z_mm=z, step_mm=step,
                sigma_mm=sigma, space="mesh-local mm, +Y up, +Z forward, descending Y",
                sides={key: measure(sides[sign], depth, pad, sigma / step)
                       for sign, key in ((-1, "-X"), (1, "+X"))})


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("model", type=Path)
    p.add_argument("--node", required=True)
    for axis in ("y", "z"):
        p.add_argument("--" + axis, type=float, nargs=2, required=True, metavar=("LOW_MM", "HIGH_MM"))
    p.add_argument("--step", type=float, default=0.25, help="grid spacing in mm")
    p.add_argument("--sigma", type=float, default=1.0, help="vertical Gaussian sigma in mm")
    p.add_argument("--weight", action="append", nargs=2, default=[], metavar=("TARGET", "VALUE"))
    try:
        args = p.parse_args()
        weights = {k: float(v) for k, v in args.weight}
        if len(weights) != len(args.weight):
            raise ValueError("duplicate weight")
        data = scan(args.model, args.node, weights, args.y, args.z, args.step, args.sigma)
        print(json.dumps(data, allow_nan=False, indent=2))
    except (ValueError, KeyError, IndexError, TypeError, OSError, struct.error) as error:
        p.error(str(error))


if __name__ == "__main__":
    main()
