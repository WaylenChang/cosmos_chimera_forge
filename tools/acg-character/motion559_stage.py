"""Calibrate vertical support on a separate copy. Preserve all rotation tracks."""

import struct
import json
import sys
import numpy as np
from scipy.spatial.transform import Rotation as R
from human_deformation import read
from motion430_stage import MODEL, ENTRY, require, room, encode
import motion557_stage as prev
import motion556_floor as native
from motion457_stage import assemble

STAGE = prev.STAGE.with_name("motion559")
OUT = prev.OUT.with_name("motion559")
META = STAGE / "559.json"
PORT = 19371
URL = f"http://127.0.0.1:{PORT}"
KEY = native.KEY
BONE = "Root"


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
        if c["target"]["path"] == "translation"
        and doc["nodes"][c["target"]["node"]]["name"] == BONE
    ]
    require(sum(c["sampler"] == index for c in clip["channels"]) == 1, "shared")
    s = clip["samplers"][index]
    t = arr(s["input"]).ravel()
    value = arr(s["output"]).copy()
    require(len(t) == len(value) == 49 and np.allclose(t, np.arange(49) / 30), "clock")
    old = json.loads((prev.OUT / "sole.json").read_bytes())
    measured = np.array([r["sole_mm"] for r in old]) * 0.001
    require(len(measured) == 48 and np.max(abs(measured)) < 0.041, "support reference")
    # Endpoint is excluded by the fixed player. Estimate it from the nearly stationary sole relative to Root.
    diff = np.r_[measured, measured[-1] + value[-1, 1] - value[-2, 1]]
    value[:, 1] -= diff
    binary = np.asarray(value, dtype="<f4").tobytes()
    access = doc["accessors"][s["output"]]
    require(access["type"] == "VEC3" and access["componentType"] == 5126, "root")
    a = dict(access, bufferView=len(doc["bufferViews"]), byteOffset=0)
    for label, func in [("max", np.max), ("min", np.min)]:
        if label in a:
            a[label] = func(value, axis=0).tolist()
    doc["bufferViews"].append(
        dict(buffer=0, byteOffset=len(data), byteLength=len(binary))
    )
    data.extend(binary)
    s["output"] = len(doc["accessors"])
    doc["accessors"].append(a)
    js = (
        (prev.STAGE / "studio.js")
        .read_bytes()
        .replace("557 · 左手避膝試驗".encode(), "559 · 場域施放貼地試驗".encode())
    )
    calls = b"clearFace(v,save,localWrist);separateReach(v,save,localWrist)"
    require(js.count(calls) == 1, "reach override")
    js = js.replace(calls, b"if(v.clip?.name!=='chr_field_deploy'){" + calls + b"}")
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
        json.dumps(
            [
                dict(
                    clip=KEY,
                    trial=True,
                    changed=BONE,
                    vertical_correction_m=(-diff).tolist(),
                )
            ]
        )
    )


def preview():
    native.run(OUT, sys.modules[__name__], False)

    def frames(p):
        return json.loads((p / "views" / (KEY + ".json")).read_bytes())["frames"]

    data = frames(OUT)
    _, doc, arr = read(prev.STAGE / MODEL)
    (clip,) = [c for c in doc["animations"] if c["name"] == KEY]
    errors = {}
    for ch in clip["channels"]:
        k = doc["nodes"][ch["target"]["node"]]["name"]
        if k not in data[0]["joints"] or ch["target"]["path"] != "rotation":
            continue
        a = arr(clip["samplers"][ch["sampler"]]["output"])[:-1]
        b = [f["joints"][k][3:] for f in data]
        errors[k] = float(
            np.degrees((R.from_quat(a).inv() * R.from_quat(b)).magnitude()).max()
        )
    print(len(errors), max(errors.values()))
    require(len(errors) >= 52 and max(errors.values()) < 0.001, "pose drift")
    require(
        max(abs(r["sole_mm"]) for r in json.loads((OUT / "sole.json").read_bytes()))
        < 0.1,
        "support residual",
    )
    (OUT / "angles.json").write_text(json.dumps(errors, indent=2))


if __name__ == "__main__":
    if "--live" in sys.argv:
        room.verify(STAGE, True, json.loads(META.read_bytes()), URL, ENTRY)
    elif "--preview" in sys.argv:
        preview()
    else:
        build()
