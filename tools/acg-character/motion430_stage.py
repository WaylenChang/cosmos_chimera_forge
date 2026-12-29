"""Isolated bare-hand variant of 429. Never mutate shared GLB accessors."""

import json
import shutil
import struct
import sys

import numpy as np
import motion429_expand as prev
from motion429_rig import require
from human_deformation import read
import motion430_free
import motion430_fist
import motion430_extra

STAGE = prev.STAGE.with_name("motion430")
OUT = prev.OUT.with_name("motion430")
PORT = 19242
URL = f"http://127.0.0.1:{PORT}"
MANIFEST = STAGE / "430.json"
ENTRY = prev.ENTRY
MODEL = prev.MODEL
release = prev.control.release
room = release.amemori_room
SOURCE = "c44458e8d0528a59d214ee69a5ee3e1bb5473ad7d670db5ba77f525ea9c75c3c"


def encode(doc, data):
    doc["buffers"][0]["byteLength"] = len(data)
    meta = json.dumps(doc, ensure_ascii=False, separators=(",", ":")).encode()
    meta += b" " * (-len(meta) % 4)
    return (
        struct.pack(
            "<5I", 0x46546C67, 2, 28 + len(meta) + len(data), len(meta), 0x4E4F534A
        )
        + meta
        + struct.pack("<2I", len(data), 0x004E4942)
        + data
    )


def append(doc, data, q):
    block = np.ascontiguousarray(q, dtype="<f4")
    size = len(doc["bufferViews"])
    doc["bufferViews"].append(
        dict(buffer=0, byteOffset=len(data), byteLength=block.nbytes)
    )
    data.extend(block.tobytes())
    doc["accessors"].append(
        dict(bufferView=size, componentType=5126, count=len(q), type="VEC4")
    )
    return len(doc["accessors"]) - 1


def continuous(q):
    require(
        np.isfinite(q).all() and np.max(abs(np.linalg.norm(q, axis=1) - 1)) < 1e-5,
        "bad quaternion",
    )
    dots = (q[1:] * q[:-1]).sum(1)
    return q * np.cumprod(np.r_[1, np.where(dots < 0, -1, 1)])[:, None]


def integrate(revision=None):
    raw, doc, arr = read(prev.STAGE / MODEL)
    start = 28 + struct.unpack_from("<I", raw, 12)[0]
    data = raw[start:]
    changes = {}
    groups = {}
    if revision is not None:
        changes, groups = revision(doc, arr)
    for kind, fn, count in (
        []
        if revision is not None
        else [
            ("free", motion430_free.solve, 51),
            ("fist", motion430_fist.solve, 5),
            ("expansion", motion430_extra.solve, 37),
        ]
    ):
        solved = fn(doc, arr)
        require(len(solved) == count and changes.keys().isdisjoint(solved), kind)
        changes.update(solved)
        groups.update(dict.fromkeys(solved, kind))
    rows = []
    for clip in doc["animations"]:
        name = clip["name"]
        if name not in changes:
            continue
        targets = changes[name]
        require(
            len(targets)
            == (36 if revision is not None else 30 if groups[name] == "fist" else 34),
            name,
        )
        ids = set()
        for ch in clip["channels"]:
            tar = ch["target"]
            key = doc["nodes"][tar["node"]].get("name")
            if tar["path"] != "rotation" or key not in targets:
                continue
            idx = ch["sampler"]
            require(
                sum(x["sampler"] == idx for x in clip["channels"]) == 1,
                "shared sampler",
            )
            samp = clip["samplers"][idx]
            q = continuous(targets[key])
            require(q.shape == arr(samp["output"]).shape and key not in ids, name + key)
            samp["output"] = append(doc, data, q)
            ids.add(key)
        require(ids == targets.keys(), name)
        rows.append(
            dict(clip=name, group=groups[name], keys=len(q), bones=len(ids), trial=True)
        )
    require(len(rows) == 93, "clip coverage")
    return encode(doc, data), rows


