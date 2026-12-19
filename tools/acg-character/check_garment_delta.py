"""Check a fixed-layout Astra garment edit against its source. Python 3.11+."""
import argparse
import math
import struct
from pathlib import Path

from check_astra22 import glb, require

ATTRIBUTES = {"POSITION", "JOINTS_0", "WEIGHTS_0"}


def payload(path):
    with path.open("rb") as stream:
        stream.seek(12)
        length, = struct.unpack("<I", stream.read(4))
        stream.seek(28 + length)
        return stream.read()


def check(old, new, before, after, owners):
    """Allow tightly packed wardrobe streams and explicit slot transfers only."""
    require(len(before) == len(after), "Buffer size changed")
    allowed_meshes = set()
    seen = set()
    for a, b in zip(old["nodes"], new["nodes"], strict=True):
        extra = a.get("extras", {})
        if not extra.get("wardrobeSlot"):
            continue
        allowed_meshes.update(extra["wardrobeMeshes"])
        name = a.get("name")
        if name in owners:
            require(name not in seen, f"Ambiguous owner: {name}")
            seen.add(name)
            target = b["extras"]
            require(target["wardrobeSlot"] == owners[name], f"Wrong slot: {name}")
            for key in ("wardrobeSlot", "wardrobeLabel", "reviewGarment"):
                extra[key] = target[key]
    require(seen == set(owners), "Missing transfer")
    protected = {n["mesh"] for n in old["nodes"] if "mesh" in n and not n.get("extras", {}).get("wardrobeSlot")}
    allowed_meshes -= protected
    allowed, locked = {}, set()
    for i, mesh in enumerate(old["meshes"]):
        for primitive in mesh["primitives"]:
            if "indices" in primitive:
                locked.add(primitive["indices"])
            for target in primitive.get("targets", []):
                locked.update(target.values())
            for key, index in primitive["attributes"].items():
                if i in allowed_meshes and key in ATTRIBUTES:
                    allowed[index] = key
                else:
                    locked.add(index)
    for anim in old.get("animations", []):
        for sample in anim["samplers"]:
            locked.update((sample["input"], sample["output"]))
    locked.update(s["inverseBindMatrices"] for s in old.get("skins", []) if "inverseBindMatrices" in s)
    safe = set(allowed) - locked
    views = old["bufferViews"]
    require(all("sparse" not in a for a in old["accessors"]), "Sparse accessors unsupported")
    end = 0
    for view in sorted(views, key=lambda v: v.get("byteOffset", 0)):
        start = view.get("byteOffset", 0)
        require(view.get("buffer", 0) == 0 and start >= end, "Overlapping or external buffer views")
        end = start + view["byteLength"]
    require(end <= len(before), "Invalid buffer range")
    reserved = {a["bufferView"] for i, a in enumerate(old["accessors"]) if i not in safe}
    reserved.update(image["bufferView"] for image in old.get("images", []) if "bufferView" in image)
    restored = bytearray(after)
    count = 0
    for i in safe:
        a, b = old["accessors"][i], new["accessors"][i]
        view = views[a["bufferView"]]
        require(view.get("buffer", 0) == 0 and "byteStride" not in view and "sparse" not in a,
                "Unsupported accessor layout")
        if a["bufferView"] in reserved:
            continue
        if allowed[i] == "POSITION":
            require(a["type"] == "VEC3" and a["componentType"] == 5126, "Unsupported position format")
        width = {"VEC3": 3, "VEC4": 4}[a["type"]] * {5126: 4, 5121: 1, 5123: 2}[a["componentType"]]
        offset = a.get("byteOffset", 0)
        n = width * a["count"]
        start = view.get("byteOffset", 0) + offset
        require(0 <= offset and offset + n <= view["byteLength"] and 0 <= start <= len(after) - n, i)
        span = slice(start, start + n)
        if after[span] == before[span]:
            continue
        if allowed[i] == "POSITION":
            points = list(struct.iter_unpack("<3f", after[span]))
            require(all(math.isfinite(x) for point in points for x in point), f"Nonfinite positions: {i}")
            for key, op in (("min", min), ("max", max)):
                require(b[key] == [op(axis) for axis in zip(*points)], f"Wrong bounds: {i}")
                a[key] = b[key]
        restored[span] = before[span]
        count += 1
    require(old == new, "Unapproved JSON change")
    require(restored == before, "Unapproved binary change")
    return count


def verify(source, candidate, owners):
    old, _ = glb(source)
    new, _ = glb(candidate)
    return check(old, new, payload(source), payload(candidate), owners)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--transfer", action="append", default=[], metavar="NODE=SLOT")
    args = parser.parse_args()
    try:
        transfers = dict(item.split("=", 1) for item in args.transfer)
        print(verify(args.source, args.candidate, transfers), "changed garment accessors")
    except (ValueError, KeyError, IndexError, TypeError, OSError, struct.error) as exc:
        parser.error(str(exc))
