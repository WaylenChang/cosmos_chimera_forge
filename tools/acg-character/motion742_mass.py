"""Geometric game balance model. These are assumptions, not recovered material data."""

from motion742_body import OUT
from motion742_prop import CAP, TAIL, R, LEFT, RIGHT, GRIP, geometry
import numpy as np
import json


def estimate(k):
    x, _, f = geometry(k)
    triangles = x[f]
    head = triangles[triangles[:, :, 1].min(1) > 0.45]
    a, b, c = head.transpose(1, 0, 2)
    area = np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2
    center = np.average(head.mean(1), axis=0, weights=area)
    # Cored head represented by an effective shell thickness. The visible brass
    # counterweight is a polygonal cylinder with a bore for the wooden shaft.
    hammer = k == "chr_atk_dash"
    thickness = 0.00105 if hammer else 0.00062
    density = 2700 if hammer else 7800
    headmass = area.sum() * thickness * density
    top = max(triangles[triangles[:, :, 1].min(1) < 0.1, :, 1].ravel())
    shaftmass = (top - TAIL) * np.pi * GRIP**2 * 730
    collar = (8 * np.sin(np.pi / 8) * R**2 - np.pi * GRIP**2) * (CAP - TAIL) * 8500

    def balance(ratio):
        return (
            headmass * ratio * center[1]
            + shaftmass * (top + TAIL) * 0.5
            + collar * (CAP + TAIL) * 0.5
        ) / (headmass * ratio + shaftmass + collar)

    target = balance(1)
    return dict(
        head_area=area.sum(),
        head_center=center.tolist(),
        effective_thickness=thickness,
        head_density=density,
        head_kg=headmass,
        shaft_kg=shaftmass,
        shaft_top=top,
        counterweight_kg=collar,
        total_kg=headmass + shaftmass + collar,
        com=target,
        grip_tail_m=LEFT,
        grip_front_m=RIGHT,
        tail=TAIL,
        com_to_front_mm=1000 * (target - RIGHT),
        com_plus_minus_20pct_head=[balance(0.8), balance(1.2)],
        fraction_grip_from_tail=[
            (v - TAIL) / (center[1] - TAIL) for v in [LEFT, RIGHT]
        ],
    )


if __name__ == "__main__":
    report = {
        s: estimate(k)
        for s, k in [("hammer", "chr_atk_dash"), ("axe", "chr_atk_melee_burst")]
    }
    (OUT / "mass.json").write_text(json.dumps(report, indent=1))
    print(report)
