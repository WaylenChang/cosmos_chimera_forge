"""Prioritize GLB regression checks. A narrower queue never grants artistic approval."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import struct

from character_profile import read_glb, write_new


def payload(file):
    file.seek(12)
    length, = struct.unpack("<I", file.read(4))
    file.seek(20 + length)
    size, kind = struct.unpack("<I4s", file.read(8))
    if kind != b"BIN\0" or file.tell() + size != file.seek(0, 2):
        raise ValueError("expected one embedded BIN chunk")
    file.seek(28 + length)
    return size


def owners(doc):
    """Only classify packed, dedicated sampler outputs. All else needs broad review."""
    used = set()
    for mesh in doc.get("meshes", []):
        for p in mesh["primitives"]:
            used.add(p.get("indices"))
            used.update(p["attributes"].values())
            for target in p.get("targets", []):
                used.update(target.values())
    used.update(s.get("inverseBindMatrices") for s in doc.get("skins", []))
    outputs = defaultdict(list)
    names = set()
    for clip in doc.get("animations", []):
        name = clip.get("name")
        if not name or name in names:
            return {}
        names.add(name)
        for sampler in clip["samplers"]:
            used.add(sampler["input"])
        for channel in clip["channels"]:
            target = channel["target"]
            if "node" not in target:
                return {}
            index = clip["samplers"][channel["sampler"]]["output"]
            node = target["node"]
            outputs[index].append((name, node, doc["nodes"][node].get("name"), target["path"]))
    by_view = defaultdict(list)
    for i, acc in enumerate(doc["accessors"]):
        if "bufferView" in acc:
            by_view[acc["bufferView"]].append(i)
        if "sparse" in acc:
            for part in ("indices", "values"):
                by_view[acc["sparse"][part]["bufferView"]].append(None)
    images = {img.get("bufferView") for img in doc.get("images", [])}
    result = {}
    for i, refs in outputs.items():
        acc = doc["accessors"][i]
        if "sparse" in acc or "bufferView" not in acc:
            continue
        vi = acc["bufferView"]
        view = doc["bufferViews"][vi]
        width = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}.get(acc["type"])
        if (i in used or vi in images or len(by_view[vi]) != 1 or not width
                or acc["componentType"] != 5126 or acc.get("byteOffset", 0)
                or "byteStride" in view or "extensions" in view
                or view["byteLength"] != acc["count"] * width * 4):
            continue
        result[vi] = (i, refs)
    return result


def changed_views(a, b, doc, size):
    pos = 0
    views = sorted((v.get("byteOffset", 0), i, v) for i, v in enumerate(doc["bufferViews"]))
    # Sparse mesh shapes may reuse byte ranges. Shared ranges must stay identical.
    spans = []
    for start, i, view in views:
        end = start + view["byteLength"]
        if view["buffer"] != 0 or not 0 <= start < end <= size:
            yield None
            return
        if spans and start < spans[-1][1]:
            left, right, _ = spans.pop()
            spans.append((left, max(right, end), None))
        else:
            spans.append((start, end, i))
    for start, end, i in spans + [(size, size, None)]:
        for limit, key in ((start, None), (end, i)):
            while pos < limit:
                length = min(limit - pos, 1024 * 1024)
                if a.read(length) != b.read(length):
                    yield key
                pos += length


def compare(before, after):
    first, old = read_glb(before)
    second, new = read_glb(after)
    report = dict(before=old, after=new, scope="full", tracks=[])
    if old == new:
        return dict(report, scope="identical")
    if (first.get("bufferViews") != second.get("bufferViews")
            or len(first.get("buffers", [])) != 1 or "uri" in first["buffers"][0]):
        return report
    with before.open("rb") as a, after.open("rb") as b:
        size = payload(a)
        if payload(b) != size:
            return report
        changed = set(changed_views(a, b, first, size))
    if None in changed or not changed:
        return report
    lookup = owners(first)
    if not changed.issubset(lookup):
        return report
    tracks = set()
    for view in changed:
        i, refs = lookup[view]
        if i >= len(second.get("accessors", [])):
            return report
        for key in ("min", "max"):
            for doc in (first, second):
                doc["accessors"][i].pop(key, None)
        tracks.update(refs)
    if first != second:
        return report
    return dict(report, scope="motion", tracks=[
        dict(clip=clip, node=node, name=name, path=path)
        for clip, node, name, path in sorted(tracks)])


def queue(before, after, stem):
    if not stem or Path(stem).name != stem or "/" in stem or "\\" in stem:
        raise ValueError("expected a model stem")
    assets = {}
    for tag, suffix in (("full", ".glb"), ("lod", "_LOD1.glb")):
        assets[tag] = compare(before / (stem + suffix), after / (stem + suffix))
    scopes = {a["scope"] for a in assets.values()}
    clips = sorted({row["clip"] for a in assets.values() for row in a["tracks"]})
    return dict(assets=assets, scope="full" if "full" in scopes else
                "motion" if clips else "identical", priority_clips=clips,
                art_approved=False, native_checked=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("before", "after", "out"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--stem", required=True)
    args = parser.parse_args()
    result = queue(args.before, args.after, args.stem)
    write_new(args.out, result)
    print(result["scope"], result["priority_clips"])
