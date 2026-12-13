"""Flag short angular detours for playback. This is a key scan, not a physics verdict."""
import math
import struct


def angle(a, b):
    dot = sum(x*y for x, y in zip(a, b))
    return 2 * math.degrees(math.acos(min(1., abs(dot))))


def detours(times, rotations):
    if len(times) != len(rotations) or not all(map(math.isfinite, times)):
        raise ValueError("invalid rotation timeline")
    keys = []
    for q in rotations:
        length = math.hypot(*q)
        if not math.isfinite(length) or length < 1e-8:
            raise ValueError("invalid joint quaternion")
        keys.append(tuple(v / length for v in q))
    if any(b <= a for a, b in zip(times, times[1:])):
        raise ValueError("non-increasing rotation timeline")
    steps = [angle(a, b) for a, b in zip(keys, keys[1:])]
    flagged = set()
    for i in range(1, len(keys) - 1):
        if times[i+1] - times[i-1] > .100001:
            continue
        prev, nxt = keys[i-1], keys[i+1]
        a, b = steps[i-1:i+1]
        if min(a, b) < 70:
            continue
        direct = angle(prev, nxt)
        if a + b - direct >= 120:
            flagged.add(i)
            yield dict(time_s=round(times[i], 6), in_deg=round(a, 3),
                       out_deg=round(b, 3), direct_deg=round(direct, 3))

    # Baking a full turn into small increments can hide it from the three-key test.
    # A sliding sum keeps the scan linear even for dense subframe sampling.
    start = 0
    travel = 0.
    for end, step in enumerate(steps, 1):
        travel += step
        while start < end and times[end] - times[start] > .100001:
            travel -= steps[start]
            start += 1
        if travel < 300 or end - start < 3:
            continue
        direct = angle(keys[start], keys[end])
        if travel - direct < 240:
            continue
        if not any(i in flagged for i in range(start + 1, end)):
            mid = start + 1
            incoming = steps[start]
            while mid < end - 1 and incoming + steps[mid] / 2 < travel / 2:
                incoming += steps[mid]
                mid += 1
            yield dict(time_s=round(times[mid], 6), in_deg=round(incoming, 3),
                       out_deg=round(travel - incoming, 3), direct_deg=round(direct, 3))
        start, travel = end, 0.


def values(f, doc, index, start, size, width):
    acc = doc["accessors"][index]
    if "sparse" in acc or "bufferView" not in acc:
        return None
    view = doc["bufferViews"][acc["bufferView"]]
    if view["buffer"] != 0 or view.get("extensions") or acc["componentType"] != 5126:
        return None
    if acc["type"] != {1: "SCALAR", 4: "VEC4"}[width]:
        raise ValueError("unexpected sampler accessor type")
    stride = view.get("byteStride", width*4)
    off, count = acc.get("byteOffset", 0), acc["count"]
    base = view.get("byteOffset", 0)
    length = (count - 1)*stride + width*4
    if (min(off, base) < 0 or count <= 0 or not width*4 <= stride <= 252 or
            off + length > view["byteLength"] or base + off + length > size):
        raise ValueError("rotation data outside GLB buffer")
    f.seek(start + base + off)
    raw = f.read(length)
    unpack = struct.Struct("<" + "f"*width).unpack_from
    return [unpack(raw, i*stride) for i in range(count)]


def screen(path, doc, bones):
    checked, skipped, findings = 0, 0, []
    with path.open("rb") as f:
        f.seek(12)
        length, = struct.unpack("<I", f.read(4))
        f.seek(20 + length)
        chunk = f.read(8)
        if len(chunk) != 8 or chunk[4:] != b"BIN\x00":
            raise ValueError("missing GLB binary chunk")
        start, size = f.tell(), struct.unpack_from("<I", chunk)[0]
        if start + size > path.stat().st_size:
            raise ValueError("truncated GLB binary chunk")
        joints = {i for skin in doc["skins"] for i in skin["joints"]}
        for clip in doc.get("animations", []):
            for channel in clip["channels"]:
                target = channel["target"]
                node = target.get("node")
                if target.get("path") != "rotation" or node not in joints:
                    continue
                name = doc["nodes"][node].get("name")
                if name not in bones:
                    continue
                sp = clip["samplers"][channel["sampler"]]
                times = values(f, doc, sp["input"], start, size, 1)
                rotations = values(f, doc, sp["output"], start, size, 4)
                if times is None or rotations is None:
                    skipped += 1
                    continue
                if sp.get("interpolation") == "CUBICSPLINE":
                    rotations = rotations[1::3]
                checked += 1
                for event in detours([t[0] for t in times], rotations):
                    findings.append({"clip": clip.get("name"), "bone": name, **event})
    return {"checked_tracks": checked, "skipped_tracks": skipped, "review": findings}
