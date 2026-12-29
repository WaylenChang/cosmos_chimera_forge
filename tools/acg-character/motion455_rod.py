"""Native right-hand T3 rod, spool crank, float and the project's marbling koi."""

from functools import lru_cache
from io import BytesIO
from hashlib import sha256
import json
import struct
from zipfile import ZipFile
from PIL import Image
import numpy as np
from motion429_hands import BASE, read, check, rig
from motion430_fist import hand_pose
from motion431_legs import rotate

ZIP = BASE / "astraArt18/fitting/motion418/procedural_tryon_qa_fixed_all.zip"
MEMBER = "field_tools_glb_40_verified/tryon_tool_fishingrod_t3.glb"
PIN = "d702ed4e8500e68c64bc0ad359a1cdd832918f5c39c98320d4bf96d972351bf8"
FISH = BASE / "release-room/routes/media/fish.glb"
FISH_PIN = "ff7c3d9280f7c5f038f30dc7eb5160cd6bc91d7848e45dd0f63d66b07bcd1581"
CRANK = np.array([0.026, 0.0649, 0.0749])
FLOAT = np.array([0, 0.933, 0.4193])
SPOOL = np.array([0, 0.0898, 0.0749])
WATER = -0.055
TARGET = np.array([-0.25, WATER, 3.4])
HEIGHT = {"Left": -0.095, "Right": -0.009}


def fish():
    raw, doc, a = read(FISH)
    check(sha256(raw).hexdigest() == FISH_PIN, "Koi changed")
    offset = 28 + struct.unpack_from("<I", raw, 12)[0]
    images = []
    for image in doc["images"]:
        view = doc["bufferViews"][image["bufferView"]]
        start = offset + view.get("byteOffset", 0)
        images.append(
            np.asarray(
                Image.open(BytesIO(raw[start : start + view["byteLength"]])).convert(
                    "RGB"
                )
            )
            / 255.0
        )
    x = []
    c = []
    f = []
    for mesh in doc["meshes"][:12]:
        p = mesh["primitives"][0]
        vertices = a(p["attributes"]["POSITION"])
        base = doc["materials"][p["material"]]["pbrMetallicRoughness"]
        color = np.tile(base["baseColorFactor"][:3], (len(vertices), 1))
        if "baseColorTexture" in base:
            image = images[doc["textures"][base["baseColorTexture"]["index"]]["source"]]
            acc = doc["accessors"][p["attributes"]["TEXCOORD_0"]]
            uvview = doc["bufferViews"][acc["bufferView"]]
            check(
                acc["componentType"] == 5126 and uvview.get("byteStride", 8) == 8,
                "UV layout",
            )
            uv = (
                np.frombuffer(
                    raw,
                    "<f4",
                    acc["count"] * 2,
                    offset + uvview.get("byteOffset", 0) + acc.get("byteOffset", 0),
                ).reshape(-1, 2)
                % 1
            )
            i, j = (uv * [image.shape[1], image.shape[0]]).astype(int).T
            rgb = image[j, i]
            color *= np.where(
                rgb < 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4
            )
        f.append(a(p["indices"]).astype(int).reshape(-1, 3) + sum(map(len, x)))
        x.append(vertices)
        c.append(color)
    mouth = x[0][x[0][:, 2].argmax()]
    return np.vstack(x) - mouth, np.vstack(c), np.vstack(f)


@lru_cache(maxsize=1)
def source():
    with ZipFile(ZIP) as z:
        raw = z.read(MEMBER)
    check(sha256(raw).hexdigest() == PIN, "Rod changed")
    size = struct.unpack_from("<I", raw, 12)[0]
    g = json.loads(raw[20 : 20 + size])
    p = g["meshes"][0]["primitives"][0]

    def data(k):
        a = g["accessors"][p["attributes"][k]]
        width = {"VEC3": 3, "VEC4": 4}[a["type"]]
        v = g["bufferViews"][a["bufferView"]]
        return (
            np.frombuffer(
                raw,
                dtype="<f4",
                count=a["count"] * width,
                offset=28 + size + v.get("byteOffset", 0) + a.get("byteOffset", 0),
            )
            .reshape(-1, width)
            .astype(float)
        )

    x, c = data("POSITION"), data("COLOR_0")[:, :3]
    check(len(x) == 3468, "Unexpected T3 layout")
    return x, c


@lru_cache(maxsize=1)
def guides():
    # The native fixed line starts at 2796 and the float at 2868.
    x, _ = source()
    return np.vstack(
        [SPOOL] + [x[i : i + 360].mean(0) for i in (852, 1380, 1908, 2436)]
    )


