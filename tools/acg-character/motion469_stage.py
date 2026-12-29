"""Check both floor pickups with a single object in the actor coordinate frame."""

import sys
import motion468_stage as prev
import motion466_stage as rig
import motion462_floor as prop
from motion430_stage import ENTRY as ENTRY

STAGE = prev.STAGE.with_name("motion469")
OUT = prev.OUT.with_name("motion469")
META = STAGE / "469.json"
PORT = 19281
URL = f"http://127.0.0.1:{PORT}"
LABELS = {"chr_interact_pickup": "撿起帽子", "chr_pickup_kneeling": "跪姿拾取"}
SOURCE = OUT.parent / "motion462/body"


def config(key, x):
    return ("hat" if key.endswith("_pickup") else "sample"), {}


def camera(js):
    return (
        rig.detail(
            js,
            "469",
            "...(clip.endsWith('_pickup')?[0,5,8,9,10,11,13,16,n-1]:[0,10,20,25,28,29,31,40,n-1])",
        )
        .replace("[-1.65,.3,3],[-3,.6,0]", "[-1.2,.49,3],[-3,.25,.25]")
        .replace("side?.175:1.31", "side?.19:1.22")
    )


def create(study):
    rig.build(
        study,
        prev,
        "469",
        "468 · 澆水",
        "469 · 地面拾取",
        prop.geometry(),
        config,
        SOURCE,
        ["chr_pickup_kneeling"],
        206,
    )


if __name__ == "__main__":
    rig.run(sys.modules[__name__], config, camera, create)
