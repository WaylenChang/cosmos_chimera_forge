"""Independent 428 bow hand shapes and an articulated variant of the original longbow."""

import base64
from functools import lru_cache
from hashlib import sha256
from zipfile import ZipFile
import struct
import json
import numpy as np
from scipy.optimize import brentq
from scipy.spatial.transform import Rotation as R
from human_deformation import read
import motion429_hands as h
from motion430_fist import hand_pose, surface, deform, candidates, intersections
from motion430_axe import tool_hits

OUT = h.BASE / "motion439/grip"
ZIP = h.BASE / "astraArt18/fitting/motion418/procedural_tryon_qa_fixed_all.zip"
MEMBER = "weapons_gear_glb_35/tryon_longbow_t3.glb"
PIN = "a0a14985644ac141d0e282534448a7a03120963e95d4181ab62bfe27476c85bb"
# Original T3 limb ring centers in the Y, Z plane once mounted. Scale the depth
# of the unloaded bow to a 170 mm brace. Distances are metres throughout.
Y = np.array(
    [
        0,
        0.083805,
        0.16648,
        0.24688,
        0.323935,
        0.396585,
        0.463835,
        0.524785,
        0.578595,
        0.624545,
    ]
)
Z = -np.array(
    [
        0,
        0.004895,
        0.01951,
        0.04365,
        0.076985,
        0.119065,
        0.169315,
        0.227045,
        0.291485,
        0.36175,
    ]
) * (0.17 / 0.36175)
X = 0.026 * (Y / Y[-1]) ** 2
SEG = np.diff(np.column_stack([X, Y, Z]), axis=0)
REST = np.hypot(SEG[:, 1], SEG[:, 2])
ANGLES = np.arctan2(SEG[:, 2], SEG[:, 1])
WEIGHTS = np.linspace(0, 1, len(REST))
BRACE = 0.170
DRAW = 0.515
LENGTH = 0.744
NOCK_X = 0.026
NOCK_Y = 0.067
RADIUS = 0.018
CORD = 0.0016


def solve(doc, arr):
    """Return bind-local xyzw rotations on 15 bones per shape. Both angle sets are explicit."""
    _, inv, _ = h.rig(doc, arr)
    left = dict(
        Index=(33, 49, 52),
        Middle=(39.4, 49, 52),
        Ring=(33, 49, 52),
        Little=(25.5, 49, 52),
    )
    right = dict(
        Index=(11.4, 58, 68),
        Middle=(16.2, 58, 68),
        Ring=(10.2, 58, 68),
        Little=(6, 15, 12),
    )
    opened = dict(
        Index=(3, 9, 7), Middle=(4, 12, 9), Ring=(7, 16, 12), Little=(5, 13, 9)
    )
    return dict(
        Left=hand_pose("Left", inv, left, ((-3, 26, 8), (6, 23, -12), (15, 5, -4))),
        Right=hand_pose("Right", inv, right, ((18, 14, 8), (19, 7, -7), (15, 4, -6))),
        Open=hand_pose("Right", inv, opened, ((20, 9, 12), (20, 5, -1), (12, 3, -2))),
    )


def limb(sign, nock):
    def points(bend):
        angles = ANGLES - bend * WEIGHTS
        rows = np.column_stack(
            [SEG[:, 0], sign * REST * np.cos(angles), REST * np.sin(angles)]
        )
        return np.vstack([np.zeros(3), np.cumsum(rows, axis=0)])

    def residual(bend):
        return np.linalg.norm(points(bend)[-1] - nock) - (Y[-1] - sign * NOCK_Y)

    bend = 0 if abs(residual(0)) < 1e-10 else brentq(residual, 0, 0.85)
    return points(bend), bend


def palm(side):
    s = 1 if side == "Left" else -1
    return np.array([[0, s, 0], [0, 0, 1], [s, 0, 0]], float)


