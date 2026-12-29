"""Compare deep entry inside one document to hold the loaded mesh order fixed."""

import json
import numpy as np

from deep412 import pixels
from measure328 import read, run
from paired329 import paired
from stage412 import ROOM, release


def probe(code, program, out):
    plan = "['climb_move',12],['run',6],['walk',3]"
    release.require(program.count(plan) == 1, "Missing controlled plan")
    program = program.replace(plan, "['pet_s',8]")
    return paired(code, program, out, native=True)


def main():
    path = run(True, True, ROOM, True, probe)
    a, b = read(path, "base"), read(path, "result")
    release.require(
        len(a["draw"]) == len(b["draw"]) == len(a["snapshots"]) == len(a["images"]) == 9, "Missing entry"
    )
    result = {"same": {k: a[k] == b[k] for k in ("snapshots", "draw", "raw")}, "pixels": []}
    for j, (x, y) in enumerate(zip(a["images"], b["images"], strict=True)):
        left, right = pixels(x), pixels(y)
        release.require(left.shape == right.shape == (650, 560, 4), "Native dimensions changed")
        delta = right - left
        yy, xx = np.nonzero(np.any(delta, axis=2))
        result["pixels"].append(np.column_stack((xx, yy, delta[yy, xx])).tolist())
    (path / "entry.json").write_text(json.dumps(result))
    print(path, result["same"], [len(p) for p in result["pixels"]], flush=True)
    release.require(all(result["same"].values()) and not any(result["pixels"]), "Native entry mismatch")


if __name__ == "__main__":
    main()
