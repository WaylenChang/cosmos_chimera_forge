"""Validate ledge arm clearance without adding the previous reach solver a second time."""

import json
import struct
import sys
import numpy as np
from scipy.spatial.transform import Rotation as R
from human_deformation import read
from motion430_stage import MODEL, ENTRY, require, room, append, continuous, encode
from motion445_stage import bare
import motion638_stage as prev
import motion569_digits as digits
from motion457_stage import assemble
from motion429_preview import capture
from motion445_skin import skin_mesh, analyze

STAGE = prev.STAGE.with_name("motion641")
OUT = prev.OUT.with_name("motion641")
META = STAGE / "641.json"
PORT = 19453
URL = f"http://127.0.0.1:{PORT}"
SOURCE = OUT.parent / "motion485"
NAMES = ["chr_ledge_climb_up"]


def build():
    meta = json.loads(prev.META.read_bytes())
    room.verify(prev.STAGE, False, meta, prev.URL, ENTRY)
    OUT.mkdir(exist_ok=True)
    raw, doc, arr = read(prev.STAGE / MODEL)
    data = raw[28 + struct.unpack_from("<I", raw, 12)[0] :]
    records = []
    for clip in doc["animations"]:
        key = clip["name"]
        if key not in NAMES:
            continue
        x = dict(np.load(SOURCE / (key + ".npz")))
        t = x.pop("time")
        edited = set()
        for ch in clip["channels"]:
            p = ch["target"]
            bone = doc["nodes"][p["node"]]["name"]
            if bone not in x or p["path"] != "rotation":
                continue
            require(
                bone
                in {
                    side + p
                    for side in ("Left", "Right")
                    for p in [
                        "UpperArm",
                        "LowerArm",
                        "Hand",
                        *[
                            d + s
                            for d in ("Thumb", "Index", "Middle", "Ring", "Little")
                            for s in ("Proximal", "Intermediate", "Distal")
                        ],
                    ]
                },
                "unexpected edit",
            )
            i = ch["sampler"]
            s = clip["samplers"][i]
            require(
                sum(c["sampler"] == i for c in clip["channels"]) == 1
                and bone not in edited,
                "shared",
            )
            q = continuous(x[bone])
            require(
                np.array_equal(arr(s["input"]).ravel(), t)
                and arr(s["output"]).shape == q.shape,
                key + " " + bone,
            )
            s["output"] = append(doc, data, q)
            edited.add(bone)
        require(edited and edited == set(x), key)
        records.append(dict(clip=key, trial=True, updated=sorted(edited)))
    require(len(records) == 1, "scope")
    js = (
        (prev.STAGE / "studio.js")
        .read_bytes()
        .replace("638 · 雨森全動作骨架".encode(), "641 · 雨森全動作骨架".encode())
    )
    calls = b"clearFace(v,save,localWrist);separateReach(v,save,localWrist)"
    require(js.count(calls) == 1, "unexpected clearance solver")
    js = js.replace(
        calls, b"if(!localWrist||v.clip?.name!=='chr_ledge_climb_up'){" + calls + b"}"
    )
    mark = b"const climbStart="
    require(js.count(mark) == 1, "startup")
    js = js.replace(
        mark,
        mark + json.dumps([k[4:] for k in NAMES]).encode() + b".includes(startup)||",
    )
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
        replacements=NAMES,
        compact=True,
    )
    (OUT / "trial.json").write_text(json.dumps(records, indent=2))


def preview():
    k = NAMES[0]
    path = OUT / "views" / (k + ".json")

    def detail(js):
        return bare(js).replace(
            "0,Math.round(n*.25),EVENT429??Math.round(n*.5),Math.round(n*.75),n-1",
            "0,8,24,26,30,35,45,47,48,49,50,51,52,53,55,70,n-1",
        )

    if not path.exists():
        capture(k, root=OUT, stage=STAGE, manifest=META, transform=detail)
    old, now = [
        json.loads(p.read_bytes())
        for p in (OUT.parent / "motion445/views" / path.name, path)
    ]
    x = dict(np.load(SOURCE / (k + ".npz")))
    t = x.pop("time")
    require(now["bare"] and now["n"] == old["n"] == len(t) - 1, "bare")
    angles = {}
    for bone, q in x.items():
        obs = R.from_quat([r["joints"][bone][3:] for r in now["frames"]])
        angles[bone] = np.degrees((obs.inv() * R.from_quat(q[:-1])).magnitude().max())
    require(max(angles.values()) < 0.001, "runtime override")
    for a, b in zip(old["frames"], now["frames"], strict=True):
        require(
            all(
                np.allclose(a["joints"][bone], b["joints"][bone], atol=1.0e-6)
                for bone in set(a["joints"]) - set(x)
            ),
            "unrelated bone",
        )
    _, d, arr = read(STAGE / MODEL)
    report = analyze(d, arr, skin_mesh(d, arr), path)
    (OUT / "skin.json").write_text(
        json.dumps(dict(angles=angles, report=report), indent=2)
    )
    print("Worst error", max(angles.values()))
    digits.OUT = OUT
    digits.confirm("641", k)


if __name__ == "__main__":
    if "--serve" in sys.argv or "--live" in sys.argv:
        m = json.loads(META.read_bytes())
        room.verify(STAGE, "--live" in sys.argv, m, URL, ENTRY)
        if "--serve" in sys.argv:
            room.serve(STAGE, m, ENTRY)
        print("Verified", URL + ENTRY)
    elif "--preview" in sys.argv:
        preview()
    else:
        build()
