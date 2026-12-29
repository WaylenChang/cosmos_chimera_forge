"""Minimum sword-to-shield separation on every 120 Hz key."""

from hashlib import sha256
import json
import numpy as np
from motion578_check import S, evidence, geometry, OUT, distance, require


def run():
    if not (
        distance.CACHE
        / ("distance_" + sha256(distance.C.encode()).hexdigest()[:12] + ".dll")
    ).is_file():
        distance.CACHE = OUT
    measure = distance.binary()
    report = {}
    sword, _, f = geometry()["sword"]
    shield, _, g = geometry()["shield"]
    group = np.zeros(len(f), np.int32)
    for clip, c in evidence().items():
        if clip != S:
            continue
        n = 4 * (c["frames"] - 1) + 1
        q = dict(np.load(OUT / "body" / (clip + f"_{n}.npz")))
        gaps = []
        for i in range(n):
            a = np.ascontiguousarray(sword @ q["rotation"][i].T + q["origin"][i])
            b = shield @ q["left_rotation"][i].T + q["left_origin"][i]
            sample = [
                measure(a, f, group, j, 1)[0]
                for j in np.array_split(b[g], (len(g) + 167) // 168)
            ]
            require(all(r[3] == 0 for r in sample), "Blade intersects plate")
            gaps.append(float(1000 * np.sqrt(min(r[0] for r in sample))))
        report[clip] = dict(
            minimum_mm=min(gaps), frame=np.argmin(gaps).item() / 4, all_mm=gaps
        )
        print(clip, min(gaps), np.argmin(gaps) / 4)
    (OUT / "tool_clearance.json").write_text(
        json.dumps(report, indent=2), encoding="utf8"
    )


if __name__ == "__main__":
    run()
