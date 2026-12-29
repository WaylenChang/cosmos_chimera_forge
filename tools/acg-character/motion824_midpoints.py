"""Check the linear and shortest-arc midpoints between every armed native key."""

from motion824_stage import STAGE, OUT, TAG, c, read, write, read_pose, world, SIDES
from motion824_find import data
import numpy as np


def midpoint(x):
    a, b = x[:-1], x[1:]
    if x.ndim == 2 and x.shape[1] == 4:
        value = a + np.where(np.sum(a * b, axis=1, keepdims=True) < 0, -b, b)
        return value / np.linalg.norm(value, axis=1, keepdims=True)
    return (a + b) * 0.5


def run():
    assert TAG == "824g"
    s = c.Study(STAGE)
    arms = read(OUT / "arms.json")
    samples = 0
    rows = {}
    for k in arms:
        q = {n: midpoint(x) for n, x in read_pose(s, k).items()}
        W = world(q, s.b)
        samples += len(q["time"])
        for side in SIDES:
            (u, f, p), _ = data(W, side)
            i = p[:, 1].argmax()
            rows[k + " " + side] = [
                float(p[i, 1] * 1000),
                float(q["time"][i] * 30),
                float(np.minimum(u[:, 1], -f[:, 1]).max() * 1000),
            ]
    print(
        "midpoints",
        samples,
        sorted(rows.items(), key=lambda x: -x[1][0])[:4],
        max(x[2] for x in rows.values()),
    )
    write(OUT / "midpoints.json", dict(samples=samples, rows=rows))
    assert samples == 386169 - 1469


if __name__ == "__main__":
    run()
