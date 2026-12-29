"""Bake Amemori surface artwork onto the pinned 324F fitting copy."""

import argparse
from hashlib import sha256
import os
from pathlib import Path
import subprocess
import tempfile
from time import time_ns
from urllib.request import urlopen
from collections import Counter
from copy import deepcopy
from io import BytesIO
import json
from math import cos, sin, pi, tau
import shutil
import struct

import numpy as np
from PIL import Image, ImageDraw

import amemori324 as release

SOURCE = release.DEST
OUT = SOURCE.parent / "paint326"
PORT = 19134
MODEL = "amemori_sumiha.glb"
REMOVE = {
    "Bracelet silk",
    "Watch thread",
    "Cuff seam",
    "Sewn patch",
    "Rank stripe",
    "Shoulder facing",
    "Paw print",
    "Crest arch",
    "Tail",
    "Obi stripe",
    "Banner trim",
    "Thread",
    "Footer",
    "Embroidered crest",
    "Sock quatrefoil",
    "Brocade",
    "Gold thread",
    "Time glyph",
    "Time pad",
    "Dapple",
    "Toe bean",
    "Paw pad",
    "Spot",
    "Seam",
    "Silk gleam",
    "Ink separation",
    "Fiber light",
    "Ribbon of light",
    "Cheek dash",
    "Nose light",
}


def read(path):
    with path.open("rb") as f:
        magic, version, size, n, tag = struct.unpack("<4s4I", f.read(20))
        assert magic == b"glTF" and version == 2 and size == path.stat().st_size
        g = json.loads(f.read(n))
        length, tag = struct.unpack("<I4s", f.read(8))
        assert tag == b"BIN\0"
        return g, bytearray(f.read(length))


def write(path, g, data):
    g["buffers"][0]["byteLength"] = len(data)
    meta = json.dumps(g, separators=(",", ":")).encode()
    meta += b" " * (-len(meta) % 4)
    with path.open("wb") as f:
        f.write(
            struct.pack(
                "<4s4I", b"glTF", 2, 28 + len(meta) + len(data), len(meta), 0x4E4F534A
            )
        )
        f.write(meta)
        f.write(struct.pack("<I4s", len(data), b"BIN\0"))
        f.write(data)