def mechanism(draw, release=0.0):
    """Hand transform rotates bind-space vectors and translates the wrist into bow space."""
    h.check(0 <= draw <= 1 and 0 <= release <= 1, "Bow phase out of range")
    nock = np.array([NOCK_X, NOCK_Y, -(BRACE + (DRAW - BRACE) * draw)])
    lower, bl = limb(-1, nock)
    upper, bu = limb(1, nock)
    left, right = np.eye(4), np.eye(4)
    left[:3, :3] = palm("Left")
    left[:3, 3] = [0.039, 0, -0.066]
    # Hold the three fingers below the arrow. Tilt the grip with the lower string.
    # Once the arrow is free, retain the hand at the anchor as the string returns.
    hand_anchor = nock if not release else np.array([NOCK_X, NOCK_Y, -DRAW])
    bottom = lower[-1] if not release else limb(-1, hand_anchor)[0][-1]
    tangent = hand_anchor - bottom
    angle = np.arctan2(tangent[2], tangent[1])
    pitch = R.from_euler("x", angle).as_matrix()
    right[:3, :3] = pitch @ palm("Right")
    shift = np.array([-0.0625, -0.025, 0]) * min(0.4, release) + np.array(
        [-0.050, 0.01, -0.05]
    ) * max(0.0, (release - 0.4) / 0.6)
    right[:3, 3] = hand_anchor + pitch @ np.array([-0.022, -0.050, -0.095]) + shift
    return dict(
        grip=np.zeros(3),
        upper=upper[-1],
        lower=lower[-1],
        nock=nock,
        tip=nock + [0, 0, LENGTH],
        Left=left,
        Right=right,
        upper_path=upper,
        lower_path=lower,
        upper_bend=bu,
        lower_bend=bl,
    )


@lru_cache(maxsize=1)
def source():
    with ZipFile(ZIP) as z:
        raw = z.read(MEMBER)
    h.check(sha256(raw).hexdigest() == PIN, "Longbow changed")
    n = struct.unpack_from("<I", raw, 12)[0]
    d = json.loads(raw[20 : 20 + n])
    p = d["meshes"][0]["primitives"][0]
    h.check("targets" not in p and "skins" not in d, "Expected static bow")

    def data(k):
        a = d["accessors"][p["attributes"][k]]
        v = d["bufferViews"][a["bufferView"]]
        off = 28 + n + v.get("byteOffset", 0) + a.get("byteOffset", 0)
        return (
            np.frombuffer(raw, "<f4", a["count"] * 3, off).reshape(-1, 3).astype(float)
        )

    pos, col = data("POSITION"), data("COLOR_0")
    y = pos[:, 1].reshape(-1, 3)
    keep = np.repeat(np.ptp(y, axis=1) < 1, 3)
    ornament = np.repeat(np.max(abs(y), axis=1) < 0.06, 3)
    h.check((~keep).sum() == 36 and ornament.sum() == 144, "String or ornament changed")
    return pos[keep], col[keep], ornament[keep]


def bow_body(state):
    pos, col, orn = source()
    x, y, z = pos.T
    out = np.column_stack([-z, y, x * 0.17 / 0.36175])
    # Each group of six radial samples belongs to the nearest center station.
    # Rotate each cross-section together so coincident vertices remain coincident.
    for sign, key in [(1, "upper"), (-1, "lower")]:
        rows = state[key + "_path"]
        sel = ~orn & (sign * y >= 0)
        station = np.abs(abs(y[sel, None]) - Y).argmin(1)
        dy = y[sel] - sign * Y[station]
        dz = out[sel, 2] - Z[station]
        a = -sign * state[key + "_bend"] * np.maximum(0, (station - 1) / (len(Y) - 2))
        out[sel] = rows[station] + np.column_stack(
            [-z[sel], dy * np.cos(a) - dz * np.sin(a), dy * np.sin(a) + dz * np.cos(a)]
        )
    out[orn, 1] += 0.16
    out[orn, 2] += np.interp(0.16, state["upper_path"][:, 1], state["upper_path"][:, 2])
    return out, col, np.arange(len(out)).reshape(-1, 3)


