"""Seed pinch, release, landing and displaced soil on the 472 rig."""

import sys
import json
import numpy as np
import motion475_stage as prev
import motion466_stage as rig
import motion472_prop as prop
from motion430_stage import ENTRY as ENTRY

STAGE = prev.STAGE.with_name("motion476")
OUT = prev.OUT.with_name("motion476")
META = STAGE / "476.json"
PORT = 19288
URL = f"http://127.0.0.1:{PORT}"
LABELS = {"chr_farm_plant": "播種"}
SOURCE = OUT.parent / "motion472/body"


def config(key, x):
    return "seed", {
        "bed": x["bed_origin"].tolist(),
        "cover": x["cover_origin"][0].tolist(),
    }


def animate(js):
    cover = np.load(SOURCE / "chr_farm_plant.npz")["cover_origin"]
    return (
        " const cover476="
        + json.dumps(cover.tolist(), allow_nan=False)
        + ";\n"
        + js.replace(
            "m.updateWorldMatrix(true,false);",
            """m.updateWorldMatrix(true,false);
       const earth=v.kit476.cover;
       earth.position.fromArray(cover476[i]).lerp(new THREE.Vector3().fromArray(cover476[j]),u);
       earth.updateWorldMatrix(true,false);""",
        )
    )


def camera(js):
    return (
        rig.detail(js, "476", "0,16,32,37,41,47,50,53,61,n-1")
        .replace(
            "[-1.65,.3,3],[-3,.6,0],[2,.55,2],[-2,1.4,1.5]",
            "[-1.45,.6,3],[-3,.25,.25],[2,.55,2],[-2,.45,1.5]",
        )
        .replace("side?.175:1.31", "side?.124:1.19")
    )


def create(study):
    rig.build(
        study,
        prev,
        "476",
        "475 · 空手掌向",
        "476 · 播種",
        prop.geometry(),
        config,
        SOURCE,
        LABELS,
        209,
        customize=animate,
    )


def verify(key, x):
    return "seed", {"bed": x["bed_origin"].tolist(), "cover": x["cover_origin"][:-1]}


if __name__ == "__main__":
    rig.run(sys.modules[__name__], verify, camera, create)
