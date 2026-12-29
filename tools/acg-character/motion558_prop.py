"""Detachable right pocket with hinged lid."""

import numpy as np
from motion558_pack import h, read, SOURCE, require, sha256

PIVOT = np.array([-0.18, 1.192, -0.18])
HANDLE = np.array([-0.112, -0.016, 0])
HINGE = np.array([0, 0.015, 0.064])

BAG = ("Binding", "Pocket", "Pocket canvas", "Pouch lip", "Lantern", "Holder")
LID = ("Pocket tab", "Pouch retainer")
HIDDEN = BAG + LID


def concatenate(parts):
    v, c, f = zip(*parts)
    return (
        np.vstack(v),
        np.vstack(c),
        np.vstack([ix + sum(len(x) for x in v[:i]) for i, ix in enumerate(f)]).astype(
            "<i4"
        ),
    )


def handle():
    def bar(a, b, r):
        a, b = np.array(a), np.array(b)
        axis = (b - a) / np.linalg.norm(b - a)
        y = np.array([0.0, 1.0, 0.0])
        x = np.cross(y, axis)
        angle = np.arange(20) * np.pi / 10
        offsets = (np.outer(np.sin(angle), y) + np.outer(np.cos(angle), x)) * r
        f = []
        for i in range(20):
            j = (i + 1) % 20
            f.extend([[i, j, i + 20], [i + 20, j, j + 20]])
        return (
            np.vstack([a + offsets, b + offsets]),
            np.tile([0.26, 0.12, 0.075], (40, 1)),
            np.array(f),
        )

    a = HANDLE - [0, 0, 0.062]
    b = HANDLE + [0, 0, 0.062]
    return concatenate(
        [
            bar(a, b, 0.0167),
            bar(a, a + [0.088, 0, 0], 0.0085),
            bar(b, b + [0.088, 0, 0], 0.0085),
        ]
    )


def geometry(style="original"):
    raw, doc, arr = read(SOURCE)
    require(sha256(raw).hexdigest() == h.MODEL, "Control")
    mode = ["original", "alternate"].index(style)
    nodes = {
        n["name"]: n
        for n in doc["nodes"]
        if n.get("extras", {}).get("wardrobeSlot") == "pack"
    }

    def item(key):
        (p,) = doc["meshes"][nodes[key]["extras"]["wardrobeMeshes"][mode]]["primitives"]
        v = arr(p["attributes"]["POSITION"]) - PIVOT
        color = doc["materials"][p["material"]]["pbrMetallicRoughness"][
            "baseColorFactor"
        ][:3]
        return (
            v,
            np.tile(color, (len(v), 1)),
            arr(p["indices"]).reshape(-1, 3).astype(int),
        )

    return dict(
        bag=concatenate([*(item(k) for k in BAG), handle()]),
        lid=concatenate([item(k) for k in LID]),
    )