@lru_cache(maxsize=1)
def geometry():
    """Return local XYZ, linear RGB and triangle triples, with independent pivots."""
    x, c = source()

    def part(ids, pivot):
        return x[ids] - pivot, c[ids], np.arange(len(ids)).reshape(-1, 3)

    return dict(
        rod=part(np.r_[0:420, 684:2796], np.zeros(3)),
        crank=part(np.arange(420, 684), CRANK),
        float=part(np.arange(2868, 3468), FLOAT),
        fish=fish(),
    )


def hands(doc, arr):
    _, inv, _ = rig(doc, arr)
    out = {}
    for sign, s in [(1, "Left"), (-1, "Right")]:
        # Finger wrap calibrated against the tapered original handle.
        curl = dict(
            Index=(37, 51, 48),
            Middle=(40, 55, 53),
            Ring=(37, 51, 49),
            Little=(27, 50, 46),
        )
        thumb = ((-6, 25, 8), (17, 22, -9), (14, 1, -7))
        closed = hand_pose(s, inv, curl, thumb)
        free = hand_pose(
            s,
            inv,
            dict(
                Index=(10, 17, 9),
                Middle=(14, 22, 12),
                Ring=(17, 26, 12),
                Little=(23, 31, 16),
            ),
            ((21, 10, 10), (18, 4, 0), (14, 2, -2)),
        )
        out[s] = dict(
            wrist=np.array([0.0366 * sign, HEIGHT[s], -0.066]),
            palm=np.array([[0, sign, 0], [0, 0, 1], [sign, 0, 0]], float),
            closed=closed,
            free=free,
        )
    return out


def tackle(k, origin, rotation):
    """World line starts at the spool and visits all four actual guide rings."""
    from scipy.interpolate import PchipInterpolator

    t = np.arange(len(origin), dtype=float)

    def ease(a, b):
        r = np.clip((t - a) / (b - a), 0, 1)
        return r * r * (3 - 2 * r)

    pos = origin[:, None, :] + guides() @ rotation.transpose(0, 2, 1)
    tip = pos[:, -1]
    float_pos = np.tile(TARGET, (len(t), 1))
    fish_visible = np.zeros(len(t), bool)
    turn = t * 0
    if k == "chr_fish_cast":
        # A short leader travels with the tip before the timed line release.
        trail = PchipInterpolator(
            [0, 6, 11, 14, 16, 29],
            [
                [0.04, -0.53, -0.07],
                [0.04, -0.49, 0.22],
                [-0.04, -0.51, 0.10],
                [-0.02, -0.27, -0.47],
                [0, -0.11, -0.48],
                [0, -0.11, -0.48],
            ],
            axis=0,
        )(t)
        float_pos = tip + trail
        u = np.clip((t - 16) / 13, 0, 1)
        float_pos[16:] = float_pos[16] + u[16:, None] * (TARGET - float_pos[16])
        float_pos[:, 1] += 0.5 * 9.81 * (13 / 30) ** 2 * u * (1 - u)
    elif k == "chr_fish_wait":
        float_pos[:, 1] += 0.011 * np.sin(4 * np.pi * t / (len(t) - 1))
    elif k == "chr_fish_reel":
        float_pos[:, 2] -= 0.71 * ease(4, 34)
        float_pos[:, 0] += 0.065 * np.sin(4 * np.pi * ease(2, 34))
        turn = -4 * np.pi * ease(12, 34)
    elif k == "chr_fish_catch":
        float_pos[:, 2] -= 0.71
        lift = ease(6, 38)
        float_pos += (tip - float_pos) * lift[:, None]
        float_pos[:, 1] -= 1.02 * lift
        float_pos[:, 0] += (
            0.065 * np.sin((t - 25) * 0.28) * ease(21, 34) * (1 - ease(47, 68))
        )
        turn = -6 * np.pi * ease(0, 33)
        fish_visible = float_pos[:, 1] > 0.185
    u = np.linspace(0, 1, 13)[:, None]
    span = tip[:, None, :] + u * (float_pos - tip)[:, None, :]
    span[:, :, 1] -= (
        0.11
        * (1 - 0.72 * (ease(3, 22) if k == "chr_fish_catch" else 0 * ease(3, 22)))[
            :, None
        ]
        * (u * (1 - u)).T
    )
    hook = float_pos - [0, 0.235, 0]
    return dict(
        origin=origin,
        rotation=rotation,
        crank_origin=origin + rotation @ CRANK,
        crank_rotation=rotation @ rotate("x", turn[:, None] * 180 / np.pi),
        float_origin=float_pos,
        float_rotation=np.tile(np.eye(3), (len(t), 1, 1)),
        hook=hook,
        fish_origin=hook,
        fish_rotation=rotate("y", (48 + 18 * np.sin(0.21 * t))[:, None])
        @ rotate("x", -90),
        fish_visible=fish_visible,
        line=np.concatenate([pos[:, :4], span], axis=1),
    )