def grid(n, w, h):
    assert n == 2 * w * h
    i = np.arange(n) % (w * h)
    return np.column_stack((i % w / (w - 1), (i // w) / (h - 1)))


def polar(u, v):
    r = 0.24 + 0.25 * v
    return 0.5 + r * np.sin(tau * u), 0.5 - r * np.cos(tau * u)


def rings(n, w):
    assert n % w == 0
    i = np.arange(n)
    return np.column_stack(polar(i % w / w, (i // w) / (n // w - 1)))


class Print:
    def __init__(self, color, size=512):
        self.size = size
        self.im = Image.new("RGB", (2 * size, 2 * size), color)
        self.draw = ImageDraw.Draw(self.im)

    def poly(self, color, points):
        self.draw.polygon(
            [
                (round(x * (2 * self.size - 1)), round(y * (2 * self.size - 1)))
                for x, y in points
            ],
            color,
        )

    def shape(self, color, fn, count=80):
        t = np.linspace(0, 1, count)
        self.poly(color, [fn(u, v) for v in (0, 1) for u in (t if v == 0 else t[::-1])])

    def oval(self, color, x, y, w, h, a=0, project=lambda x, y: (x, y)):
        self.poly(
            color,
            [
                project(
                    x + w * cos(t) * cos(a) - h * sin(t) * sin(a),
                    y + w * cos(t) * sin(a) + h * sin(t) * cos(a),
                )
                for t in np.linspace(0, tau, 65)
            ],
        )

    def png(self):
        out = BytesIO()
        self.im.resize((self.size, self.size), Image.Resampling.LANCZOS).save(
            out, "PNG"
        )
        return out.getvalue()


def sleeve(p, red, blue, gold):
    # Inverse pattern coordinates from amemori_sumiha/sculpt.py robe and printAt.
    for k in range(2):
        p.shape(red, lambda u, v: (0.01 + 0.106 * k + 0.077 * u + 0.045 * v, 0.411 * v))
    p.shape(
        blue,
        lambda u, v: (
            0.242 + 0.091 * u + 0.047 * v,
            (0.97 * v) * (0.98 - 0.29 * u - 0.10 * v),
        ),
    )

    def at(x, y):
        u = 0.68 + x / 193
        return u, (y - 354) / (181 + 172 * u)

    for j in (-1, 0, 1):
        p.oval(red, j * 22, 457 + max(0, -j) * 18, 8.3, 20 - 0.9 * abs(j), 0.28 * j, at)
    p.shape(
        red,
        lambda u, v: at((35 + 8 * v) * cos(pi * u), 552 - (61 + 11 * v) * sin(pi * u)),
    )
    p.shape(
        red,
        lambda u, v: at(
            34 - 66 * u * (1 - v), 564 + 82 * v + 19 * sin(pi * u) * (1 - v)
        ),
    )
    for x, y in [(0, 519), (17, 550), (-17, 552)]:
        p.oval(gold, x, y, 10.1, 12, 0, at)


def paw(p, at, gold, cream, pack=False):
    for j in (-1.5, -0.5, 0.5, 1.5):
        p.oval(gold, j * 16, 8 * j * j - 23, 5.3, 7.6, j * 0.36, at)
    for j in (-1, 1):
        p.oval(cream, j * 10, 20, 18 if pack else 20, 14 if pack else 16, -0.43 * j, at)
    p.oval(cream, 0, 10, 18 if pack else 21, 18 if pack else 20, 0, at)
    for x, y in [(0, 6), (13, 21), (-13, 21)]:
        p.oval(gold, x, y, 8 if pack else 9, 8 if pack else 10, 0, at)


def banner(p, gold, cream, red, honey):
    for x in (0, 0.954):
        p.shape(gold, lambda u, v: (x + 0.046 * u, v))
        p.shape(honey, lambda u, v: (x * 0.81 + 0.083 + 0.014 * u, 0.955 * v))
    p.shape(red, lambda u, v: (u, 0.94 + 0.06 * v))
    p.shape(honey, lambda u, v: (0.09 + 0.774 * u, 0.899 + 0.012 * v))

    def at(x, y):
        u = (68 + x) / 124
        return u, (100 + y) / (132 + 54 * u - 10 * u * u)

    paw(p, at, gold, cream)


def bake():
    g, data = read(SOURCE / MODEL)
    meshes = g["meshes"]

    def attr(idx):
        a = g["accessors"][idx]
        b = g["bufferViews"][a["bufferView"]]
        return (
            np.frombuffer(
                data,
                "<f",
                a["count"] * 3,
                b.get("byteOffset", 0) + a.get("byteOffset", 0),
            )
            .reshape(-1, 3)
            .copy()
            * 1000
        )

    def append(blob):
        views = g["bufferViews"]
        views.append(dict(buffer=0, byteOffset=len(data), byteLength=len(blob)))
        data.extend(blob)
        data.extend(bytes(-len(data) % 4))
        return len(views) - 1

    def rgb(m):
        v = np.array(m["pbrMetallicRoughness"].get("baseColorFactor", [1, 1, 1])[:3])
        return tuple(
            np.rint(
                255
                * np.where(v <= 0.0031308, 12.92 * v, 1.055 * v ** (1 / 2.4) - 0.055)
            )
            .astype(int)
            .tolist()
        )

    palettes = [
        {m["name"]: rgb(m) for m in group}
        for group in (g["materials"][:31], g["materials"][31:48])
    ]
    g["samplers"] = [dict(wrapS=33071, wrapT=33071)]
    images, materials, coords = {}, {}, {}
    painted = Counter()

    def position(m):
        return attr(m["primitives"][0]["attributes"]["POSITION"])

    # Match the five broad hair glints to their own source locks.
    locks = [m for m in meshes if m.get("name", "").startswith("Silk lock")]
    glints = {}
    for m in meshes:
        if not m.get("name", "").startswith("Ribbon of light"):
            continue
        mid = position(m).mean(0)

        def nearest(lock):
            spine = position(lock)[::20]
            return np.linalg.norm(spine - mid, axis=1)

        owner = min(locks, key=lambda lock: nearest(lock).min())
        dist = nearest(owner)
        assert owner["name"] not in glints
        glints[owner["name"]] = dist.argmin() / (len(dist) - 1)

    for i, m in enumerate(meshes):
        name = m.get("name", "")
        part, _, suffix = name.partition(".")
        j = int(suffix or 0)
        if (
            part
            not in {
                "Draped silk",
                "Front banner",
                "Obi",
                "Knee high",
                "Ribbon binding",
                "Lantern",
                "Fringe",
                "Indigo patch",
                "Fold over",
                "Watch LCD",
                "Silk lock",
                "Bracelet",
                "Tongue insert",
            }
            and i != 1177
        ):
            continue
        (prim,) = m["primitives"]
        mat = g["materials"][prim["material"]]
        colors = palettes[31 <= prim["material"] < 48]
        red, blue, gold, cream, honey = [
            colors[k]
            for k in ("Vermilion", "Indigo", "Yamabuki", "Cream silk", "Honey")
        ]
        x, y, z = position(m).T
        n = len(x)
        if part == "Silk lock" and mat["name"] == "Persimmon":
            continue
        p = Print(
            rgb(mat),
            1024 if part in ("Draped silk", "Front banner", "Silk lock") else 512,
        )
        if part == "Draped silk":
            uv = grid(n, 57, 41)
            sleeve(p, red, blue, gold)
        elif part == "Front banner":
            uv = grid(n, 27, 27)
            banner(p, gold, cream, red, honey)
        elif part == "Obi":
            assert n == 1440
            rows = np.arange(n) // 48
            v = np.minimum(rows, 29 - rows) / 14
            uv = np.column_stack((np.full(n, 0.5), v))
            # Map the artist's band heights to the fitted outer rings.
            for a, b, c in [
                (492, 522, red),
                (523, 539, colors["Chestnut"]),
                (556, 577, red),
            ]:
                lo, hi = (
                    np.interp(
                        [a, b], [476, 481, 507, 545, 573, 577], [0, 2, 6, 10, 13, 14]
                    )
                    / 14
                )
                p.shape(c, lambda u, v: (u, lo + (hi - lo) * v))
        elif part == "Ribbon binding":
            uv = grid(n, 19, 15)
            p.shape(
                cream if j in (1, 2) else red, lambda u, v: (0.055 + 0.89 * u, 0.92 * v)
            )
            if j == 3:
                p.shape(gold, lambda u, v: (u, 0.67 + 0.1 * v + 0.14 * u))
        elif part == "Knee high":
            assert n == 1768
            uv = np.tile(rings(n // 2, 52), (2, 1))
            for k in range(4):
                p.oval(
                    colors["Persimmon"],
                    (-1 if j == 0 else 1) * 0.055 + 0.035 * cos(k * pi / 2),
                    0.31 + 0.038 * sin(k * pi / 2),
                    0.028,
                    0.036,
                    0,
                    polar,
                )
        elif part == "Fringe":
            uv = rings(n, 60)
            for k in (-1, 0, 1):
                p.shape(
                    honey if rgb(mat) == gold else gold,
                    lambda u, v: polar(
                        0.097 * k + (v - 0.5) * 0.017 * sin(pi * u), 0.1 + 0.8 * u
                    ),
                )
        elif part == "Lantern":
            uv = rings(n, 28)
            for k in range(9):
                p.oval(
                    gold,
                    0.25 - (-1 if j == 0 else 1) * k / 9,
                    0.5 + 0.125 * (-1) ** k,
                    0.053,
                    0.1,
                    0,
                    polar,
                )
            p.shape(gold, lambda u, v: polar(u, 0.14 * v))
        elif part == "Silk lock":
            uv = rings(n, 20)
            p.shape(
                colors["Aubergine"],
                lambda u, v: polar(-0.18 + 0.014 * (v - 0.5) * sin(pi * u), u),
            )
            p.shape(
                colors["Mauve"],
                lambda u, v: polar(
                    0.095 + 0.017 * (v - 0.5) * sin(pi * u), 0.125 + 0.625 * u
                ),
            )
            if name in glints:
                p.shape(
                    colors["Orchid"],
                    lambda u, v: polar(
                        0.19 * u - 0.095,
                        glints[name]
                        + 0.022 * (v - 0.45)
                        + 0.029 * cos((u - 0.5) * pi)
                        + 0.009 * cos(4 * pi * u),
                    ),
                )
        elif part == "Bracelet":
            assert n == 832
            uv = np.tile(rings(n // 2, 32), (2, 1))
            p.shape(red, lambda u, v: polar(u, 0.32 + 0.4 * v), 160)
            p.shape(gold, lambda u, v: polar(0.71 + 0.14 * u, 0.495 + 0.035 * v))
        elif part in ("Indigo patch", "Fold over", "Watch LCD", "Tongue insert"):
            uv = np.column_stack(((x - x.min()) / np.ptp(x), (y.max() - y) / np.ptp(y)))
            if part == "Tongue insert":
                for side in (-1, 1):
                    p.shape(
                        colors["Oxblood"],
                        lambda u, v: (
                            0.5 + side * (0.47 - 0.06 * u + 0.055 * (v - 0.5)),
                            0.26 + 0.55 * u,
                        ),
                    )
            elif part == "Indigo patch":
                for side in (-1, 1):
                    p.shape(
                        colors["Patina"],
                        lambda u, v: (
                            0.5 + side * (0.435 + 0.018 * (v - 0.5)),
                            0.08 + 0.84 * u,
                        ),
                    )
                    p.shape(
                        colors["Patina"],
                        lambda u, v: (
                            0.065 + 0.87 * u,
                            0.5 + side * (0.416 + 0.018 * (v - 0.5)),
                        ),
                    )
                paw(
                    p,
                    lambda a, b: (0.5 + 0.9 * a / 101, 0.5 + (0.9 * b - 10) / 101),
                    gold,
                    cream,
                    True,
                )
            elif part == "Fold over":
                for side in (-1, 1):
                    for k in range(7):
                        p.shape(
                            honey,
                            lambda u, v: (
                                0.5 + side * (74 + 2 * k + u + 1.5 * v) / 225,
                                (56 + 2 * k + 2 * u) / 88,
                            ),
                        )
            else:
                for k in range(4):
                    p.oval(
                        colors["Silk white"],
                        0.5 + (k - 1.5) * 0.16,
                        0.35 + 0.1 * abs(k - 1.5),
                        0.064,
                        0.085,
                    )
                p.oval(colors["Silk white"], 0.5, 0.61, 0.18, 0.09)
        else:
            # The back of the head and other body parts occupy blank texels.
            uv = np.column_stack((0.5 + x / 160, (1550 - y) / 130))
            uv[z < 40, 1] = 0
            uv = np.clip(uv, 0, 1)
            for dash in meshes[6:14]:
                assert dash["name"].startswith("Cheek dash")
                a, b = position(dash)[[0, -1], :2]
                p.shape(
                    colors["Rouge"],
                    lambda u, v: (
                        0.5
                        + (a[0] + u * (b[0] - a[0]) + 2 * (v - 0.5) * sin(pi * u))
                        / 160,
                        (1550 - a[1] - u * (b[1] - a[1])) / 130,
                    ),
                )
            p.oval(colors["Silk white"], 0.49375, 0.5, 0.01, 0.016)
            part = "Fitting surface"
        assert uv.shape == (n, 2) and np.isfinite(uv).all()
        blob = uv.astype("<f").tobytes()
        if blob not in coords:
            coords[blob] = len(g["accessors"])
            g["accessors"].append(
                dict(bufferView=append(blob), componentType=5126, count=n, type="VEC2")
            )
        prim["attributes"]["TEXCOORD_0"] = coords[blob]
        png = p.png()
        if png not in images:
            images[png] = len(g["textures"])
            g["textures"].append(dict(source=len(g["images"]), sampler=0))
            g["images"].append(
                dict(bufferView=append(png), mimeType="image/png", name=name or part)
            )
        key = (prim["material"], images[png])
        if key not in materials:
            materials[key] = len(g["materials"])
            dye = deepcopy(mat)
            dye["pbrMetallicRoughness"].update(
                baseColorFactor=[1, 1, 1, 1], baseColorTexture={"index": images[png]}
            )
            g["materials"].append(dye)
        prim["material"] = materials[key]
        painted[part] += 1

    removed = Counter()
    remap = {}
    kept = []
    for i, m in enumerate(meshes):
        part = m.get("name", "").split(".")[0]
        if part in REMOVE:
            removed[part] += 1
        else:
            remap[i] = len(kept)
            kept.append(m)
    assert set(removed) == REMOVE and painted["Draped silk"] == 8
    g["meshes"] = kept
    # Preserve animation node indices and both wardrobe references.
    gone = set()
    for i, node in enumerate(g["nodes"]):
        if "mesh" in node and node["mesh"] not in remap:
            gone.add(i)
            g["nodes"][i] = {}
            continue
        if "mesh" in node:
            node["mesh"] = remap[node["mesh"]]
        e = node.get("extras", {})
        if "wardrobeMeshes" in e:
            e["wardrobeMeshes"] = [remap[k] for k in e["wardrobeMeshes"]]
    for node in g["nodes"]:
        if "children" in node:
            node["children"] = [k for k in node["children"] if k not in gone]
    for scene in g["scenes"]:
        scene["nodes"] = [k for k in scene["nodes"] if k not in gone]
    assert all(
        c["target"]["node"] not in gone
        for anim in g["animations"]
        for c in anim["channels"]
    )
    data = compact(g, data)
    write(OUT / MODEL, g, data)
    audit = dict(
        removed=removed,
        painted=painted,
        images=len(images),
        nodes=len(gone),
        retained=Counter(m.get("name", "body").split(".")[0] for m in kept),
    )
    (OUT / "audit.json").write_text(json.dumps(audit, indent=2))


def compact(g, data):
    # Repack only referenced accessors and binary views, preserving joint and node IDs.
    def reindex(table, refs):
        old = g[table]
        used = sorted({obj[k] for obj, k in refs})
        ids = {i: j for j, i in enumerate(used)}
        for obj, k in refs:
            obj[k] = ids[obj[k]]
        g[table] = [old[i] for i in used]

    refs = [(skin, "inverseBindMatrices") for skin in g["skins"]]
    for mesh in g["meshes"]:
        for prim in mesh["primitives"]:
            refs.append((prim, "indices"))
            for attrs in [prim["attributes"], *prim.get("targets", [])]:
                refs.extend((attrs, key) for key in attrs)
    for anim in g["animations"]:
        for sampler in anim["samplers"]:
            refs.extend([(sampler, "input"), (sampler, "output")])
    reindex("accessors", refs)
    reindex(
        "bufferViews", [(item, "bufferView") for item in g["accessors"] + g["images"]]
    )
    packed = bytearray()
    for view in g["bufferViews"]:
        start = view.get("byteOffset", 0)
        view["byteOffset"] = len(packed)
        packed.extend(data[start : start + view["byteLength"]])
        packed.extend(bytes(-len(packed) % 4))
    return packed


def verify():
    release.verify()
    before, raw = read(SOURCE / MODEL)
    after, baked = read(OUT / MODEL)

    def content(g, data, idx):
        a = g["accessors"][idx]
        view = g["bufferViews"][a["bufferView"]]
        start = view.get("byteOffset", 0)
        return memoryview(data)[start : start + view["byteLength"]]

    def same(a, b):
        assert content(before, raw, a) == content(after, baked, b)

    def compare(a, b):
        for k in a:
            same(a[k], b[k])

    original = [
        m for m in before["meshes"] if m.get("name", "").split(".")[0] not in REMOVE
    ]
    for m, t in zip(original, after["meshes"], strict=True):
        assert m.get("name") == t.get("name")
        for p, q in zip(m["primitives"], t["primitives"], strict=True):
            same(p["indices"], q["indices"])
            compare(p["attributes"], q["attributes"])
            for a, b in zip(p.get("targets", []), q.get("targets", []), strict=True):
                compare(a, b)
            if "TEXCOORD_0" in q["attributes"]:
                assert (
                    after["accessors"][q["attributes"]["TEXCOORD_0"]]["count"]
                    == after["accessors"][q["attributes"]["POSITION"]]["count"]
                )
    for a, b in zip(before["animations"], after["animations"], strict=True):
        assert a["channels"] == b["channels"]
        for x, y in zip(a["samplers"], b["samplers"], strict=True):
            same(x["input"], y["input"])
            same(x["output"], y["output"])
    for a, b in zip(before["skins"], after["skins"], strict=True):
        assert a["joints"] == b["joints"]
        same(a["inverseBindMatrices"], b["inverseBindMatrices"])
    for a, b in zip(before["nodes"], after["nodes"], strict=True):
        if "mesh" in b:
            for src, dst in zip(
                a.get("extras", {}).get("wardrobeMeshes", []),
                b.get("extras", {}).get("wardrobeMeshes", []),
                strict=True,
            ):
                assert before["meshes"][src].get("name") == after["meshes"][dst].get(
                    "name"
                )
    print(
        len(original),
        "retained meshes,",
        len(after["animations"]),
        "clips,",
        len(before["meshes"]) - len(original),
        "removed meshes",
    )
    print(f"Binary payload bytes {len(raw)} -> {len(baked)}")


def build():
    release.verify()
    OUT.mkdir()
    for name in release.MANIFEST["inputs"]:
        if name not in (MODEL, "verify.cjs", "studio.js"):
            shutil.copyfile(SOURCE / name, OUT / name)
    (OUT / "stage.json").write_text(json.dumps(dict(port=PORT)))
    runner = (SOURCE / "verify.cjs").read_text(encoding="utf8")
    (OUT / "verify.cjs").write_text(
        runner.replace(":19133/", f":{PORT}/"), encoding="utf8"
    )
    s = (SOURCE / "studio.js").read_text(encoding="utf8")
    s = s[: s.index("  const prints=[];")] + s[s.index("  const pair=silk.map") :]
    s = (
        s[: s.index("   for(const q of pieces)if(/^(Shoulder facing|Rank stripe)")]
        + s[s.index("   for(const q of silk){\n    torso73.fit") :]
    )
    s = s.replace("   for(const print of prints)print();", "")
    s = s.replace("base==='Brocade',j===3", "base==='Ribbon binding',j===3")
    s = s.replace(
        "   ...[6,7,8].map(k=>find('Silk gleam.'+String(k+3*j).padStart(3,'0')))", ""
    )
    s = s.replace("Release 324F", "324F · \u5370\u82b1 326")
    (OUT / "studio.js").write_text(s, encoding="utf8", newline="\n")
    bake()


# Pin the captured pair independently of the current room and builder.
PINS = {
    MODEL: "5867ebc7e16596991ba967f8510413f2dd4940fb8a4c0e0f379be0fa6a5cefe1",
    "studio.js": "87cdb413b90fd30534ae5e59bf8baa157a3e25bd4731d16f690bed875b8fa784",
    "verify.cjs": "46690b0c0e55c38d226372f1f78768ab18b78e9a35c1a2dbd6373eb5ad1292dd",
    "audit.json": "abc564201890cba461de87023773ad07a652ec26d833e759f4565a2a6facb477",
}
URL = f"http://127.0.0.1:{PORT}"


def check(live=False):
    release.require(
        json.loads((OUT / "stage.json").read_bytes()) == {"port": PORT},
        "Wrong room port",
    )
    for name, expected in (release.MANIFEST["inputs"] | PINS).items():
        path = OUT / name
        digest = release.digest(path)
        if name in {"verify.cjs", "audit.json"}:
            digest = sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
        release.require(digest == expected, f"Paint 326 drift in {name}")
        if live and (
            name.endswith((".bin", ".glb")) or name in {"studio.js", "original.json"}
        ):
            endpoint = name.replace(".glb", "-astra_fit.glb")
            with urlopen(URL + "/" + endpoint, timeout=30) as reply:
                release.require(
                    sha256(reply.read()).hexdigest() == expected,
                    f"Served drift in {endpoint}",
                )
    if live:
        with urlopen(URL + "/", timeout=15) as reply:
            release.require(reply.url == URL + release.ENTRY, "Wrong room redirect")
    verify()
    audit = json.loads((OUT / "audit.json").read_bytes())
    print(
        f"{len(audit['removed'])} categories, {audit['nodes']} nodes, {audit['images']} new images"
    )
    print("Paint 326 source verified.")
    if live:
        print(URL + "/")


def reproduce(stage):
    global OUT
    target = OUT
    if stage and target.exists():
        check()
        return
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        try:
            OUT = Path(tmp) / target.name
            build()
            check()
            if stage:
                OUT.rename(target)
        finally:
            OUT = target


def capture():
    # Use the verified runner's CDP setup and cleanup without its old cloth probe.
    runner = (OUT / "verify.cjs").read_text(encoding="utf8")
    start = runner.index(" const result=await ev(")
    end = runner.index(" }\n }finally", start)
    probe = Path(__file__).with_name("paint326_capture.js").read_text(encoding="utf8")
    program = runner[:start] + probe + "\nawait reviewPaint326();\n" + runner[end:]
    env = {k: v for k, v in os.environ.items() if k not in {"BASE155", "DENSE"}}
    env.setdefault("ROOM_CDP_PORT", "19383")
    env["OUT"] = "review" + str(time_ns())
    print(OUT / env["OUT"], flush=True)
    subprocess.run(
        ["node", "-", "detail"],
        input=program,
        encoding="utf8",
        env=env,
        cwd=OUT,
        check=True,
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O to enable structural checks")
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    for mode in ("verify", "stage", "rebuild", "live", "serve", "capture"):
        modes.add_argument("--" + mode, action="store_true")
    args = parser.parse_args()
    if args.stage or args.rebuild:
        reproduce(args.stage)
    else:
        check(args.live or args.capture)
        if args.serve:
            release.DEST = OUT
            release.serve()
        elif args.capture:
            capture()
