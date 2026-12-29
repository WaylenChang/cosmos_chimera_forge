"""Per-component conservative lower bounds in the measured hammer frame."""

import json
import base64
import numpy as np
from motion493_prop import ROOT, MODULES, geometry
from motion506_room import ROOT as TAKES


def margins(mode):
    root = TAKES / mode
    case = root / (root / "latest.txt").read_text(encoding="utf8")
    rows = json.loads((case / "run.json").read_bytes())
    ix = []
    ids = []
    n = 0
    for row in rows[0]["topology"]:
        tri = np.frombuffer(base64.b64decode(row["indices"]), "<u4").reshape(-1, 3)
        ix.append(tri + n)
        ids.extend([row["kind"]] * len(tri))
        n += row["count"]
    ix = np.concatenate(ix)
    ids = np.array(ids)
    p = geometry()["hammer"][0]
    names = json.loads((ROOT / "fbx.json").read_bytes())["meshes"]
    parts = {}
    k = 0
    with np.load(ROOT / "fbx.npz") as data:
        for name in MODULES:
            size = data[str(names.index(name)) + "i"].size
            v = p[k : k + size]
            k += size
            parts[name] = [
                np.linalg.norm(v[:, [0, 2]], axis=1).max(),
                v[:, 1].min(),
                v[:, 1].max(),
            ]
    assert k == len(p)
    result = []
    for i, row in enumerate(rows):
        v = np.fromfile(case / f"pose_{i}.bin", "<f4").astype(float).reshape(-1, 3)
        t = v[ix]
        lo = t.min(1)
        hi = t.max(1)
        radial = np.linalg.norm(np.maximum(np.maximum(lo, -hi), 0)[:, [0, 2]], axis=1)
        dist = []
        for name, (radius, bottom, top) in parts.items():
            a = np.maximum(radial - radius, 0)
            b = np.maximum(np.maximum(bottom - hi[:, 1], lo[:, 1] - top), 0)
            dist.append(np.hypot(a, b))
        bounded = np.min(dist, axis=0)
        result.append(
            {
                part: float(bounded[ids == part].min() * 1e3)
                for part in ["Hair", "Ornament"]
            }
        )
    print(
        mode,
        {k: min((r[k], i) for i, r in enumerate(result)) for k in result[0]},
        result[8:10],
        flush=True,
    )
    (root / "margin_mm.json").write_text(json.dumps(result, indent=2), encoding="utf8")


if __name__ == "__main__":
    for mode in ["front", "sweep"]:
        margins(mode)
