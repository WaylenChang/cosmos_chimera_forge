"""Compare lower-panel stretch and signed opening drop against both controls."""

import hashlib
import json
import sys
import numpy as np
from silk115 import src, dst
from resume_amemori import GLB, MODEL

room = dst if len(sys.argv) == 1 else dst.with_name("rain82silk" + sys.argv[1])


def read(player, folder):
    path = player / folder
    pins = json.loads((path / "served.json").read_bytes())
    assert pins[MODEL] == GLB
    assert (
        pins["studio.js"]
        == hashlib.sha256((player / "studio.js").read_bytes()).hexdigest()
    )
    assert (path / "mount.json").read_bytes() == (dst / "base/mount.json").read_bytes()
    return json.loads((path / "result.json").read_bytes())["rows"]


old = read(src, "scan114")
new = read(room, "scan")
initial = json.loads((src / "scan114/summary.json").read_bytes())
assert len(old) == len(new) == 2544
out = {}
for a, b in zip(old, new, strict=True):
    assert all(a[k] == b[k] for k in ["id", "name", "mesh", "t", "j"])
    if a["name"] in ["chr_climb_idle", "chr_climb_move", "chr_craft_forge"]:
        assert a == b
    out.setdefault(a["name"], []).append(
        [a["p99"], b["p99"], a["peak"], b["peak"], a["drop"], b["drop"]]
    )
assert len(out) == 159
summary = {}
for name, rows in out.items():
    assert len(rows) == 16
    z = np.array(rows)
    summary[name] = [
        initial[name][0],
        *z[:, :2].mean(0),
        *z[:, 2:4].max(0),
        *z[:, 4:].mean(0),
        int(sum(z[:, 1] > z[:, 0] + 1e-6)),
        int(sum(z[:, 3] > z[:, 2] + 1e-6)),
    ]
    if initial[name][0] + 1e-6 < initial[name][1]:
        print(name, np.round(summary[name], 4))
z = np.array(list(summary.values()))
print(
    "mean",
    z.mean(0),
    "better, worse, increased samples",
    sum(z[:, 2] < z[:, 1] - 1e-6),
    sum(z[:, 2] > z[:, 1] + 1e-6),
    z[:, -2:].sum(0),
)
print(
    "worst regressions",
    sorted(summary, key=lambda n: summary[n][2] - summary[n][1], reverse=True)[:8],
)
(room / "summary.json").write_text(json.dumps(summary, indent=2, allow_nan=False))
