"""Reconstruct fitted 428 bow and spear arms, preserving all object clocks."""

from hashlib import sha256
import json
import struct
import sys
import csv
from importlib import import_module
import numpy as np
from motion430_stage import ENTRY, MODEL, room, require, encode
from motion429_preview import capture
from motion445_skin import analyze, skin_mesh
from motion457_stage import assemble
from motion670_parity import compare
import motion569_digits as digits
import motion707_stage as prev
from motion430_stage import append, continuous
from scipy.spatial.transform import Rotation, Slerp
from human_deformation import read

OUT = prev.OUT.with_name("motion715")
STAGE = prev.STAGE.with_name("motion715")
META = STAGE / "715.json"
PORT = 19527
URL = f"http://127.0.0.1:{PORT}"
SOURCES = {
    p.stem: p
    for n in (711, 709)
    for p in (OUT.with_name(f"motion{n}") / "body").glob("chr_*.npz")
}


def base():
    with (OUT.parent / "motion630/667/roll/catalog.csv").open(
        encoding="utf-8-sig"
    ) as f:
        return {r["id"]: int(r["study"]) for r in csv.DictReader(f)}


def patch(d, a, binary, k, q):
    times = q.pop("time")
    c = next(c for c in d["animations"] if c["name"] == k)
    changed = []
    clock = None
    for ch in c["channels"]:
        b = d["nodes"][ch["target"]["node"]]["name"]
        if b not in q or ch["target"]["path"] != "rotation":
            continue
        require(
            sum(x["sampler"] == ch["sampler"] for x in c["channels"]) == 1
            and b not in changed,
            b,
        )
        sampler = c["samplers"][ch["sampler"]]
        t = a(sampler["input"]).ravel()
        seq = q[b]
        require(
            np.allclose(t[[0, -1]], times[[0, -1]], atol=1e-7, rtol=0), k + " timing"
        )
        if len(times) > len(t):
            require(
                len(times) == 4 * len(t) - 3
                and np.allclose(times[::4], t, atol=1e-7, rtol=0),
                k + " subdivision",
            )
            if clock is None:
                exact = times.astype("<f4")
                exact[::4] = t
                clock = append(d, binary, exact)
                d["accessors"][clock].update(
                    type="SCALAR", min=[float(t[0])], max=[float(t[-1])]
                )
            sampler["input"] = clock
        elif len(t) > len(times):
            require(
                len(t) == 2 * len(times) - 1
                and np.allclose(t[::2], times, atol=1e-7, rtol=0),
                k + " native grid",
            )
            seq = Slerp(t[::2], Rotation.from_quat(seq))(t).as_quat()
        else:
            require(np.allclose(t, times, atol=1e-7, rtol=0), k + " original grid")
        sampler["output"] = append(d, binary, continuous(seq))
        changed.append(b)
    require(set(changed) == set(q), k + " arm tracks")
    return dict(clip=k, trial=True, updated=changed)


def build():
    meta = json.loads(prev.META.read_bytes())
    room.verify(prev.STAGE, True, meta, prev.URL, ENTRY)
    OUT.mkdir(exist_ok=True)
    raw, d, a = read(prev.STAGE / MODEL)
    binary = bytearray(raw[28 + struct.unpack_from("<I", raw, 12)[0] :])
    trial = []
    require(len(SOURCES) == 13, "bow and spear")
    for k, file in SOURCES.items():
        q = dict(np.load(file))
        require(
            set(q) - {"time"}
            <= {
                side + b
                for side in ("Left", "Right")
                for b in ("Shoulder", "UpperArm", "LowerArm", "Hand")
            },
            "arm scope",
        )
        row = patch(d, a, binary, k, q)
        row["source"] = sha256(file.read_bytes()).hexdigest()
        trial.append(row)
    js = (prev.STAGE / "studio.js").read_bytes()
    label = "707 · 滾身與起步".encode()
    require(js.count(label) == 2, "owner")
    js = js.replace(label, "715 · 弓與長矛".encode())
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


def camera(tag):
    if tag == 446:
        from motion446_bow import detail

        return detail
    if tag == 450:
        from motion450_stage import events

        return events
    return import_module(f"motion{tag}_stage").camera


def object_delta(k, tag, frames):
    before = json.loads((OUT.parent / f"motion{tag}/views/{k}.json").read_bytes())[
        "frames"
    ]
    require(len(before) == len(frames), "trial duration")
    peak = 0.0
    for a, b in zip(before, frames):
        if tag in (446, 450):
            require(a["visible"] == b["visible"], "arrow release")
            vectors = [(a[j], b[j]) for j in ("bow", "arrow")]
        else:
            require(set(a["objects"]) == set(b["objects"]) == {"spear"}, "prop owner")
            vectors = [(a["objects"]["spear"], b["objects"]["spear"])]
        for u, v in vectors:
            peak = max(peak, float(np.max(abs(np.array(u) - v))))
    require(peak < 1.0e-4, k + " tool mismatch " + str(peak))
    return peak


def preview():
    _, d, a = read(STAGE / MODEL)
    parts = skin_mesh(d, a)
    report = {}
    tags = base()
    for row in json.loads((OUT / "trial.json").read_bytes()):
        k = row["clip"]
        file = SOURCES[k]
        require(sha256(file.read_bytes()).hexdigest() == row["source"], k)
        path = OUT / "views" / (k + ".json")
        if not path.exists():
            capture(k, root=OUT, stage=STAGE, manifest=META, transform=camera(tags[k]))
        data = json.loads(path.read_bytes())
        frames = data["frames"]
        c = next(c for c in d["animations"] if c["name"] == k)
        err = compare(d, a, c, frames)
        peak = max(x.max() for x in err.values())
        require(len(err) == 53 and peak < 0.01, k + " room " + str(peak))
        delta = object_delta(k, tags[k], frames)
        report[k] = dict(
            peak_deg=float(peak), tool_delta=delta, skin=analyze(d, a, parts, path)
        )
        digits.OUT = OUT
        digits.confirm("715", k)
        (OUT / "audit.json").write_text(json.dumps(report, indent=2))
        print(k, peak, delta, flush=True)


if __name__ == "__main__":
    if "--preview" in sys.argv:
        preview()
    else:
        build()
