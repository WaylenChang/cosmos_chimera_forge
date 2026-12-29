"""Weapon-space dimensions in metres. Keep all original grip frames and handles."""

import numpy as np

HEAVY = {499, 510, 585, 601, 618}
LONG = {516, 529, 572, 627}
SINGLE = {530, 542, 548, 560, 579, 587}
GUN = {605, 609, 612, 619, 633}


def resize(tag, name, points):
    p = np.asarray(points, dtype=np.float64).copy()
    assert p.shape[-1] == 3 and np.isfinite(p).all()
    tag = int(tag)
    x, y, z = (p[..., i] for i in range(3))
    if name == "shield":
        # Scale the face around its centre. The loop on the rear stays put.
        face = np.clip((np.hypot(x, y) - 0.08) / 0.08, 0, 1)
        x *= 1 + 0.15 * face
        y *= 1 + 0.15 * face
        return p
    if tag in GUN and name not in (
        "dagger",
        "handle",
        "stone",
        "pouch",
        "cord",
        "cord_a",
        "cord_b",
        "target",
    ):
        # Preserve the trigger, rear stock and support hand. Grow from the fore-end.
        start = 0.045 if tag in {605, 612} else 0.245
        z += 0.35 * np.maximum(0, z - start)
        f = 1 + 0.18 * np.clip((z - start) / 0.10, 0, 1)
        x *= f
        y *= f
        return p
    if tag == 546:
        p *= 1 + 0.28 * np.clip(
            (np.linalg.norm(p, axis=-1, keepdims=True) - 0.055) / 0.055, 0, 1
        )
        return p
    if tag == 628 and name == "tube":
        y -= 0.32 * np.maximum(0, -y - 0.08)
        return p
    if tag == 633 and name in ("stone", "pouch"):
        return p * 1.18
    if tag == 633 or tag == 628 or name in ("spool", "chain"):
        return p
    if name == "weight":
        return p * 1.24
    if tag in {510, 585, 618} and name in {"hammer", "axe"}:
        start, scale, width = 0.23, 1.63, 1.43
    elif tag in HEAVY:
        start, scale, width = 0.12, 1.50, 1.43
    elif tag in LONG and name != "sickle":
        start, scale, width = 0.28, 1.38, 1.26
    elif tag == 613 and (
        name in ("sword", "axe", "mace")
        or (name in ("left", "right") and np.max(y) > 0.60)
    ):
        start, scale, width = 0.075, 1.30, 1.20
    elif tag in {605, 613} or name in {"short", "dagger", "sickle"}:
        start, scale, width = 0.075, 1.6, 1.20
    elif tag in SINGLE:
        start, scale, width = 0.10, 1.4, 1.24
    else:
        raise ValueError((tag, name))
    # Grow the blade/head, never widen the shaft inside either palm.
    flare = np.clip((y - start) / 0.09, 0, 1)
    f = 1 + (width - 1) * flare
    x *= f
    z *= f
    y += (scale - 1) * np.maximum(0, y - start)
    return p
