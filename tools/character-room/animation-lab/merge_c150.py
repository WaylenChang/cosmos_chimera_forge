import copy
import json
import struct
from functools import cache
from pathlib import Path

d = Path(".local/ag03lab")


def read(v):
    b = (
        Path("Art/_incoming/astraArt18/fitting/release-" + v) / "amemori_sumiha.glb"
    ).read_bytes()
    n = struct.unpack_from("<I", b, 12)[0]
    return json.loads(b[20 : 20 + n]), b[28 + n :]


j, b = read("C150")
a, src = read("828C")
names = [x.get("name") for x in j["nodes"]]
for clip in a["animations"]:
    for ch in clip["channels"]:
        t = ch["target"]
        name = a["nodes"][t["node"]]["name"]
        if names[t["node"]] != name:
            raise ValueError(name)

data = bytearray(b)


@cache
def accessor(i):
    x = copy.deepcopy(a["accessors"][i])
    assert "sparse" not in x
    v = copy.deepcopy(a["bufferViews"][x["bufferView"]])
    start = v.get("byteOffset", 0)
    v["byteOffset"] = len(data)
    data.extend(src[start : start + v["byteLength"]])
    data.extend(bytes(-len(data) % 4))
    x["bufferView"] = len(j["bufferViews"])
    j["bufferViews"].append(v)
    j["accessors"].append(x)
    return len(j["accessors"]) - 1


j["animations"] = a["animations"]
for clip in j["animations"]:
    for s in clip["samplers"]:
        for k in ["input", "output"]:
            s[k] = accessor(s[k])
j["buffers"][0]["byteLength"] = len(data)
h = json.dumps(j, separators=(",", ":")).encode()
h += b" " * (-len(h) % 4)
(d / "actor.glb").write_bytes(
    struct.pack("<4sIII4s", b"glTF", 2, 28 + len(h) + len(data), len(h), b"JSON")
    + h
    + struct.pack("<I4s", len(data), b"BIN\0")
    + data
)
