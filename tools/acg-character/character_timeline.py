"""Read-only glTF clip timing. An early fixed key never authorizes trimming."""
import argparse
from contextlib import contextmanager
from collections import Counter
import hashlib
import json
import math
import mmap
from pathlib import Path
import struct

from character_profile import read_glb


def _item(items, index):
    if type(index) is not int or not 0 <= index < len(items):
        raise ValueError(f"invalid index {index}")
    return items[index]


def _block(doc, binary, source, count, fmt):
    view = _item(doc["bufferViews"], source["bufferView"])
    if view["buffer"] != 0 or view.get("extensions"):
        raise ValueError("unsupported animation buffer view")
    row = struct.Struct("<" + fmt)
    base, off = view.get("byteOffset", 0), source.get("byteOffset", 0)
    length, stride = view["byteLength"], view.get("byteStride", row.size)
    align = min(row.size, 4)
    if (any(type(v) is not int for v in (count, base, off, length, stride))
            or min(base, off) < 0 or count < 1 or not row.size <= stride <= 252
            or (base + off) % align or stride % align or base + length > len(binary)
            or off + (count - 1) * stride + row.size > length):
        raise ValueError("invalid animation buffer bounds")
    if stride == row.size:
        return list(row.iter_unpack(binary[base + off:base + off + count * stride]))
    return [row.unpack_from(binary, base + off + i*stride) for i in range(count)]


