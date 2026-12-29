"""Mount retimed 428 rolls and compare every original mixer step to the new tracks."""

from hashlib import sha256
import json
import struct
import sys
import numpy as np
from motion430_stage import ENTRY, MODEL, room, require, encode
from motion429_preview import capture
from motion683_stage import detail
from motion445_skin import analyze, skin_mesh
from motion457_stage import assemble
from motion670_parity import compare
import motion569_digits as digits
import motion705_stage as prev
import motion702_body as solve
import motion675_skin as skin
from human_deformation import read

OUT = prev.OUT.with_name("motion707")
STAGE = prev.STAGE.with_name("motion707")
META = STAGE / "707.json"
PORT = 19519
URL = f"http://127.0.0.1:{PORT}"
SOURCES = {k: OUT.with_name("motion702") / "body" / (k + ".npz") for k in solve.cases}


def dense():
    OUT.mkdir(exist_ok=True)
    skin.PACK = skin.PACK / "gear"
    skin.setup()
    for k, file in SOURCES.items():
        dest = OUT / (k + "-120.json")
        digest = sha256(file.read_bytes()).hexdigest()
        if dest.exists() and json.loads(dest.read_bytes())["source"] == digest:
            continue
        values = dict(np.load(file))

        def change(q, t):
            require(np.allclose(t, values["time"], atol=1e-7), k)
            q.update(solve.apply(q, values))

        r = skin.solve(k, 120, change)
        r["source"] = digest
        print(k, r["hits"], flush=True)
        dest.write_text(json.dumps(r, indent=2))
        require(not r["hits"], "new crossings")


def build():
    meta = json.loads(prev.META.read_bytes())
    room.verify(prev.STAGE, True, meta, prev.URL, ENTRY)
    raw, d, a = read(prev.STAGE / MODEL)
    binary = bytearray(raw[28 + struct.unpack_from("<I", raw, 12)[0] :])
    trial = []
    for k, file in SOURCES.items():
        proof = json.loads((OUT / (k + "-120.json")).read_bytes())
        require(
            proof["source"] == sha256(file.read_bytes()).hexdigest()
            and not proof["hits"],
            "contact proof",
        )
        row = solve.patch(d, a, binary, k, np.load(file))
        row["source"] = proof["source"]
        trial.append(row)
    js = (prev.STAGE / "studio.js").read_bytes()
    label = "705 · 場域施放支撐".encode()
    require(js.count(label) == 2, "owner")
    js = js.replace(label, "707 · 滾身與起步".encode())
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
        values = dict(np.load(file))
        require(
            data["bare"]
            and np.allclose(
                values["time"][:-1:4], [r["time"] for r in frames], atol=1e-6
            ),
            k,
        )
        c = next(c for c in d["animations"] if c["name"] == k)
        err = compare(d, a, c, frames)
        peak = max(x.max() for x in err.values())
        require(len(err) == 53 and peak < 0.01, "room")
        report[k] = dict(peak_deg=float(peak), skin=analyze(d, a, parts, path))
        digits.OUT = OUT
        digits.confirm("707", k)
        (OUT / "audit.json").write_text(json.dumps(report, indent=2))
        print(k, peak, flush=True)


if __name__ == "__main__":
    if "--preview" in sys.argv:
        preview()
    elif "--dense" in sys.argv:
        dense()
    else:
        build()
