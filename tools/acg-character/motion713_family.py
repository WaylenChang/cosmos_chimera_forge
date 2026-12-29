"""Reconstruct two-hand trials directly from the observed reference plans on the 428 bind."""

import sys
import torch as t
from importlib import import_module
from motion712_melee import BASE, read, SRC, MODEL, sha256, elbow_cost, require
from pathlib import Path

OUT = BASE / "motion713"
FAMILY = (562, 576, 583, 588, 631, 495)


def brace(shoulder, E, W, hand, s):
    # Use a smooth dot product across the principal-angle branch cut.
    norm = t.nn.functional.normalize
    f = norm(W - E)
    b = norm(shoulder - E)
    axis = hand[:, :, 0] * (s * 0.99951) - hand[:, :, 1] * 0.0313
    z = hand[:, :, 2]
    v = (f * z).sum(1)
    dot = (f * axis).sum(1)
    thumb = z - (axis + f) * (v / (1 + dot).clamp_min(0.2))[:, None]
    radial = norm(b - f * (b * f).sum(1)[:, None])
    c = (thumb * radial).sum(1)
    loss = (
        1650 * t.relu(0.055 - c).square().sum()
        + 3900 * t.relu(0.939 - dot).square().sum()
        + 2800 * t.relu(v.abs() - 0.28).square().sum()
    )
    for curve in [f, b, thumb, radial]:
        loss = (
            loss
            + 150 * curve.diff(n=2, dim=0).square().sum()
            + 1550
            * t.relu(t.linalg.vector_norm(curve.diff(dim=0), dim=1) - 0.073)
            .square()
            .sum()
        )
    return loss


def reach(shoulder, E, W, hand, s):
    base = brace(shoulder, E, W, hand, s)
    distance = t.linalg.vector_norm(W - shoulder, dim=1)
    f = t.nn.functional.normalize(W - E)
    b = t.nn.functional.normalize(shoulder - E)
    radial = t.nn.functional.normalize(b - f * (b * f).sum(1)[:, None])
    return (
        base
        + (t.relu(distance - 0.365) * 1470).square().sum()
        + 2800
        * t.relu(t.linalg.vector_norm(radial.diff(dim=0), dim=1) - 0.085).square().sum()
        + 950 * radial.diff(n=2, dim=0).square().sum()
    )


def rest(shoulder, E, W, hand, s):
    base = brace(shoulder, E, W, hand, s)
    return (
        base
        + (t.relu(0.211 - E[:, 0] * s) * 335).square().sum()
        + (t.relu(0.153 - E[:, 2]) * 220).square().sum()
        + (t.relu(0.253 - W[:, 2]) * 160).square().sum()
    )


def run(label, groups):
    require(Path(label).name == label and label not in (".", ".."), "label")
    raw, doc, arr = read(SRC / "amemori_sumiha.glb")
    require(sha256(raw).hexdigest() == MODEL, "428")
    for n in groups:
        require(n in FAMILY, "study")
        design = import_module(f"motion{n}_body")
        design.OUT = OUT / label / str(n) / "body"
        print("solve", n, flush=True)
        cost = {"C": brace, "D": rest if n == 576 else reach}.get(label, elbow_cost)
        cost.iterations = 540 if label in ("C", "D") else 280
        design.solve(doc, arr, cost)


if __name__ == "__main__":
    run(sys.argv[1], [int(x) for x in sys.argv[2:]] or FAMILY)