def bar(a, b, radius, color, end=None, sides=24):
    a, b = np.asarray(a, float), np.asarray(b, float)
    axis = b - a
    axis /= np.linalg.norm(axis)
    x = np.cross(axis, [1, 0, 0] if abs(axis[0]) < 0.9 else [0, 1, 0])
    x /= np.linalg.norm(x)
    angle = np.arange(sides) * 2 * np.pi / sides
    ring = np.outer(np.cos(angle), x) + np.outer(np.sin(angle), np.cross(axis, x))
    p = np.vstack(
        [a + ring * radius, b + ring * (radius if end is None else end), a, b]
    )
    tri = []
    for i in range(sides):
        j = (i + 1) % sides
        tri.extend(
            [
                [i, j, i + sides],
                [j, j + sides, i + sides],
                [2 * sides, j, i],
                [2 * sides + 1, i + sides, j + sides],
            ]
        )
    return p, np.tile(color, (len(p), 1)), np.asarray(tri)


def feathers(nock):
    """Two vanes over the shelf, rooted inside the 4.6 mm shaft."""
    chunks = []
    triangles = []
    for sign in (-1, 1):
        up = np.array([sign * 0.62, 0.7846, 0])
        tangent = np.array([-0.7846, sign * 0.62, 0])
        start = len(chunks)
        for layer in (-1, 1):
            for height, z in (
                (0.0038, 0.045),
                (0.012, 0.057),
                (0.007, 0.107),
                (0.0038, 0.121),
            ):
                chunks.append(
                    nock + [0, 0, z] + up * height + tangent * 0.00065 * layer
                )
        triangles.extend(
            [
                [i + start for i in tri]
                for tri in [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7)]
            ]
        )
        for i in range(4):
            j = (i + 1) % 4
            triangles.extend(
                [
                    [i + start, j + start, i + 4 + start],
                    [j + start, j + 4 + start, i + 4 + start],
                ]
            )
    return (
        np.array(chunks),
        np.tile([0.78, 0.70, 0.44], (len(chunks), 1)),
        np.array(triangles),
    )


def geometry(draw):
    """Per-part (positions in metres, linear RGB, triangle indices) in local bow space."""
    state = mechanism(draw)
    n = state["nock"]
    main, col, idx = bar([0, -0.074, 0], [0, 0.074, 0], RADIUS, [0.15, 0.045, 0.032])
    shelf, gold, rest = bar(
        [0.014, 0.0578, 0], [0.035, 0.0578, 0], 0.0045, [0.55, 0.32, 0.10]
    )
    return dict(
        limbs=bow_body(state),
        grip=(
            np.vstack([main, shelf]),
            np.vstack([col, gold]),
            np.vstack([idx, rest + len(main)]),
        ),
        upper=bar(state["upper"], n, CORD, [0.74, 0.62, 0.44]),
        lower=bar(state["lower"], n, CORD, [0.74, 0.62, 0.44]),
        shaft=bar(n, n + [0, 0, 0.70], 0.0046, [0.45, 0.23, 0.10]),
        tip=bar(n + [0, 0, 0.694], state["tip"], 0.016, [0.14, 0.20, 0.28], 0.0002),
        fletching=feathers(n),
    )


def matrices(doc, arr, draw, release=0.0):
    """World joint matrices in bow space. Bind transforms include each bone's local axes."""
    _, inv, _ = h.rig(doc, arr)
    state = mechanism(draw, release)
    shapes = solve(doc, arr)
    result = {}
    for side in h.SIDES:
        pose = shapes[side]
        if side == "Right" and release:
            pose = {
                k: (
                    R.from_quat(v)
                    * R.from_rotvec(
                        (
                            R.from_quat(v).inv() * R.from_quat(shapes["Open"][k])
                        ).as_rotvec()
                        * release
                    )
                ).as_quat()
                for k, v in pose.items()
            }
        key = side + "Hand"
        bind = np.linalg.inv(inv[key])
        bind[:3, 3] = 0
        result[key] = state[side] @ bind
        for digit in h.DIGITS:
            parent = key
            for part in h.LINKS:
                k = side + digit + part
                local = inv[parent] @ np.linalg.inv(inv[k])
                local[:3, :3] = R.from_quat(pose[k]).as_matrix()
                result[k] = result[parent] @ local
                parent = k
    return result


