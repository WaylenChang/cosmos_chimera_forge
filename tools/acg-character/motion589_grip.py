"""Sample digit proximity to the actual tapered octagonal staff."""

import json
import numpy as np
from motion589_check import load, h, OUT, require


def verify():
    data, w, skin, f, labels, _ = load()
    groups = {
        s + d: np.unique(f[np.isin(labels, [s + d + k for k in h.LINKS])])
        for s in h.SIDES
        for d in h.DIGITS
    }
    feet = {s: np.unique(f[np.isin(labels, [s + "Foot", s + "Toes"])]) for s in h.SIDES}
    records = []
    for i in range(len(data["time"])):
        v = skin(i * 4)
        pts = ((v - data["origin"][i]) @ data["rotation"][i]) * 1000
        row = {}
        for k, ix in groups.items():
            x, y, z = pts[ix].T
            require(np.all((y > -880) & (y < 990)), k + " outside shaft")
            radius = 16 + (y + 880) / 1870
            # Rotate into the nearest polygon edge's coordinates. Distances
            # are in a single cross-section at each sampled digit vertex.
            sector = (np.arctan2(z, x) % (np.pi / 4)) - np.pi / 8
            r = np.hypot(x, z)
            d = r * np.cos(sector) - radius * np.cos(np.pi / 8)
            off = np.maximum(0, r * np.abs(np.sin(sector)) - radius * np.sin(np.pi / 8))
            row[k] = float(np.min(np.sign(d) * np.hypot(d, off)))
        for s, ix in feet.items():
            row[s + "Floor"] = float(v[ix, 1].min() * 1000)
            world = w[s + "Foot"][:, :3, 3]
            row[s + "AnkleDrift"] = float(
                np.linalg.norm(world[i * 4] - world[0]) * 1000
            )
        records.append(row)
    ranges = {
        k: [min(r[k] for r in records), max(r[k] for r in records)] for k in records[0]
    }
    print({k: np.round(v, 3).tolist() for k, v in ranges.items()})
    (OUT.parent / "grip_mm.json").write_text(
        json.dumps(ranges, indent=2), encoding="utf8"
    )
    require(min(ranges[k][0] for k in groups) >= 0, "Inside shaft")


if __name__ == "__main__":
    verify()
