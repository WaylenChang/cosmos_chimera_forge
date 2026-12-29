"""Compare the two edge tangents relative to their shared corner."""

import json
import numpy as np
from cloth163 import room
import sys


def lean(edges):
    out = []
    for edge in edges:
        line = np.mean(edge, axis=0)[::-1]
        rise = line[:, 1] - line[0, 1]
        above = np.flatnonzero(rise >= 0.12)
        if not len(above):
            return float("nan")
        i = above[0]
        q = line[i - 1] + (line[i] - line[i - 1]) * (0.12 - rise[i - 1]) / (
            rise[i] - rise[i - 1]
        )
        out.append(line[0] - q)
    return np.linalg.norm(np.mean(out, axis=0)[[0, 2]]) * 1000


if __name__ == "__main__":
    rows = json.loads((room / sys.argv[1] / "result.json").read_bytes())["results"]
    assert len(rows) == 61
    for side in ["Right", "Left"]:
        for stage in rows[-1][side]:
            values = [lean(zip(*row[side][stage])) for row in rows]
            print(
                side, stage, np.round(np.array(values)[[0, 15, 18, 24, 34, 45, 60]], 2)
            )
