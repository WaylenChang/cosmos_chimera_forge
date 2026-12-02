"""Make omitted morph tracks explicit across selected clips in a self-contained GLB."""
import argparse
import json
from pathlib import Path
import struct


def complete(data, names):
    magic, version, size = struct.unpack_from("<4sII", data)
    if (magic, version, size) != (b"glTF", 2, len(data)):
        raise ValueError("Expected a glTF 2.0 binary file")
    jlen, tag = struct.unpack_from("<I4s", data, 12)
    offset = 20 + jlen
    blen, btag = struct.unpack_from("<I4s", data, offset)
    if tag != b"JSON" or btag != b"BIN\0" or offset + 8 + blen != size:
        raise ValueError("Expected exactly one JSON chunk and one BIN chunk")
    doc = json.loads(data[20:offset])
    buffers = doc["buffers"]
    if len(buffers) != 1 or "uri" in buffers[0]:
        raise ValueError("Expected one embedded buffer")
    binary = bytearray(data[offset + 8:][:buffers[0]["byteLength"]])
    selected = [a for a in doc["animations"] if a.get("name") in names]
    if sorted(a["name"] for a in selected) != sorted(set(names)) or len(set(names)) != len(names):
        raise ValueError("Each requested clip must exist exactly once")

    def scalar(values):
        binary.extend(bytes(-len(binary) % 4))
        start = len(binary)
        binary.extend(struct.pack(f"<{len(values)}f", *values))
        views = doc["bufferViews"]
        views.append(dict(buffer=0, byteOffset=start, byteLength=len(binary)-start))
        accessors = doc["accessors"]
        accessors.append(dict(bufferView=len(views)-1, componentType=5126,
                              count=len(values), type="SCALAR", min=[min(values)], max=[max(values)]))
        return len(accessors)-1

    def tracked(clip):
        return {c["target"]["node"] for c in clip["channels"] if c["target"]["path"] == "weights"}

    nodes = set.union(*(tracked(a) for a in selected))
    added = 0
    time = None
    for clip in selected:
        for index in sorted(nodes - tracked(clip)):
            node = doc["nodes"][index]
            mesh = doc["meshes"][node["mesh"]]
            counts = {len(p.get("targets", [])) for p in mesh["primitives"]}
            if len(counts) != 1 or 0 in counts:
                raise ValueError(f"Inconsistent morph targets on node {index}")
            count = counts.pop()
            values = node.get("weights", mesh.get("weights", [0.0] * count))
            if len(values) != count:
                raise ValueError(f"Invalid default weights on node {index}")
            if time is None:
                time = scalar([0.0])
            clip["samplers"].append(dict(input=time, output=scalar(values), interpolation="STEP"))
            clip["channels"].append(dict(sampler=len(clip["samplers"])-1,
                                         target=dict(node=index, path="weights")))
            added += 1
    if not added:
        return data, 0
    buffers[0]["byteLength"] = len(binary)
    encoded = json.dumps(doc, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode()
    encoded += b" " * (-len(encoded) % 4)
    binary.extend(bytes(-len(binary) % 4))
    chunks = struct.pack("<I4s", len(encoded), b"JSON") + encoded
    chunks += struct.pack("<I4s", len(binary), b"BIN\0") + binary
    return struct.pack("<4sII", b"glTF", 2, 12 + len(chunks)) + chunks, added


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--clips", nargs="+", required=True)
    args = parser.parse_args()
    result, added = complete(args.source.read_bytes(), args.clips)
    with args.output.open("xb") as stream:
        stream.write(result)
    print(f"Added {added} morph tracks to {args.output}")
