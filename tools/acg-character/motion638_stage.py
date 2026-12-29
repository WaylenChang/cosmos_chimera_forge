"""Move remaining field cast axial twist to the forearm at fixed wrist centres."""

import struct
import json
import sys
import numpy as np
from scipy.spatial.transform import Rotation as R
from human_deformation import read
from motion430_stage import MODEL, ENTRY, require, room, encode, append, continuous
import motion633_stage as prev
import motion556_floor as native
from motion457_stage import assemble
from motion430_free import axis_rotation
from motion429_hands import rig, SIDES
from motion432_extra import unit
from motion429_preview import capture
from motion434_screen import fk
import motion569_digits as digits

STAGE = prev.STAGE.with_name("motion638")
OUT = prev.OUT.with_name("motion638")
META = STAGE / "638.json"
PORT = 19450
URL = f"http://127.0.0.1:{PORT}"
KEY = native.KEY


def build():
    meta = json.loads(prev.META.read_bytes())
    room.verify(prev.STAGE, False, meta, prev.URL, ENTRY)
    OUT.mkdir(exist_ok=True)
    raw, doc, arr = read(prev.STAGE / MODEL)
    data = bytearray(raw[28 + struct.unpack_from("<I", raw, 12)[0] :])
    (clip,) = [c for c in doc["animations"] if c["name"] == KEY]
    _, inv, _ = rig(doc, arr)
    bind = {k: np.linalg.inv(v) for k, v in inv.items()}

    def sampler(k):
        (i,) = [
            c["sampler"]
            for c in clip["channels"]
            if c["target"]["path"] == "rotation"
            and doc["nodes"][c["target"]["node"]]["name"] == k
        ]
        require(sum(c["sampler"] == i for c in clip["channels"]) == 1, "shared sampler")
        s = clip["samplers"][i]
        require(np.allclose(arr(s["input"]).ravel(), np.arange(49) / 30), "clock")
        return s, R.from_quat(arr(s["output"]))

    record = {}
    for side in SIDES:
        upper, lo, hand = [side + k for k in ("UpperArm", "LowerArm", "Hand")]
        u, lower, h = [R.from_matrix(bind[k][:3, :3]) for k in (upper, lo, hand)]
        axis = unit(bind[hand][:3, 3] - bind[lo][:3, 3])
        sf, f = sampler(lo)
        sw, w = sampler(hand)
        _, spin = axis_rotation(lower * w * h.inv(), axis)
        turn = R.from_rotvec(spin[:, None] * lower.inv().apply(axis))
        nf, nw = f * turn, turn.inv() * w
        _, res = axis_rotation(lower * nw * h.inv(), axis)
        _, roll = axis_rotation(u * nf * lower.inv(), axis)
        require(
            np.max(abs(res)) < 1e-6
            and (nf * nw * (f * w).inv()).magnitude().max() < 1e-6,
            "palm drift",
        )
        peak = max(
            np.degrees((q[1:] * q[:-1].inv()).magnitude()).max() for q in (nf, nw)
        )
        require(peak < 12 and np.max(abs(roll)) < np.deg2rad(90), "rotation range")
        record[side] = dict(
            before=np.degrees(abs(spin)).max(),
            after=np.degrees(abs(res)).max(),
            forearm=np.degrees(abs(roll)).max(),
            step=peak,
        )
        for s, q in [(sf, nf), (sw, nw)]:
            s["output"] = append(doc, data, continuous(q.as_quat()))
    print(record)
    js = (prev.STAGE / "studio.js").read_bytes()
    label = "633 · 投石索與魚叉收繩".encode()
    require(js.count(label) == 2, "title")
    js = js.replace(label, "638 · 雨森全動作骨架".encode())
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
    (OUT / "trial.json").write_text(json.dumps([dict(clip=KEY, trial=True)]))
    (OUT / "twist.json").write_text(json.dumps(record, indent=2))


def preview():
    if not (OUT / "views" / (KEY + ".json")).exists():
        capture(
            KEY,
            root=OUT,
            stage=STAGE,
            manifest=META,
            transform=lambda js: native.detail(js).replace(
                "32,35,38", "32,35,36,37,38"
            ),
            menu=False,
        )
    native.run(OUT, sys.modules[__name__], False)

    def frames(p):
        return json.loads((p / "views" / (KEY + ".json")).read_bytes())["frames"]

    data = frames(OUT)
    _, doc, arr = read(STAGE / MODEL)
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

    def hands(rows):
        q = {b: np.array([r["joints"][b][3:] for r in rows]) for b in rows[0]["joints"]}
        q.update(time=np.arange(len(rows)), hip=np.zeros((len(rows), 3)))
        world, _ = fk(doc, arr, q)
        return np.stack(
            [
                world[k]
                for k in world
                if "Hand" in k or any(d in k for d in digits.DIGITS)
            ]
        )

    old = frames(OUT.with_name("motion559"))
    pts = hands(data)
    diff = np.max(abs(pts - hands(old)))
    print(pts.shape, diff)
    require(len(pts) >= 32 and diff < 1e-5, "hand drift")
    digits.OUT = OUT
    digits.confirm("638", KEY)


if __name__ == "__main__":
    if "--live" in sys.argv:
        room.verify(STAGE, True, json.loads(META.read_bytes()), URL, ENTRY)
    elif "--preview" in sys.argv:
        preview()
    else:
        build()
