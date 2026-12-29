"""Mount the five balanced heavy melee designs on 428."""

import sys
from motion430_stage import ENTRY as ENTRY
import motion745_stage as mount
import motion756_stage as prev
import motion757_prop as tools
from motion618_stage import LENGTHS, FRONT, BURST

OUT = prev.OUT.with_name("motion762")
STAGE = prev.STAGE.with_name("motion762")
META = STAGE / "762.json"
PORT = 19574
URL = f"http://127.0.0.1:{PORT}"
TITLE = "762 · 長柄武器與槍械全套"
SOURCES = {
    k: (757, OUT.parent / f"motion757/body/{k}_{n * 4 - 3}.npz")
    for k, n in LENGTHS.items()
}
if __name__ == "__main__":
    module = sys.modules[__name__]
    if "--preview" in sys.argv:
        mount.preview(module, SOURCES)
    else:
        mount.build(
            module,
            prev,
            prev.TITLE,
            TITLE,
            SOURCES,
            {618: {"hammer": tools.geometry(FRONT), "axe": tools.geometry(BURST)}},
        )
