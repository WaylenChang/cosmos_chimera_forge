"""Trial 471 palm directions in the combined room without changing fingers or events."""

import csv
import json
import struct
import sys
import numpy as np
from scipy.spatial.transform import Rotation as R
from human_deformation import read
from motion430_stage import MODEL, ENTRY, require, room, append, continuous, encode
from motion445_stage import bare
import motion470_stage as prev
from motion457_stage import assemble
from motion429_preview import capture
from motion463_palm import measure

STAGE = prev.STAGE.with_name("motion475")
OUT = prev.OUT.with_name("motion475")
META = STAGE / "475.json"
PORT = 19287
URL = f"http://127.0.0.1:{PORT}"
SOURCE = OUT.parent / "motion471"
NAMES = [
    "chr_" + s
    for s in ["command_overload", "pet_xs", "command_recall", "sup_ally", "sup_self"]
]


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
                bone in ("LeftLowerArm", "RightLowerArm", "LeftHand", "RightHand"),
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
    require(len(records) == 5, "scope")
    js = (
        (prev.STAGE / "studio.js")
        .read_bytes()
        .replace("470 · 雙人交杯".encode(), "475 · 空手掌向".encode())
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
    )
    (OUT / "trial.json").write_text(json.dumps(records, indent=2))


def verify(k):
    old, now = [
        json.loads((OUT.parent / name / "views" / (k + ".json")).read_bytes())
        for name in ("motion445", "motion475")
    ]
    require(now["bare"] and now["n"] == old["n"], "bare")
    fingers = 0.0
    anchors = 0.0
    for a, b in zip(old["frames"], now["frames"], strict=True):
        for bone, x in a["joints"].items():
            y = b["joints"][bone]
            if bone.endswith(("Proximal", "Intermediate", "Distal")):
                fingers = max(
                    fingers,
                    float(
                        np.degrees(
                            (R.from_quat(x[3:]).inv() * R.from_quat(y[3:])).magnitude()
                        )
                    ),
                )
            elif bone.endswith(("Hand", "LowerArm", "UpperArm", "Shoulder")):
                anchors = max(
                    anchors, 1000 * float(np.linalg.norm(np.array(x[:3]) - y[:3]))
                )
    require(fingers < 0.001, "finger drift")
    print(k, "digit delta deg", fingers, "live anchor delta mm", anchors)
    return dict(clip=k, digit_deg=fingers, anchor_mm=anchors)


def preview():
    rows = []
    with (SOURCE / "facing.csv").open() as f:
        cues = list(csv.DictReader(f))
    for k in NAMES:
        if not (OUT / "views" / (k + ".json")).exists():
            event = next(r for r in cues if r["clip"] == k and r["policy"] == "fit")
            a, b = int(event["first"]), int(event["last"])

            def detail(js):
                return bare(js).replace(
                    "0,Math.round(n*.25),EVENT429??Math.round(n*.5),Math.round(n*.75),n-1",
                    f"0,{max(1, a - 2)},{a},{(a + b) // 2},{b},Math.min(n-1,{b + 2}),n-1",
                )

            capture(k, root=OUT, stage=STAGE, manifest=META, transform=detail)
        rows.append(verify(k))
    (OUT / "mounted.json").write_text(json.dumps(rows, indent=2))
    measure(OUT, STAGE, OUT, [k[4:] for k in NAMES])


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
