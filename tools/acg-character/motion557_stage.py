"""Compare an isolated upper-arm candidate to the untouched fitted cast."""

import struct
import json
import sys
import numpy as np
from scipy.spatial.transform import Rotation as R
from human_deformation import read
from motion430_stage import MODEL, ENTRY, require, room, append, continuous, encode
import motion548_stage as prev
import motion556_floor as native
from motion457_stage import assemble

STAGE = prev.STAGE.with_name("motion557")
OUT = prev.OUT.with_name("motion557")
META = STAGE / "557.json"
PORT = 19369
URL = f"http://127.0.0.1:{PORT}"
KEY = native.KEY
BONE = "LeftUpperArm"


def build():
    meta = json.loads(prev.META.read_bytes())
    room.verify(prev.STAGE, False, meta, prev.URL, ENTRY)
    OUT.mkdir(exist_ok=True)
    raw, doc, arr = read(prev.STAGE / MODEL)
    data = bytearray(raw[28 + struct.unpack_from("<I", raw, 12)[0] :])
    (clip,) = [c for c in doc["animations"] if c["name"] == KEY]
    (index,) = [
        c["sampler"]
        for c in clip["channels"]
        if c["target"]["path"] == "rotation"
        and doc["nodes"][c["target"]["node"]]["name"] == BONE
    ]
    require(sum(c["sampler"] == index for c in clip["channels"]) == 1, "shared")
    s = clip["samplers"][index]
    with np.load(OUT.parent / "motion551/option_only.npz") as x:
        q = continuous(x[BONE])
        require(
            len(q) == 49 and np.allclose(x["time"], arr(s["input"]).ravel()), "clock"
        )
        diff = np.degrees(
            (R.from_quat(arr(s["output"])).inv() * R.from_quat(q)).magnitude()
        )
        require(1 < max(diff) < 2.61 and max(diff[[0, -1]]) < 1e-4, "arm")
        s["output"] = append(doc, data, q)
    js = (
        (prev.STAGE / "studio.js")
        .read_bytes()
        .replace("548 · 劍盾突刺與架防".encode(), "557 · 左手避膝試驗".encode())
    )
    mark = b"const climbStart="
    require(js.count(mark) == 1, "startup")
    js = js.replace(mark, mark + b"startup==='field_deploy'||")
    assemble(
        prev,
        STAGE,
        OUT,
        META,
        PORT,
        meta,
        encode(doc, data),
        js,
        [],
        replacements=[KEY],
        compact=True,
    )
    (OUT / "trial.json").write_text(
        json.dumps([dict(clip=KEY, trial=True, changed=BONE, max_deg=float(max(diff)))])
    )


def preview():
    native.run(OUT, sys.modules[__name__], False)

    def frames(p):
        return json.loads((p / "views" / (KEY + ".json")).read_bytes())["frames"]

    from collections import defaultdict

    errors = defaultdict(float)
    for a, b in zip(frames(native.OUT), frames(OUT), strict=True):
        for k, x in a["joints"].items():
            y = b["joints"][k]
            angle = float(
                np.degrees((R.from_quat(x[3:]).inv() * R.from_quat(y[3:])).magnitude())
            )
            errors[k] = max(errors[k], angle)
    print({k: v for k, v in errors.items() if v > 0.001})
    require(
        {k for k, v in errors.items() if v > 0.001} == {BONE} and errors[BONE] < 2.61,
        "pose drift",
    )
    (OUT / "angles.json").write_text(json.dumps(errors, indent=2))


if __name__ == "__main__":
    if "--live" in sys.argv:
        room.verify(STAGE, True, json.loads(META.read_bytes()), URL, ENTRY)
    elif "--preview" in sys.argv:
        preview()
    else:
        build()
