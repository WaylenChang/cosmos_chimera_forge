"""Export a pinned skeleton-only GLB. Compare every retained sampler after reading it back."""

import argparse
import subprocess
import csv
import json
import struct
import tempfile
from hashlib import sha256
from pathlib import Path
import numpy as np
from human_deformation import read
from motion429_hands import BASE
from motion450_replace import NAMES
from motion429_rig import require


def ids(d):
    joints = d["skins"][0]["joints"] if "skins" in d else range(len(d["nodes"]))
    index = {
        d["nodes"][k]["name"]: k for k in joints if d["nodes"][k].get("name") in NAMES
    }
    require(set(index) == set(NAMES) and len(index) == 53, "joint map")
    return index


def skeleton(doc):
    index = ids(doc)
    slot = {index[name]: i for i, name in enumerate(NAMES)}
    nodes = []
    for name, i in zip(NAMES, range(53)):
        node = doc["nodes"][index[name]]
        bind = {
            k: v
            for k, v in node.items()
            if k in ("name", "translation", "rotation", "scale")
        }
        require("matrix" not in node, "TRS only")
        children = [slot[k] for k in node.get("children", []) if k in slot]
        if children:
            bind["children"] = children
        nodes.append(bind)
    require(
        sorted(c for n in nodes for c in n.get("children", [])) == list(range(1, 53))
        and nodes[0]["name"] == "Root",
        "single root",
    )
    return nodes, slot


def channels(c, slot):
    items = {}
    for channel in c["channels"]:
        node = channel["target"]["node"]
        if node not in slot:
            continue
        key = slot[node], channel["target"]["path"]
        require(key not in items, "duplicate")
        sam = c["samplers"][channel["sampler"]]
        require(sam.get("interpolation", "LINEAR") == "LINEAR", "linear interpolation")
        items[key] = sam
    require(
        all((i, "rotation") in items for i in range(53))
        and (1, "translation") in items,
        "core channels",
    )
    return items


def build(doc, array):
    nodes, slot = skeleton(doc)
    accessors = []
    views = []
    buf = bytearray()
    cache = {}
    animations = []

    def pack(idx):
        value = array(idx)
        spec = doc["accessors"][idx]
        require(
            value.dtype == np.dtype("<f4") and np.isfinite(value).all(), "float data"
        )
        raw = value.tobytes()
        key = spec["type"], raw
        if key not in cache:
            j = len(accessors)
            acc = dict(
                bufferView=j, count=len(value), componentType=5126, type=spec["type"]
            )
            if spec["type"] == "SCALAR":
                require(
                    np.all(np.diff(value.ravel()) > 0) and float(value.min()) == 0,
                    "time",
                )
                acc.update(min=[float(value.min())], max=[float(value.max())])
            views.append(dict(buffer=0, byteOffset=len(buf), byteLength=len(raw)))
            accessors.append(acc)
            cache[key] = j
            buf.extend(raw)
        return cache[key]

    for c in doc["animations"]:
        ch = []
        samples = []
        for (i, path), s in channels(c, slot).items():
            ch.append(dict(sampler=len(samples), target=dict(node=i, path=path)))
            samples.append(
                dict(
                    input=pack(s["input"]),
                    output=pack(s["output"]),
                    interpolation="LINEAR",
                )
            )
        animations.append(dict(name=c["name"], samplers=samples, channels=ch))
    result = dict(
        asset=dict(version="2.0", generator="AGC 428 skeletal motion review"),
        scene=0,
        scenes=[dict(nodes=[0])],
        nodes=nodes,
        animations=animations,
        accessors=accessors,
        bufferViews=views,
        buffers=[dict(byteLength=len(buf))],
    )
    head = json.dumps(result, allow_nan=False, separators=(",", ":")).encode()
    head += b" " * (-len(head) % 4)
    return (
        struct.pack(
            "<4sIII4s", b"glTF", 2, 28 + len(head) + len(buf), len(head), b"JSON"
        )
        + head
        + struct.pack("<I4s", len(buf), b"BIN\0")
        + buf
    )


def audit(doc, array, path, *, count=213):
    raw, d, a = read(path)
    expected, left = skeleton(doc)
    nodes, right = skeleton(d)
    require(expected == nodes == d["nodes"], "bind mismatch")
    require(len(doc["animations"]) == len(d["animations"]) == count, "catalog")
    used = set()
    rows = []
    for prev, c in zip(doc["animations"], d["animations"], strict=True):
        name = c["name"]
        require(name == prev["name"], "clip ID")
        src, dst = channels(prev, left), channels(c, right)
        require(set(src) == set(dst), "channel map")
        n = set()
        end = set()
        for key, s in dst.items():
            for role in ("input", "output"):
                used.add(s[role])
                require(
                    np.array_equal(array(src[key][role]), a(s[role])), name + " sampler"
                )
            grid = a(s["input"]).ravel()
            out = a(s["output"])
            n.add(len(grid))
            end.add(float(grid[-1]))
            require(len(grid) == len(out), "time and output counts")
            if key[1] == "rotation":
                require(
                    np.max(abs(np.linalg.norm(out, axis=1) - 1)) < 0.0001, "quaternions"
                )
        require(len(end) == 1, name + " duration mismatch")
        rows.append(
            dict(
                clip=name,
                channels=len(dst),
                duration_s=end.pop(),
                min_keys=min(n),
                max_keys=max(n),
            )
        )
    require(
        len({r["clip"] for r in rows}) == count
        and used == set(range(len(d["accessors"])))
        and len(used) == len(d["bufferViews"]),
        "unreferenced data",
    )
    return rows, dict(
        clips=len(rows),
        nodes=len(nodes),
        tracks=sum(r["channels"] for r in rows),
        bytes=len(raw),
        sha256=sha256(raw).hexdigest(),
        accessors=len(used),
    )


def main(tag, test):
    root = BASE / "astraArt18/fitting" / ("motion" + tag)
    model = "amemori_sumiha.glb"
    raw, doc, a = read(root / model)
    pin = sha256(raw).hexdigest()
    require(
        json.loads((root / (tag + ".json")).read_bytes())["inputs"][model] == pin,
        "unverified inputs",
    )
    out = BASE / "motion630"
    out.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out) as td:
        glb = Path(td) / "Amemori-428-motions.glb"
        glb.write_bytes(build(doc, a))
        rows, stats = audit(doc, a, glb)
        stats.update(stage=tag, source=pin)
        print(stats, flush=True)
        smoke = json.loads(
            subprocess.check_output(
                ["node", str(Path(__file__).with_name("motion630_play.cjs")), str(glb)]
            )
        )
        require(smoke["sha256"] == stats["sha256"], "loader mismatch")
        print(smoke, flush=True)
        stats["playback"] = smoke
        if test:
            return
        with (BASE / ("motion" + tag) / "agreement.csv").open() as f:
            agreement = {r["clip"]: r for r in csv.DictReader(f)}
        require(set(agreement) == {r["clip"] for r in rows}, "missing reviewed trial")
        for r in rows:
            match = agreement[r["clip"]]
            r.update(
                study=match["study"],
                batch=match["batch"],
                sampled_views=match["samples"],
                checked_steps=match["steps"],
            )
        with (Path(td) / "clips.csv").open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=rows[0])
            writer.writeheader()
            writer.writerows(rows)
        (Path(td) / "manifest.json").write_text(json.dumps(stats, indent=2))
        dest = out / tag
        require(not dest.exists(), "preserve existing output")
        Path(td).rename(dest)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("tag", type=int)
    p.add_argument("--test", action="store_true")
    args = p.parse_args()
    main(str(args.tag), args.test)
