"""Compare all material fields, exact triangle identities and timestamps."""

import sys

if sys.argv[1:] == ["169"]:
    from cloth169 import room, base, digest
    key = "fused"
elif sys.argv[1:] == ["184"]:
    from cloth184 import room, base, digest
    key = "faces"
elif not sys.argv[1:]:
    from cloth168 import room, base, digest
    key = "serial"
else:
    raise ValueError("Expected no argument for 168 or 169 for the fused solver")
import json


def read(d, key):
    return json.loads((d / key).read_bytes())


control = base / ("faces" if key == "faces" else "radii")
sample = room / key
for d in [control, sample]:
    hashes = read(d, "served.json")
    if (
        digest(d.parent / "studio.js") != hashes["studio.js"]
        or digest(base / "amemori_sumiha.glb") != hashes["amemori_sumiha-astra_fit.glb"]
    ):
        raise ValueError(d)
if read(control, "mount.json") != read(sample, "mount.json"):
    raise ValueError("Different mounts")
old, new = [read(d, "result.json") for d in (control, sample)]
for data in (old, new):
    if len(data) != 3 or sum(len(a["rows"]) for a in data) != 78:
        raise ValueError("Coverage")
    for clip in data:
        for r in clip["rows"]:
            del r["fitMs"]
if new != old:
    for a, b in zip(old, new):
        for row1, row2 in zip(a["rows"], b["rows"]):
            if row1 != row2:
                print(a["name"], row1["t"], [k for k in row1 if row1[k] != row2[k]])
    raise ValueError("Material output differs")
print("All 78 material records match exactly, excluding timing")
