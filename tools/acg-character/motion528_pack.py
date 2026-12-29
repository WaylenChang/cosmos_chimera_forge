"""Prune only unreachable accessors and binary views in the verified inline motion GLB."""

import copy
import json
import struct
from hashlib import sha256
from motion430_stage import require, encode


def read_parts(raw):
    magic, v, total, size, typ = struct.unpack_from("<5I", raw, 0)
    require(
        (magic, v, total, typ) == (0x46546C67, 2, len(raw), 0x4E4F534A), "expected GLB"
    )
    n, tag = struct.unpack_from("<2I", raw, 20 + size)
    doc = json.loads(raw[20 : 20 + size])
    require(
        n + size + 28 == total
        and tag == 0x4E4942
        and doc["buffers"] == [dict(byteLength=n)],
        "one inline buffer",
    )
    return doc, memoryview(raw)[28 + size :]


def refs(d):
    # Restrict the transformation to the project's glTF profile.
    require(
        set(d)
        <= {
            "asset",
            "scene",
            "scenes",
            "nodes",
            "materials",
            "meshes",
            "accessors",
            "bufferViews",
            "buffers",
            "skins",
            "animations",
            "images",
            "textures",
            "samplers",
        },
        "unexpected GLB feature",
    )
    for m in d["meshes"]:
        for p in m["primitives"]:
            if "indices" in p:
                yield p, "indices"
            for table in [p["attributes"], *p.get("targets", [])]:
                for k in table:
                    yield table, k
    for s in d["skins"]:
        yield s, "inverseBindMatrices"
    for clip in d["animations"]:
        for s in clip["samplers"]:
            yield s, "input"
            yield s, "output"


def view_refs(d):
    for a in d["accessors"]:
        require("sparse" not in a, "unexpected sparse accessor")
        yield a, "bufferView"
    for i in d.get("images", []):
        yield i, "bufferView"


def remap(d, parts, table):
    ids = sorted({obj[key] for obj, key in parts(d)})
    m = {v: i for i, v in enumerate(ids)}
    require(ids[0] >= 0 and ids[-1] < len(d[table]), "index range")
    for obj, key in parts(d):
        obj[key] = m[obj[key]]
    d[table] = [d[table][i] for i in ids]
    return ids


def prune(raw, path, *, count=213):
    src, buf = read_parts(raw)
    require(
        b'"extensions"' not in raw[: len(raw) - len(buf)],
        "extensions require explicit references",
    )
    d = copy.deepcopy(src)
    aids = remap(d, refs, "accessors")
    vids = remap(d, view_refs, "bufferViews")
    data = bytearray()
    for v in d["bufferViews"]:
        pos = v.get("byteOffset", 0)
        n = v["byteLength"]
        require(
            v["buffer"] == 0 and pos >= 0 and n > 0 and pos + n <= len(buf),
            "buffer bounds",
        )
        v["byteOffset"] = len(data)
        data.extend(buf[pos : pos + n])
        data.extend(bytes(-len(data) % 4))
    after = encode(d, data)
    out, body = read_parts(after)
    require(
        len(after) <= len(raw) and len(body) <= len(buf), "unexpected size increase"
    )
    require(
        len(out["animations"]) == count
        and len({c["name"] for c in out["animations"]}) == count,
        "catalog",
    )
    require(
        {o[k] for o, k in refs(out)} == set(range(len(aids)))
        and {o[k] for o, k in view_refs(out)} == set(range(len(vids))),
        "unreachable records",
    )
    # Reverse the index map on the re-read file. Restore only removed slots for the equality proof.
    for i, v in zip(vids, out["bufferViews"], strict=True):
        old = src["bufferViews"][i]
        p, q, n = old.get("byteOffset", 0), v["byteOffset"], v["byteLength"]
        require(buf[p : p + n] == body[q : q + n], "changed view data")
        if "byteOffset" in old:
            v["byteOffset"] = p
        else:
            del v["byteOffset"]
        require(old == v, "changed view")
    for item, key in view_refs(out):
        item[key] = vids[item[key]]
    for item, key in refs(out):
        item[key] = aids[item[key]]
    require(out["accessors"] == [src["accessors"][i] for i in aids], "accessor drift")
    for key in ("accessors", "bufferViews", "buffers"):
        out[key] = src[key]
    require(out == src, "changed semantics")
    report = dict(
        before=sha256(raw).hexdigest(),
        after=sha256(after).hexdigest(),
        removed_accessors=len(src["accessors"]) - len(aids),
        removed_views=len(src["bufferViews"]) - len(vids),
        bytes_removed=len(raw) - len(after),
        retained_views=len(vids),
    )
    print(
        "Pruned",
        report["removed_accessors"],
        report["removed_views"],
        report["bytes_removed"],
        flush=True,
    )
    path.write_text(json.dumps(report, indent=2))
    return after
