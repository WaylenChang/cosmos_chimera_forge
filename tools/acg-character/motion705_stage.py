"""Integrate only the six lower-body support channels for the stationary field."""

import json
import struct
import sys
from hashlib import sha256
import numpy as np
from scipy.spatial.transform import Rotation as R
import motion698_stage as prev
from motion430_stage import ENTRY, MODEL, encode, require, room
from motion457_stage import assemble
from motion656_stage import patch
from human_deformation import read
from motion429_preview import capture
from motion683_stage import detail
from motion445_skin import analyze, skin_mesh
import motion569_digits as digits
import motion675_skin as skin

OUT = prev.OUT.with_name("motion705")
STAGE = prev.STAGE.with_name("motion705")
META = STAGE / "705.json"
PORT = 19517
URL = f"http://127.0.0.1:{PORT}"
FIELD = "chr_field_deploy"
SOURCES = {FIELD: OUT.with_name("motion701") / "body" / (FIELD + ".npz")}


def build():
    meta = json.loads(prev.META.read_bytes())
    room.verify(prev.STAGE, True, meta, prev.URL, ENTRY)
    OUT.mkdir(exist_ok=True)
    raw, d, a = read(prev.STAGE / MODEL)
    binary = bytearray(raw[28 + struct.unpack_from("<I", raw, 12)[0] :])
    trial = []
    for k, file in SOURCES.items():
        q = dict(np.load(file))
        require(
            set(q) - {"time"}
            == {
                s + b
                for s in ("Left", "Right")
                for b in ("UpperLeg", "LowerLeg", "Foot")
            },
            "support",
        )
        row = patch(d, a, binary, k, q)
        row["source"] = sha256(file.read_bytes()).hexdigest()
        trial.append(row)
    js = (prev.STAGE / "studio.js").read_bytes()
    label = "698 · 吹箭與軍旗".encode()
    require(js.count(label) == 2, "owner")
    js = js.replace(label, "705 · 場域施放支撐".encode())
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
        replacements=list(SOURCES),
        compact=True,
    )
    (OUT / "trial.json").write_text(json.dumps(trial, indent=2))


def preview():
    _, d, a = read(STAGE / MODEL)
    parts = skin_mesh(d, a)
    report = {}
    for row in json.loads((OUT / "trial.json").read_bytes()):
        k = row["clip"]
        file = SOURCES[k]
        require(sha256(file.read_bytes()).hexdigest() == row["source"], k)
        path = OUT / "views" / (k + ".json")
        if not path.exists():
            capture(k, root=OUT, stage=STAGE, manifest=META, transform=detail)
        data = json.loads(path.read_bytes())
        frames = data["frames"]
        q = dict(np.load(file))
        grid = q.pop("time")
        times = np.array([r["time"] for r in frames])
        require(data["bare"] and np.allclose(grid[:-1], times, atol=1e-6), k)
        errors = {}
        for bone, v in q.items():
            observed = R.from_quat([r["joints"][bone][3:] for r in frames])
            errors[bone] = float(
                np.max(np.degrees((observed.inv() * R.from_quat(v[:-1])).magnitude()))
            )
        require(max(errors.values()) < 0.002, "driver")
        report[k] = dict(deg=errors, skin=analyze(d, a, parts, path))
        digits.OUT = OUT
        digits.confirm("705", k)
        (OUT / "audit.json").write_text(json.dumps(report, indent=2))
        print(k, errors, flush=True)


def dense():
    skin.PACK = skin.PACK / "gear"
    skin.setup()
    from scipy.spatial.transform import Slerp

    for k, file in SOURCES.items():
        q = dict(np.load(file))
        grid = q.pop("time")

        def apply(tracks, t):
            for bone, v in q.items():
                tracks[bone, "rotation"] = Slerp(grid, R.from_quat(v))(
                    np.clip(t, *grid[[0, -1]])
                ).as_quat()

        result = skin.solve(k, 120, apply)
        result["source"] = sha256(file.read_bytes()).hexdigest()
        (OUT / (k + "-120.json")).write_text(json.dumps(result, indent=2))
        print(k, result)
        require(not result["hits"], "contact")


if __name__ == "__main__":
    if "--preview" in sys.argv:
        preview()
    elif "--dense" in sys.argv:
        dense()
    else:
        build()
