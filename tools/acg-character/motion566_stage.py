"""Bake the measured 445 reach once with two short left shoulder corrections for reject.glb."""

import struct
import sys
import json
from scipy.spatial.transform import Rotation as R
import numpy as np
import motion560_stage as prev
from motion564_contact import LIVE, KEY, ARM, OUT as SRC
from motion430_stage import MODEL, ENTRY, room, require, append, encode, continuous
from motion457_stage import assemble
from motion429_preview import capture
from motion445_stage import bare
from motion445_skin import skin_mesh, analyze, read

STAGE = prev.STAGE.with_name("motion566")
OUT = prev.OUT.with_name("motion566")
META = STAGE / "566.json"
PORT = 19378
URL = f"http://127.0.0.1:{PORT}"


def build():
    meta = json.loads(prev.META.read_bytes())
    room.verify(prev.STAGE, False, meta, prev.URL, ENTRY)
    OUT.mkdir(exist_ok=True)
    raw, d, a = read(prev.STAGE / MODEL)
    binary = bytearray(raw[28 + struct.unpack_from("<I", raw, 12)[0] :])
    (clip,) = [c for c in d["animations"] if c["name"] == KEY]
    with np.load(SRC / (KEY + ".npz")) as q:
        for name in ARM:
            (ch,) = [
                c
                for c in clip["channels"]
                if c["target"]["path"] == "rotation"
                and d["nodes"][c["target"]["node"]]["name"] == name
            ]
            require(
                sum(c["sampler"] == ch["sampler"] for c in clip["channels"]) == 1,
                "shared",
            )
            s = clip["samplers"][ch["sampler"]]
            require(
                np.array_equal(a(s["input"]).ravel(), q["time"])
                and q[name].shape == a(s["output"]).shape,
                "clock",
            )
            s["output"] = append(d, binary, continuous(q[name]))
    js = (
        (prev.STAGE / "studio.js")
        .read_bytes()
        .replace("560 · 持盾前刺與推進".encode(), "566 · 拒絕手勢".encode())
    )
    marker = b"if(v.clip?.name!=='chr_field_deploy'){clearFace(v,save,localWrist);"
    require(js.count(marker) == 1, "clearance")
    js = js.replace(
        marker,
        b"if(v.clip?.name!=='chr_field_deploy'&&v.clip?.name!=='chr_emote_no'){clearFace(v,save,localWrist);",
    )
    assemble(
        prev,
        STAGE,
        OUT,
        META,
        PORT,
        meta,
        encode(d, binary),
        js,
        [],
        replacements=[KEY],
        compact=True,
    )
    (OUT / "trial.json").write_text(
        json.dumps([dict(clip=KEY, trial=True, source="445", arm=ARM)])
    )


def camera(js):
    return (
        bare(js)
        .replace(
            "0,Math.round(n*.25),EVENT429??Math.round(n*.5),Math.round(n*.75),n-1",
            "0,8,11,12,13,15,32,57,67,69,71,73,76,n-1",
        )
        .replace(
            "[0,0,3],[3,0,0],[2,.55,2],[-2,.55,2]",
            "[.3,.1,3],[2.4,.34,1.65],[2.25,-.45,1.9],[-1.1,.35,2.5]",
        )
        .replace("side?.156:1.22", "side?.196:1.16")
    )


def preview():
    path = OUT / "views" / (KEY + ".json")
    if not path.exists():
        capture(KEY, root=OUT, stage=STAGE, manifest=META, transform=camera)
    data = json.loads(path.read_bytes())
    frames = data["frames"]
    old = json.loads(LIVE.read_bytes())["frames"]
    require(data["bare"] and len(frames) == len(old) == 111, "clip")

    def rotations(src, k):
        return R.from_quat([f["joints"][k][3:] for f in src])

    errors = {}
    with np.load(SRC / (KEY + ".npz")) as q:
        for k in old[0]["joints"]:
            v = rotations(frames, k)
            expected = R.from_quat(q[k][:-1]) if k in ARM else rotations(old, k)
            errors[k] = float(np.degrees((v.inv() * expected).magnitude()).max())
    change = {
        k: float(
            np.degrees(
                (rotations(old, k).inv() * rotations(frames, k)).magnitude()
            ).max()
        )
        for k in errors
    }
    require(
        max(errors.values()) < 0.001
        and {k for k, v in change.items() if v > 0.001} == {"LeftUpperArm"},
        "new override",
    )
    _, doc, arr = read(STAGE / MODEL)
    report = analyze(doc, arr, skin_mesh(doc, arr), path)
    (OUT / "skin.json").write_text(
        json.dumps(dict(errors=errors, change=change, report=report), indent=2)
    )
    require(not any(report["crossings"].values()), "remaining crossings")


if __name__ == "__main__":
    if "--live" in sys.argv:
        room.verify(STAGE, True, json.loads(META.read_bytes()), URL, ENTRY)
    elif "--preview" in sys.argv:
        preview()
    else:
        build()