def payload(steps=32):
    """For each part, shared RGB/indices and 0..steps position samples for a linear viewer."""

    def enc(x, dtype="<f4"):
        return base64.b64encode(x.astype(dtype).tobytes()).decode("ascii")

    result = {}
    for i in range(steps + 1):
        for key, (p, col, idx) in geometry(i / steps).items():
            entry = result.setdefault(
                key, dict(color=enc(col), index=enc(idx, "<u2"), positions=[])
            )
            h.check(
                enc(col) == entry["color"] and enc(idx, "<u2") == entry["index"],
                "Topology changed",
            )
            entry["positions"].append(enc(p))
    return result


def axis_distance(x, faces, r):
    p = x[faces][:, :, [0, 2]]
    d = np.roll(p, -1, axis=1) - p
    t = (-np.sum(p * d, axis=-1) / (np.sum(d * d, axis=-1) + 1e-16)).clip(0, 1)
    cross = p[:, :, 0] * d[:, :, 1] - p[:, :, 1] * d[:, :, 0]
    inside = (cross.min(1) > 0) | (cross.max(1) < 0)
    dist = np.linalg.norm(p + d * t[:, :, None], axis=-1).min(1) - r
    dist[inside] = -r
    return dist


def inspect():
    raw, doc, arr = read(h.SRC / "amemori_sumiha.glb")
    h.check(sha256(raw).hexdigest() == h.MODEL, "Expected Amemori 428")
    _, inv, _ = h.rig(doc, arr)
    poses = solve(doc, arr)
    h.check(all(len(q) == 15 for q in poses.values()), "All digits required")
    output = dict(
        body_sha256=h.MODEL,
        asset=MEMBER,
        asset_sha256=PIN,
        mechanism=[],
        contacts={},
        scope="428 isolated hand skin. Other influences at the wrist follow the palm. Arm, torso, clothing and camera checks require the mounted full-body solution.",
        release="At release 0, .4, .7, 1 use draw 1, 1, .5, 0. The outgoing arrow detaches after that.",
        limits="Crossing counts exclude tangencies, shared edges and containment. Self tests at the listed keys. No blanket continuous-time or player approval.",
    )
    book = payload()

    def decode(s):
        return np.frombuffer(base64.b64decode(s), "<f4").reshape(-1, 3)

    deviation = 0
    lengths = np.linalg.norm(SEG, axis=1)
    for d in np.linspace(0, 1, 65):
        m = mechanism(d)
        i = int(d * 32)
        for k, (p, c, idx) in geometry(d).items():
            arrays = book[k]["positions"]
            mix = decode(arrays[i]).astype(float) * (1 - (d * 32 - i)) + decode(
                arrays[min(i + 1, 32)]
            ).astype(float) * (d * 32 - i)
            deviation = max(deviation, float(np.linalg.norm(p - mix, axis=1).max()))
        for key, sgn in [("upper", 1), ("lower", -1)]:
            h.check(
                np.max(
                    abs(
                        np.linalg.norm(np.diff(m[key + "_path"], axis=0), axis=1)
                        - lengths
                    )
                )
                < 1e-8,
                "Limb stretch",
            )
            h.check(
                abs(np.linalg.norm(m[key] - m["nock"]) - (Y[-1] - sgn * NOCK_Y)) < 1e-8,
                "String stretch",
            )
        h.check(
            np.allclose(m["tip"] - m["nock"], [0, 0, LENGTH]) and m["tip"][2] > 0.2,
            "Unclear shaft",
        )
        if d in (0, 0.5, 1):
            output["mechanism"].append(
                dict(
                    draw=float(d),
                    **{
                        k: m[k].tolist()
                        for k in [
                            "grip",
                            "nock",
                            "tip",
                            "upper",
                            "lower",
                            "Left",
                            "Right",
                        ]
                    },
                    wrist_distance_m=float(
                        np.linalg.norm(m["Left"][:3, 3] - m["Right"][:3, 3])
                    ),
                )
            )
    output["max_sampled_viewer_interpolation_mm"] = deviation * 1000
    h.check(deviation < 0.00015, "Viewer samples too coarse")
    # At detachment the arrow moves along +Z past the arrow rest.
    parts = geometry(0)
    output["outgoing_arrow_clearance_steps"] = 26
    for shift in np.linspace(0, 0.25, 26):
        for k in ("limbs", "grip"):
            obj, _, idx = parts[k]
            for piece in ("shaft", "tip", "fletching"):
                arr_pos, _, arr_idx = parts[piece]
                h.check(
                    not tool_hits(
                        obj * 1000,
                        idx,
                        [k] * len(idx),
                        arr_pos + [0, 0, shift],
                        arr_idx,
                    ),
                    "Arrow/rest crossing",
                )
    states = [(float(d), 0.0) for d in np.linspace(0, 1, 9)]
    states += [
        (float(np.clip((1 - a) / 0.6, 0, 1)), float(a))
        for a in (
            0.1,
            0.15,
            0.2,
            0.3,
            0.4,
            0.405,
            0.415,
            0.425,
            0.43,
            0.435,
            0.44,
            0.45,
            0.46,
            0.48,
            0.5,
            0.55,
            0.6,
            0.7,
            0.8,
            0.9,
            1,
        )
    ]
    matrices_by_phase = [matrices(doc, arr, d, a) for d, a in states]
    for side in h.SIDES:
        faces, labels, groups, points = surface(doc, arr, side)
        row = dict(
            crossings=[],
            self_crossings=[],
            nearest_mm={},
            sampled=len(states),
            self_test_keys=[],
        )
        output["contacts"][side] = row
        for (draw, release), M in zip(states, matrices_by_phase):
            palm_key = side + "Hand"
            transforms = {k: M[palm_key] @ inv[palm_key] for k in groups if k not in M}
            transforms.update({k: m @ inv[k] for k, m in M.items()})
            x = deform(groups, transforms, len(points))
            state = mechanism(draw, release)
            for k, (p, _, idx) in geometry(draw).items():
                if np.any(x.min(0) > p.max(0) * 1000) or np.any(
                    x.max(0) < p.min(0) * 1000
                ):
                    continue
                hits = tool_hits(x, faces, labels, p, idx)
                if hits:
                    row["crossings"].append([draw, release, k, dict(hits)])
            if (draw in (0, 0.5, 1) and not release) or release in (0.4, 0.7, 1):
                row["self_test_keys"].append([draw, release])
                cross = intersections(x, faces, labels, candidates(x, faces))
                if cross:
                    row["self_crossings"].append([draw, release, dict(cross)])
            if not release and draw in (0, 1):
                if side == "Right":
                    v = state["nock"] - state["lower"]
                    basis = R.from_euler("x", np.arctan2(v[2], v[1])).as_matrix()
                    t = (x - state["nock"] * 1000) @ basis
                    dist = axis_distance(t, faces, CORD * 1000)
                    digits = ("Index", "Middle", "Ring")
                else:
                    dist = axis_distance(x, faces, RADIUS * 1000)
                    digits = ("Hand", *h.DIGITS)
                row["nearest_mm"][str(draw)] = {
                    k: float(dist[np.char.startswith(np.asarray(labels), k)].min())
                    for k in digits
                }
        print(side, row, flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "validation.json").write_text(
        json.dumps(output, indent=2, allow_nan=False), encoding="utf8"
    )
    for row in output["contacts"].values():
        h.check(not row["crossings"] and not row["self_crossings"], "Crossing detected")
        h.check(
            all(
                0 <= d < 0.65
                for gaps in row["nearest_mm"].values()
                for d in gaps.values()
            ),
            "Contact lost",
        )


if __name__ == "__main__":
    inspect()
