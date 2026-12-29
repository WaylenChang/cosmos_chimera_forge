"""Rig calibration for left shield and optional project sword."""

from motion543_prop import (
    h as h,
    SRC as SRC,
    read as read,
    geometry as paired,
    spec as spec,
    evaluate as evaluate,
)
from motion430_fist import hand_pose

OUT = h.BASE / "motion570"


def geometry(shield_only=False):
    mesh = paired()
    if shield_only:
        del mesh["sword"]
    return mesh


def relaxed(inv):
    return hand_pose(
        "Right",
        inv,
        {
            "Index": (18, 21, 12),
            "Middle": (22, 26, 13),
            "Ring": (26, 29, 15),
            "Little": (29, 31, 18),
        },
        ((20, 6, 18), (15, 7, 6), (16, 5, 0)),
    )