def _rows(doc, binary, index, kind):
    acc = _item(doc["accessors"], index)
    if acc.get("normalized") or acc["componentType"] != 5126 or acc["type"] != kind:
        raise ValueError(f"expected FLOAT {kind} for accessor {index}")
    count = acc["count"]
    if type(count) is not int or not 0 < count <= 10_000_000:
        raise ValueError("invalid or oversized animation accessor")
    fmt = {"SCALAR": "f", "VEC3": "3f", "VEC4": "4f"}[kind]
    if "bufferView" in acc:
        values = _block(doc, binary, acc, count, fmt)
    else:
        values = [(0.,) * (struct.calcsize("<" + fmt) // 4)] * count
    if "sparse" in acc:
        sparse = acc["sparse"]
        size, indices = sparse["count"], sparse["indices"]
        if type(size) is not int or not 0 < size <= count:
            raise ValueError("invalid sparse count")
        idx_fmt = {5121: "B", 5123: "H", 5125: "I"}[indices["componentType"]]
        ids = _block(doc, binary, indices, size, idx_fmt)
        updates = _block(doc, binary, sparse["values"], size, fmt)
        previous = -1
        for (i,), value in zip(ids, updates):
            if not previous < i < count:
                raise ValueError("invalid sparse animation indices")
            values[i] = value
            previous = i
    return values


def _active(values, count, path, mode, epsilon):
    width = len(values) // count
    factor = 3 if mode == "CUBICSPLINE" else 1
    if (width < 1 or width % factor or width * count != len(values)
            or (path != "weights" and width != factor)):
        raise ValueError("sampler output count does not match its times")
    if not all(math.isfinite(x) for row in values for x in row):
        raise ValueError("non-finite animation output")
    if path == "weights":
        values = [tuple(v[0] for v in values[i:i+width]) for i in range(0, len(values), width)]
    tangent = False
    if factor == 3:
        size = len(values[0]) // 3 if path == "weights" else 0
        if size:
            values = [row[i:i+size] for row in values for i in range(0, len(row), size)]
        # First incoming and last outgoing tangents are not used.
        tangent = any(x != 0 for k in range(count-1)
                      for row in values[3*k+2:3*k+4] for x in row)
        values = values[1::3]
    if path == "rotation":
        if any(math.hypot(*q) < 1e-8 for q in values):
            raise ValueError("zero quaternion")
        if factor == 1:
            a, b, c, d = values[0]
            values = [(x, y, z, w) if a*x+b*y+c*z+d*w >= 0 else (-x, -y, -z, -w)
                      for x, y, z, w in values]
    return tangent or any(max(col)-min(col) > epsilon for col in zip(*values))


def _frame(value):
    rounded = round(value)
    return rounded if abs(value-rounded) < 1e-4 else round(value, 6)


def _clip(doc, binary, clip, fps, epsilon, track_log):
    times, activity, tracks = {}, {}, {}
    groups = {False: Counter(), True: Counter()}
    types = Counter()
    active_ends = []
    for channel in clip["channels"]:
        target = channel["target"]
        node = _item(doc["nodes"], target["node"])
        path = target["path"]
        kind = {"translation": "VEC3", "scale": "VEC3", "rotation": "VEC4", "weights": "SCALAR"}[path]
        sampler = _item(clip["samplers"], channel["sampler"])
        mode = sampler.get("interpolation", "LINEAR")
        if mode not in ("LINEAR", "STEP", "CUBICSPLINE"):
            raise ValueError(f"unsupported interpolation {mode}")
        ti, vi = sampler["input"], sampler["output"]
        if ti not in times:
            seconds = [v[0] for v in _rows(doc, binary, ti, "SCALAR")]
            if (not all(math.isfinite(v) and v >= 0 for v in seconds)
                    or any(a >= b for a, b in zip(seconds, seconds[1:]))):
                raise ValueError("expected strictly increasing finite non-negative times")
            frames = [_frame(t*fps) for t in seconds]
            times[ti] = (frames[0], frames[-1], len(frames),
                         hashlib.sha256(json.dumps(frames).encode()).hexdigest())
        start, end, count, signature = times[ti]
        key = vi, count, path, mode
        if key not in activity:
            activity[key] = _active(_rows(doc, binary, vi, kind), count, path, mode, epsilon)
        moving = activity[key]
        groups[moving][start] += 1
        types[f"{'active' if moving else 'fixed'}:{path}@{start}"] += 1
        if moving:
            active_ends.append(end)
        name = node.get("name") or f"#{target['node']}"
        track = (name, path, target["node"])
        if track in tracks:
            raise ValueError(f"duplicate channel {name}.{path}")
        tracks[track] = (start, end, count, mode, signature, moving)
    if not tracks:
        raise ValueError("no channels")
    start = min(t[0] for t in times.values())
    end = max(t[1] for t in times.values())
    span = _frame(end-start)
    active_start = min(groups[True], default=None)
    fingerprint = sorted((n, p, *v) for (n, p, _), v in tracks.items())
    if track_log is not None:
        track_log.update(fingerprint)
    anchors = sorted(f"{n}.{p}" for n, p, s, *_ in fingerprint
                     if active_start is not None and s < active_start)
    return dict(start_frame=start, end_frame=end, span_frames=span, fixed_before_active=anchors,
                grid_samples=span+1 if isinstance(span, int) else None,
                active_start=active_start, active_end=max(active_ends, default=None),
                fixed_starts={str(k): v for k, v in groups[False].items()},
                active_starts={str(k): v for k, v in groups[True].items()},
                fixed_lead=active_start is not None and active_start > start,
                track_groups=dict(types),
                timing_sha256=hashlib.sha256(json.dumps(fingerprint).encode()).hexdigest())


def audit_timeline(doc: dict, binary: bytes, profile: dict | None = None, *, _tracks=None) -> dict:
    """binary is the BIN chunk payload. End frames are absolute, not sample counts."""
    profile = {} if profile is None else profile
    if not isinstance(profile, dict):
        raise ValueError("timeline settings must be an object")
    fps = profile.get("fps", 30)
    epsilon = profile.get("epsilon", 1e-6)
    expected = profile.get("end_frames", {})
    nominal = profile.get("nominal_frames", {})
    if (set(profile) - {"fps", "epsilon", "end_frames", "nominal_frames"}
            or not isinstance(expected, dict) or not isinstance(nominal, dict)
            or any(not isinstance(k, str) or not k for k in expected.keys() | nominal.keys())
            or any(type(n) not in (int, float) or not math.isfinite(n) or n < 0
                   for n in [fps, epsilon, *expected.values(), *nominal.values()]) or not fps):
        raise ValueError("invalid timeline settings")
    errors, warnings, clips = [], [], {}
    for index, clip in enumerate(doc.get("animations", [])):
        name = clip.get("name") or f"#{index}"
        if not isinstance(name, str):
            errors.append(f"clip {index}: invalid name")
            continue
        if name in clips:
            errors.append(f"{name}: duplicate clip")
            continue
        try:
            log = None if _tracks is None else _tracks.setdefault(name, Counter())
            row = _clip(doc, binary, clip, fps, epsilon, log)
        except (KeyError, TypeError, ValueError, OverflowError, struct.error) as exc:
            errors.append(f"{name}: cannot inspect timing ({exc})")
            continue
        clips[name] = row
        if row["fixed_lead"]:
            warnings.append(f"{name}: fixed F{row['start_frame']} before active F{row['active_start']}")
        if name in nominal:
            length = nominal[name]
            row["length_matches"] = [k for k in ("end_frame", "span_frames", "grid_samples")
                                     if row[k] is not None and abs(row[k]-length) <= 1e-4]
            if not row["length_matches"]:
                warnings.append(f"{name}: review nominal length {length} vs F{row['start_frame']}..F{row['end_frame']}")
        if name in expected and abs(row["end_frame"]-expected[name]) > 1e-4:
            errors.append(f"{name}: end F{row['end_frame']}, expected F{expected[name]}")
    warnings.extend(f"{n}: missing nominal clip" for n in sorted(nominal.keys()-clips.keys()))
    if not clips:
        errors.append("no readable animation clips")
    errors.extend(f"{n}: missing expected clip" for n in sorted(expected.keys()-clips.keys()))
    return dict(errors=errors, warnings=warnings, facts=dict(fps=fps, epsilon=epsilon, clips=clips))


@contextmanager
def mapped_glb(path):
    path = Path(path)
    doc, sha = read_glb(path)
    with path.open("rb") as stream, mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ) as data:
        pos = 20 + struct.unpack_from("<I", data, 12)[0]
        if pos+8 > len(data) or data[pos+4:pos+8] != b"BIN\x00":
            raise ValueError("missing GLB binary chunk")
        size = struct.unpack_from("<I", data, pos)[0]
        length = doc["buffers"][0]["byteLength"]
        if (type(length) is not int or length < 0 or size % 4
                or pos+8+size > len(data) or not 0 <= size-length <= 3):
            raise ValueError("invalid GLB binary chunk size")
        with memoryview(data)[pos+8:pos+8+length] as buf:
            yield doc, sha, buf


def audit_file(path, profile=None, *, _tracks=None):
    with mapped_glb(path) as (doc, sha, buf):
        result = audit_timeline(doc, buf, profile, _tracks=_tracks)
    result["facts"]["sha256"] = sha
    return result


def audit_pair(full, lod, profile=None):
    left, right = {}, {}
    results = {"full": audit_file(full, profile, _tracks=left),
               "lod": audit_file(lod, profile, _tracks=right)}
    facts = {key: v["facts"] for key, v in results.items()}
    errors = [f"{tag}: {e}" for tag, result in results.items() for e in result["errors"]]
    warnings = [f"{tag}: {w}" for tag, result in results.items() for w in result["warnings"]]
    differences = facts["differences"] = {}
    tracks = facts["track_differences"] = {}
    a, b = facts["full"]["clips"], facts["lod"]["clips"]
    for name in sorted(a.keys() | b.keys()):
        if name not in a or name not in b:
            differences[name] = ["missing"]
            errors.append(f"{name}: missing from {'full' if name not in a else 'lod'}")
        elif a[name] != b[name]:
            fields = differences[name] = [k for k, v in a[name].items() if v != b[name][k]]
            if "timing_sha256" in fields:
                tracks[name] = {label: [dict(node=n, path=p, start=s, end=e, keys=k,
                                              interpolation=m, grid_hash=h, active=a)
                                        for n, p, s, e, k, m, h, a in delta.elements()]
                                for label, delta in (("full", left[name]-right[name]),
                                                     ("lod", right[name]-left[name]))}
            dest = errors if "end_frame" in fields else warnings
            dest.append(f"{name}: LOD timing review ({', '.join(fields)})")
    return dict(errors=errors, warnings=warnings, facts=facts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("full", type=Path)
    parser.add_argument("lod", type=Path, nargs="?")
    parser.add_argument("--fps", type=float, default=30)
    parser.add_argument("--spec", type=Path, help="JSON with actions [{id, frames}] for nominal review")
    args = parser.parse_args()
    config = {"fps": args.fps}
    if args.spec:
        actions = json.loads(args.spec.read_bytes())["actions"]
        config["nominal_frames"] = {row["id"]: row["frames"] for row in actions}
        if len(actions) != len(config["nominal_frames"]):
            parser.error("duplicate clip ID in spec")
    report = (audit_pair(args.full, args.lod, config) if args.lod
              else audit_file(args.full, config))
    print(json.dumps(report, ensure_ascii=False, allow_nan=False, indent=2))
    raise SystemExit(int(bool(report["errors"])))
