"""Summarize the paired evidence without adding the seam-filtered subset twice."""

from pathlib import Path
import sys
import json
import numpy as np

room = Path(sys.argv[1])


def read(f):
    return json.loads((room / f).read_bytes())


counts = read("contacts.json")["counts"]
for k in sorted(set().union(*counts.values())):
    total = np.sum([v.get(k, [0] * 4) for v in counts.values()], axis=0)
    print(k, *total)
metrics = read("metrics.json")
soft = read("softness.json")
print("sample count", sum(pair[0]["frames"] for pair in metrics.values()))
print("strain regressions", len(read("regressions.json")))
for name, (a, b, speed) in metrics.items():
    m = soft[name]
    print(
        name,
        *np.round(
            [
                speed["speed"],
                1000 * (b["drop"] - a["drop"]),
                1000 * (b["arc"] - a["arc"]),
                b["bands"][1] / a["bands"][1],
                *[
                    np.max(
                        np.abs(
                            np.subtract(
                                m["control"][key]["wrap_mm"],
                                m["candidate"][key]["wrap_mm"],
                            )
                        )
                    )
                    for key in ("lower", "distal")
                ],
            ],
            5,
        ),
    )
