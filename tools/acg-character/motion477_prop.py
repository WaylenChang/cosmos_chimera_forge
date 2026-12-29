"""477. Native ChefKnife coordinates, fixed cutting board and split cucumber."""

import json
import csv
import struct
import hashlib
from functools import lru_cache
from scipy.interpolate import PchipInterpolator
import numpy as np
from motion429_hands import BASE, check, rig
from motion430_fist import hand_pose
from motion431_legs import rotate
from motion462_prop import merge, slab

MODEL = BASE / "release-room/routes/media/ChefKnife.glb"
PIN = "7f3cb2d0287469cd05dfd87fd8ffe91cf111f75abc98da042c60a03630f63d6a"
CLIP = "chr_cook_chop_prep"
BOARD = 0.889
Z = 0.349
RADIUS = 0.031
F = np.arange(176)
CUTS = np.arange(30, 127, 24)
WIDTH = 0.014
STEP = 0.01435
START = -0.113
NAMES = ["slice" + str(i) for i in range(len(CUTS))]


def smooth(a, b):
    s = ((F - a) / (b - a)).clip(0, 1)
    return s * s * (3 - 2 * s)


def knife():
    raw = MODEL.read_bytes()
    check(hashlib.sha256(raw).hexdigest() == PIN, "Wrong native knife")
    size = struct.unpack_from("<I", raw, 12)[0]
    g = json.loads(raw[20 : 20 + size])

    def arr(k):
        a = g["accessors"][k]
        v = g["bufferViews"][a["bufferView"]]
        dtype = {5126: "<f4", 5123: "<u2", 5125: "<u4"}[a["componentType"]]
        return np.frombuffer(
            raw,
            dtype=dtype,
            count=a["count"] * {"VEC3": 3, "SCALAR": 1, "VEC4": 4}[a["type"]],
            offset=28 + size + v.get("byteOffset", 0) + a.get("byteOffset", 0),
        ).reshape(a["count"], -1)

    # Half-turn around Y+Z. This proper rotation keeps winding and puts
    # the lower facet against the board, with the tip toward actor +Z.
    return (
        arr(0)[:, [0, 2, 1]] * [-1.0, 1.0, 1.0],
        arr(2)[:, :3].astype(float),
        arr(3).reshape(-1, 3).astype(int),
    )


def vegetable(x0, x1):
    a = np.linspace(0, np.pi, 17)
    rim = np.stack([a * 0, np.sin(a) * RADIUS, np.cos(a) * RADIUS], 1)
    p = np.vstack(
        [rim + [x0, 0, 0], rim + [x1, 0, 0], [[x0, 0.006, 0], [x1, 0.006, 0]]]
    )
    c = np.tile([0.58, 0.76, 0.217], (len(p), 1))
    c[-2:] = [0.91, 0.87, 0.55]
    tri = []
    for i in range(17):
        j = (i + 1) % 17
        tri.extend(
            [[i, i + 17, j], [j, i + 17, j + 17], [34, i, j], [35, j + 17, i + 17]]
        )
    v = p[np.asarray(tri)].reshape(-1, 3)
    co = c[np.asarray(tri)].reshape(-1, 3)
    co.reshape(-1, 4, 3, 3)[:, :2] = [0.056, 0.237, 0.054]
    return v, co, np.arange(len(v)).reshape(-1, 3)


@lru_cache(maxsize=1)
def geometry():
    top = BOARD - 0.028
    parts = [
        slab([-0.418, top - 0.04, 0.164], [0.418, top, 0.68], [0.39, 0.21, 0.115]),
        slab([-0.259, top, 0.182], [0.233, BOARD, 0.584], [0.645, 0.395, 0.18]),
    ]
    for x in [-0.365, 0.365]:
        for z in [0.241, 0.635]:
            parts.append(
                slab(
                    [x - 0.024, 0, z - 0.024],
                    [x + 0.024, top - 0.04, z + 0.024],
                    [0.218, 0.102, 0.06],
                )
            )
    for x in [-0.21, 0.179]:
        parts.append(
            slab(
                [x, BOARD - 0.00015, 0.183],
                [x + 0.005, BOARD + 0.0001, 0.583],
                [0.286, 0.135, 0.065],
            )
        )
    p, c, idx = vegetable(START + STEP * len(CUTS), 0.129)
    out = {"knife": knife(), "table": merge(parts), "food": (p + [0, BOARD, Z], c, idx)}
    out.update({k: vegetable(0, WIDTH) for k in NAMES})
    return out


