"""Print movement changes on target clips independently of contact totals."""

import sys
import json
import numpy as np
from pathlib import Path

root = Path(sys.argv[1])


def read(name):
    return json.loads((root / name).read_bytes())


s = read("softness.json")
c = read("curvature.json")
m = read("metrics.json")
for clip in ("chr_mine_pick", "chr_revive_ally", "chr_interact_pickup"):
    print(clip)
    for key in ["lower", "distal"]:
        a, b = [r[key] for r in s[clip].values()]
        print(
            key,
            *np.round(
                [
                    a["rms_mm"],
                    b["rms_mm"],
                    max(abs(np.subtract(a["wrap_mm"], b["wrap_mm"]))),
                ],
                3,
            ),
        )
    a, b, speed = m[clip]
    print(
        "motion",
        *np.round(
            [
                speed["speed"],
                speed["change"],
                (b["arc"] - a["arc"]) * 1000,
                b["bands"][1] / a["bands"][1],
                (b["drop"] - a["drop"]) * 1000,
            ],
            4,
        ),
    )
    print(c[clip])
