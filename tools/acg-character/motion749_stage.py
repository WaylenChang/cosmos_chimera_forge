"""Mount the five balanced heavy melee designs on 428."""

import sys
import motion745_stage as prev
import motion742_prop as tools
from motion618_stage import LENGTHS, FRONT, BURST

OUT = prev.OUT.with_name("motion749")
STAGE = prev.STAGE.with_name("motion749")
META = STAGE / "749.json"
PORT = 19561
URL = f"http://127.0.0.1:{PORT}"
TITLE = "749 · 長柄雙手武器與槍械"
SOURCES = {
    k: (742, OUT.parent / f"motion742/body/{k}_{n * 4 - 3}.npz")
    for k, n in LENGTHS.items()
}
if __name__ == "__main__":
    module = sys.modules[__name__]
    if "--preview" in sys.argv:
        prev.preview(module, SOURCES)
    else:
        prev.build(
            module,
            prev,
            prev.TITLE,
            TITLE,
            SOURCES,
            {618: {"hammer": tools.geometry(FRONT), "axe": tools.geometry(BURST)}},
        )
