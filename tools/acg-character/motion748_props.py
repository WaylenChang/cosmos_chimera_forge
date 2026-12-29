"""AGC right hand sidearm and original stylized revolver mesh study. Units are metres."""

from functools import lru_cache
from types import SimpleNamespace
import numpy as np
from motion743_props import (
    Model,
    grip,
    weapon as paired,
    BRASS,
    STEEL,
    IVORY,
    RIM,
    INK,
    STRIPE,
    LIGHT,
    RUBBER,
)

PISTOL = "chr_atk_dagger_wand_1h_ranged"
REVOLVER = "chr_atk_revolver_1h_line"
KEYS = {PISTOL: "sidearm", REVOLVER: "revolver"}


@lru_cache(None)
def weapon(clip):
    if clip == PISTOL:
        return paired("line")
    if clip != REVOLVER:
        raise KeyError(clip)
    # Geometric fantasy prop only. The rounded ivory drum and contrasting rib
    # keep this silhouette distinct from the secondary rectangular sidearm.
    m = Model()
    grip(m)
    m.box(0, 70, 5, 34, 26, 86, INK, 4)
    m.box(0, 87, -4, 33, 31, 64, STEEL, 6)
    m.box(0, 97, -25, 36, 21, 26, IVORY)
    m.box(0, 108, -34, 15, 19, 17, BRASS)
    m.box(0, 102, -7, 15, 14, 20, INK)
    m.box(0, 71, 61, 27, 17, 101, BRASS, 4)
    m.barrel(0, 89, 24, 103, 30, INK, n=12)
    m.barrel(0, 89, 28, 99, 32, IVORY, n=12)
    m.barrel(0, 89, 26, 32, 33, BRASS, n=12)
    m.barrel(0, 89, 95, 102, 33, BRASS, n=12)
    for a in np.arange(8) * np.pi / 4:
        x = 30 * np.cos(a)
        y = 89 + 30 * np.sin(a)
        m.barrel(x, y, 41, 90, 4, STEEL, n=8)
        m.barrel(x, y, 44, 49, 4.5, LIGHT, n=8)
    m.box(0, 119, 66, 26, 9, 101, STEEL)
    m.box(0, 105, 109, 30, 38, 20, INK, 4)
    m.barrel(0, 106, 109, 273, 15, STEEL, n=10)
    m.box(0, 89, 176, 21, 14, 121, RIM)
    m.box(0, 84, 194, 22, 9, 70, INK)
    m.box(0, 121, 186, 15, 7, 157, BRASS)
    m.box(0, 128, 246, 7, 10, 14, STRIPE)
    m.barrel(0, 106, 245, 267, 19, IVORY, n=10)
    m.barrel(0, 106, 261, 275, 18, BRASS, n=10)
    m.barrel(0, 106, 273, 277, 13, RUBBER, n=10)
    m.barrel(0, 106, 275, 278, 8, LIGHT, n=10)
    geo = m.mesh()
    return SimpleNamespace(
        MUZZLE=np.array([0, 0.106, 0.278]), geometry=lambda: {"gun": geo}
    )


def geometry():
    return {label: weapon(k).geometry()["gun"] for k, label in KEYS.items()}