def hands(doc, arr):
    _, inv, _ = rig(doc, arr)
    curl = dict(
        Index=(37, 51, 48), Middle=(40, 55, 53), Ring=(37, 51, 49), Little=(27, 50, 46)
    )
    thumb = ((-6, 25, 8), (17, 22, -9), (14, 1, -7))
    # Wrap chosen using the actual rectangular handle and cross-pin geometry.
    roll = rotate("z", 44)
    wrist = roll @ np.array([-0.0366, 0.066, 0]) + [0.0035, 0.004, -0.038]
    palm = roll @ rotate("x", 90) @ np.array([[0, -1, 0], [0, 0, 1], [-1, 0, 0]], float)
    out = {
        "Right": dict(
            wrist=wrist, palm=palm, closed=hand_pose("Right", inv, curl, thumb)
        )
    }
    # The guide digits curl toward the supporting palm, clear of the cutter.
    curl = dict(
        Index=(37, 27, 22), Middle=(26, 47, 24), Ring=(44, 30, 22), Little=(31, 45, 24)
    )
    left = hand_pose("Left", inv, curl, ((12, 21, 7), (18, 12, -6), (15, 0, -4)))
    out["Left"] = dict(
        wrist=np.array([0.102, BOARD + 0.11545, Z - 0.061]),
        palm=rotate("y", -120) @ rotate("z", -16),
        closed=left,
    )
    return out


def evidence():
    with (BASE / "motion459/points.csv").open(encoding="utf-8-sig") as f:
        rows = [r for r in csv.DictReader(f) if r["clip"] == CLIP]

    def sample(shot, key):
        return {
            int(r["frame"]): int(r["y"])
            for r in rows
            if r["shot"] == shot and r["landmark"] == key
        }

    knife = sample("knife", "knife_grip")
    guide = sample("knife", "guide_wrist")
    tip = sample("knife", "blade_tip")
    check(knife[1378] < knife[1387] < knife[1372] < knife[1396], "Grip order")
    check(np.ptp(list(guide.values())) <= 2, "Guide motion")
    upper = sample("upper", "knife_grip")
    check(
        upper[1222] < upper[1208]
        and np.ptp(list(sample("upper", "near_wrist").values())) <= 2,
        "Upper stance",
    )
    check(set(sample("onion", "slice")) == {1286, 1298, 1322}, "Separation")
    with (BASE / "motion429/expansion/hands/hands.csv").open(encoding="utf-8-sig") as f:
        controls = [r for r in csv.reader(f) if r[0] == CLIP]
    check(
        len(controls) == 2
        and all(
            int(r[4]) == len(F) and abs(float(r[5]) - F[-1] / 30) < 1e-6
            for r in controls
        ),
        "Duration",
    )
    times = np.array(sorted(knife)) - 1372
    # Normalize the return to the board. The initial sample starts in a cut.
    return (
        times,
        (knife[1396] - knife[1387]) / (knife[1396] - knife[1378]),
        (tip[1396] - tip[1387]) / (tip[1396] - tip[1378]),
    )


def action():
    times, grip_ratio, tip_ratio = evidence()

    def cycle(ratio):
        keys = [0, 7, 16, 22, 30]
        levels = [0.30, 0.43, 1.0, ratio, 0.0]
        for j, key in enumerate(CUTS[:-1]):
            keys.extend((key + times[1:]).tolist())
            amount = [0.98, 1.03, 0.95, 1.02][j]
            levels.extend([amount, ratio * amount, 0])
        return PchipInterpolator(
            keys + [134, 143, 157, 175], levels + [0.98, 0.86, 0.49, 0.40]
        )(F)

    u = cycle(grip_ratio)
    lift = cycle(tip_ratio)
    dx = (
        START
        + WIDTH
        - 0.00365
        + STEP * sum(smooth(f + 5, f + 11) for f in CUTS[:-1])
        - 0.027 * (1 - smooth(4, 15))
        - 0.035 * smooth(138, 160)
    )
    # The longest edge runs from heel to the bevel before the point.
    v = geometry()["knife"][0]
    low = np.unique(v[v[:, 1] < -0.065], axis=0)
    e0 = low[low[:, 2].argmin()]
    e1 = low[low[:, 2].argmax()]
    zero = np.arctan2(e1[1] - e0[1], e1[2] - e0[2])
    pitch = np.degrees(zero) + 6 * u
    rot = rotate("x", pitch[:, None])
    goal = np.column_stack(
        [
            dx,
            BOARD + 0.028 * lift + 0.013 * u + 0.019 * smooth(136, 149),
            Z + 0.118 + 0.011 * (1 - u) - 0.028 * smooth(139, 166),
        ]
    )
    origin = goal - rot @ (e1 * [0, 1, 1])
    motion = {}
    for j, (f, k) in enumerate(zip(CUTS, NAMES)):
        move = smooth(f - 14, f - 10.8)
        x = (
            START
            + j * STEP
            - 0.0082 * move
            - (0.004 + 0.005 * (4 - j)) * smooth(f - 3, f + 7)
        )
        motion[k + "_origin"] = np.column_stack(
            [x, np.full(len(F), BOARD), Z + (-1) ** j * 0.005 * smooth(f - 3, f + 7)]
        )
        motion[k + "_rotation"] = np.tile(np.eye(3), (len(F), 1, 1))
    return origin, rot, motion, u
