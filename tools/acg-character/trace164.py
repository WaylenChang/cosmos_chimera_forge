"""Check a 61-step material trace against the previous rendered sleeve."""

from cloth164 import room, base, digest
from trace163 import lean
import json
import numpy as np
import sys


def summarize(path):
    data = json.loads((path / "result.json").read_bytes())["results"]
    if len(data) != 61:
        raise ValueError("duration")
    if (
        digest(path / "studio.js")
        != json.loads((path / "served.json").read_bytes())["studio.js"]
    ):
        raise ValueError(path)
    for side in ["Right", "Left"]:
        borders = [row[side]["final"] for row in data]
        tips = np.array([edges[0][0][-1] for edges in borders]) * 1000
        swing = np.linalg.norm(tips[18:] - tips[-1], axis=-1)
        print(
            side,
            "travel",
            np.round(swing[::6], 2),
            "peak",
            swing.max().round(2),
            "max step",
            np.linalg.norm(np.diff(tips, axis=0), axis=-1).max().round(2),
            "lean",
            round(lean(zip(*borders[-1])), 2),
        )


if __name__ == "__main__":
    summarize(base / "trace")
    for name in sys.argv[1:]:
        summarize(room / name)
