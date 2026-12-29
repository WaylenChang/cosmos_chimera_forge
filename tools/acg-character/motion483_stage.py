"""Mounted preview of the new fantasy heavy-crossbow motion with no event binding."""

import sys
import motion482_stage as prev
import motion466_stage as rig
import motion478_prop as prop
from motion430_stage import ENTRY as ENTRY

STAGE = prev.STAGE.with_name("motion483")
OUT = prev.OUT.with_name("motion483")
META = STAGE / "483.json"
PORT = 19295
URL = f"http://127.0.0.1:{PORT}"
LABELS = {"chr_reload_2h": "雙手裝填"}
SOURCE = OUT.parent / "motion478/body"


def config(key, x):
    return "launcher", {}


def camera(js):
    return (
        rig.detail(js, "483", "0,12,20,26,32,39,47,56,67,n-1")
        .replace(
            "[-1.65,.3,3],[-3,.6,0],[2,.55,2],[-2,1.4,1.5]",
            "[-1.45,.45,3],[-3,.38,.25],[2,1.4,.7],[-2,1.4,.7]",
        )
        .replace("side?.175:1.31", "side?.21:1.32")
    )


def create(study):
    rig.build(
        study,
        prev,
        "483",
        "482 · 備料與調藥",
        "483 · 雙手裝填",
        {"launcher": prop.geometry()},
        config,
        SOURCE,
        LABELS,
        212,
    )


if __name__ == "__main__":
    rig.run(sys.modules[__name__], config, camera, create)
