"""Estimate signed clearances to the eight faces of the original tapered pole."""

from scipy.spatial import ConvexHull
import numpy as np
from motion672_audit import (
    OUT,
    CLIP,
    fk,
    SIDES,
    hand_mesh,
    DIGITS,
    geometry,
    posed,
    setup,
)


def report(doc, arr, src, q):
    p, _, tri = geometry()["staff"]
    eq = ConvexHull(p[tri[:32].reshape(-1)]).equations
    eq = np.unique(np.round(eq[abs(eq[:, 1]) < 0.2], 10), axis=0)
    _, d = fk(doc, arr, q)
    labels = np.array([doc["nodes"][i]["name"] for i in doc["skins"][0]["joints"]])
    A = np.stack([d[k] for k in labels], axis=1)
    for mode, act in [("raw", arr), ("viewer", src)]:
        for side in SIDES:
            hand = hand_mesh(doc, act, side)
            x, n, j, w, f = hand
            region = labels[j[np.arange(len(x)), w.argmax(1)]]
            masks = [
                np.char.startswith(region, side + digit) for digit in ["Hand", *DIGITS]
            ]
            test = []
            for i, M in enumerate(A):
                v = (posed(M, hand)[0] - q["origin"][i]) @ q["rotation"][i]
                dist = 1000 * (v @ eq[:, :3].T + eq[:, 3]).max(1)
                test.append([dist[mask].min() for mask in masks])
            print(
                side,
                mode,
                "Hand thumb index middle ring little mm",
                np.round([np.min(test, 0), np.max(test, 0)], 2),
                flush=True,
            )


if __name__ == "__main__":
    doc, arr, src, _, _ = setup()
    report(doc, arr, src, np.load(OUT / f"body/{CLIP}_133.npz"))