def validate(path, rows):
    raw, d, a = read(prev.STAGE / MODEL)
    new, e, b = read(path)

    def off(x):
        return 28 + struct.unpack_from("<I", x, 12)[0]

    require(
        new[off(new) : off(new) + len(raw) - off(raw)] == raw[off(raw) :],
        "binary drift",
    )
    for field in d.keys() - {"buffers", "bufferViews", "accessors", "animations"}:
        require(d[field] == e[field], field)
    for field in ["bufferViews", "accessors"]:
        require(d[field] == e[field][: len(d[field])], field)
    expected = {r["clip"]: r["bones"] for r in rows}
    for old, c in zip(d["animations"], e["animations"], strict=True):
        n = 0
        for ch in old["channels"]:
            i = ch["sampler"]
            samp = c["samplers"][i]
            src = old["samplers"][i]
            if samp == src:
                continue
            t = ch["target"]
            bone = d["nodes"][t["node"]]["name"]
            require(
                t["path"] == "rotation"
                and bone.startswith(("Left", "Right"))
                and bone[4 if bone.startswith("Left") else 5 :].startswith(
                    ("Hand", "LowerArm", "Thumb", "Index", "Middle", "Ring", "Little")
                    + (("UpperArm",) if expected[c["name"]] == 36 else ())
                ),
                bone,
            )
            require(
                len(b(samp["output"])) == len(a(src["output"]))
                and np.max(abs(np.linalg.norm(b(samp["output"]), axis=1) - 1)) < 1e-5,
                bone,
            )
            samp["output"] = src["output"]
            n += 1
        require(old == c and n == expected.get(c["name"], 0), c["name"])


def build():
    base = json.loads(prev.MANIFEST.read_bytes())
    room.verify(prev.STAGE, False, base, prev.URL, ENTRY)
    require(base["inputs"][MODEL] == SOURCE, "wrong 429")
    glb, rows = integrate()

    def populate(d):
        for k in base["inputs"]:
            if k == MODEL:
                (d / k).write_bytes(glb)
            elif k == "studio.js":
                s = (
                    (prev.STAGE / k)
                    .read_bytes()
                    .replace("429 · 動作候選".encode(), "430 · 空手試作".encode())
                )
                marker = b"const climbStart="
                require(s.count(marker) == 1, "startup")
                starts = [
                    r["clip"][4:]
                    for r in rows
                    if r["group"] != "expansion"
                    and r["clip"][4:] not in ["idle", "walk", "run"]
                ]
                (d / k).write_bytes(
                    s.replace(
                        marker,
                        marker + json.dumps(starts).encode() + b".includes(startup)||",
                    )
                )
            elif k == "verify.cjs":
                (d / k).write_bytes(
                    (prev.STAGE / k).read_bytes().replace(b":19241/", b":19242/")
                )
            else:
                shutil.copyfile(prev.STAGE / k, d / k)
        (d / "stage.json").write_text(json.dumps(dict(port=PORT)))
        meta = dict(
            inputs={k: release.digest(d / k) for k in base["inputs"]}, generated={}
        )
        (d / MANIFEST.name).write_text(json.dumps(meta, indent=2))

    def confirm(d):
        require((d / MODEL).read_bytes() == glb, "existing stage differs")
        validate(d / MODEL, rows)
        room.verify(d, False, json.loads((d / MANIFEST.name).read_bytes()), URL, ENTRY)

    room.stage(STAGE, populate, confirm)
    (OUT / "trial.json").write_text(json.dumps(rows, indent=2))
    print(
        URL + ENTRY,
        len(rows),
        sum(r["keys"] for r in rows),
        release.digest(STAGE / MODEL),
    )


if __name__ == "__main__":
    if "--serve" in sys.argv or "--live" in sys.argv:
        meta = json.loads(MANIFEST.read_bytes())
        room.verify(STAGE, "--live" in sys.argv, meta, URL, ENTRY)
        if "--serve" in sys.argv:
            room.serve(STAGE, meta, ENTRY)
        print("Verified", URL + ENTRY, meta["inputs"][MODEL])
    else:
        build()
