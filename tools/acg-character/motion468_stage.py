"""Water a seedling from a neck grip. Use the 465 body and the observed 459 event."""

import sys
import motion466_stage as prev
import motion465_prop as prop
from motion430_stage import ENTRY as ENTRY

STAGE = prev.STAGE.with_name("motion468")
OUT = prev.OUT.with_name("motion468")
META = STAGE / "468.json"
PORT = 19280
URL = f"http://127.0.0.1:{PORT}"
LABELS = {"chr_craft_water": "澆水"}
SOURCE = OUT.parent / "motion465/body"


def config(key, x):
    return "bottle", {"plant": x["plant_origin"].tolist()}


def camera(js):
    return prev.detail(js, "468", "0,33,41,57,63,73,86,92,99,n-1").replace(
        "[-1.65,.3,3],[-3,.6,0]", "[-1.2,.49,3],[-3,.3,.25]"
    )


def create(study):
    prev.build(
        study,
        prev,
        "468",
        "466 · 桌面取放",
        "468 · 澆水",
        prop.geometry(),
        config,
        SOURCE,
        LABELS,
        205,
    )


if __name__ == "__main__":
    prev.run(sys.modules[__name__], config, camera, create)
