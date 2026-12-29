"""Unify the two heavy action families using the same balanced meshes and 490 mm grip span."""

import sys
import numpy as np
import motion755_stage as prev
import motion745_stage as mount
import motion746_prop as shared
import motion757_prop as gear
from motion618_stage import FRONT, BURST
from motion430_stage import ENTRY as ENTRY, require
from motion750_progress import publish

OUT = prev.OUT.with_name("motion756")
STAGE = prev.STAGE.with_name("motion756")
META = STAGE / "756.json"
PORT = 19568
URL = f"http://127.0.0.1:{PORT}"
TITLE = "756 · 雨森長柄武器與槍械"
SOURCES = {
    k: (746, OUT.parent / f"motion746/advance/body/{k}_{n}.npz")
    for k, n in zip(shared.EVENT, [133, 141, 237, 133], strict=True)
}


def build():
    hammer = gear.geometry(FRONT)
    axe = gear.geometry(BURST)
    require(len(SOURCES) == 4 and np.isclose(gear.RIGHT - gear.LEFT, 0.49), "span")
    for k in SOURCES:
        ref = hammer if shared.model(k) == shared.shared.hammer else axe
        require(
            all(
                np.array_equal(x, y) for x, y in zip(gear.geometry(k), ref, strict=True)
            ),
            k + " geometry",
        )
    mount.build(
        sys.modules[__name__],
        prev,
        prev.TITLE,
        TITLE,
        SOURCES,
        {510: {"hammer": hammer}, 585: {"axe": axe}},
    )
    publish()


if __name__ == "__main__":
    if "--preview" in sys.argv:
        mount.preview(sys.modules[__name__], SOURCES)
    else:
        build()
