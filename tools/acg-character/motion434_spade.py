"""Original two-hand D-grip spade for the 434 digging study. No animation inputs."""

from hashlib import sha256
import json
import struct
import numpy as np
from scipy.spatial.transform import Rotation as R
from human_deformation import read, unit
import motion429_hands as h
import motion430_fist as skin
from motion430_axe import tool_hits

OUT = h.BASE / "motion434/spade"
RADIUS = 0.01736
BAR = 1.032
MODES = {
    "wrap": {"Left": (0, 0.748, 0), "Right": (0, 0.475, 0)},
    "press": {"Left": (0, BAR, 0), "Right": (0, 0.717, 0)},
}
CURL = {
    "Index": (35.4, 50, 47),
    "Middle": (37, 54, 50),
    "Ring": (35.3, 50, 47),
    "Little": (27, 50, 46),
}
THUMB = {
    "Left": ((-6.25, 25, 8), (17, 22, -9), (14, 1, -7)),
    "Right": ((-6, 25, 8), (17, 22, -9), (14, 1, -7)),
}


def frame(side, mode):
    # Local neutral palm basis uses the bind axes. D-grip pressure faces
    # down onto the crossbar, with curled fingers wrapping the front edge.
    sign = 1 if side == "Left" else -1
    along = np.array([0.0, 0.0, 1.0])
    down = (
        np.array([0.0, -1.0, 0.0])
        if mode == "press" and side == "Left"
        else np.array([-sign, 0.0, 0.0])
    )
    rot = np.column_stack([sign * along, -down, np.cross(sign * along, -down)])
    wrist = np.array(MODES[mode][side]) - along * 0.066 - down * 0.0385
    return wrist, rot


def solve(doc, arr, mode="wrap"):
    _, inv, _ = h.rig(doc, arr)
    out = dict(
        edge=np.zeros(3),
        axis=np.array([0.0, 1.0, 0.0]),
        blade=np.array([0.0, 0.0, 1.0]),
    )
    for side in h.SIDES:
        wrist, rot = frame(side, mode)
        m = np.eye(4)
        m[:3, 3] = wrist
        m[:3, :3] = R.from_matrix(
            rot @ np.linalg.inv(inv[side + "Hand"])[:3, :3]
        ).as_matrix()
        fingers = skin.hand_pose(side, inv, CURL, THUMB[side])
        out[side] = dict(wrist=wrist, rotation=m[:3, :3], matrix=m, fingers=fingers)
    return out


class Tool:
    def __init__(self):
        self.vertices = []
        self.normals = []
        self.colors = []

    def face(self, points, paint):
        for i in range(1, len(points) - 1):
            a, b, c = np.array([points[0], points[i], points[i + 1]])
            n = unit(np.cross(b - a, c - a))
            self.vertices.extend((a, b, c))
            self.normals.extend([n] * 3)
            self.colors.extend([paint] * 3)

    def rod(self, a, b, r, color, r2=None, facets=16, grain=False):
        a, b = np.asarray(a), np.asarray(b)
        axis = unit(b - a)
        x = unit(np.cross(axis, [0, 0, 1]))
        z = np.cross(axis, x)
        phi = np.arange(facets) * 2 * np.pi / facets
        rim = np.cos(phi[:, None]) * x + np.sin(phi[:, None]) * z
        lower = a + rim * r
        upper = b + rim * (r if r2 is None else r2)
        for i in range(facets):
            tint = np.array(color) * ([0.96, 1.03, 0.97, 1.08][i % 4] if grain else 1)
            self.face([lower[i - 1], lower[i], upper[i], upper[i - 1]], tint)
            self.face([a, lower[i], lower[i - 1]], tint)
            self.face([b, upper[i - 1], upper[i]], tint)

    def arrays(self):
        return tuple(
            np.asarray(v, "<f4") for v in (self.vertices, self.normals, self.colors)
        )


def mesh():
    metal = (0.14, 0.19, 0.23)
    bright = (0.43, 0.54, 0.58)
    hard = (0.065, 0.087, 0.11)
    wood = (0.42, 0.19, 0.064)
    brass = (0.65, 0.38, 0.09)
    blue = (0.034, 0.115, 0.141)
    obj = Tool()
    # Slightly dished square blade, clipped corners and a polished lower bevel.
    rows = [
        (0, 0.086, 0.0),
        (0.014, 0.099, -0.002),
        (0.184, 0.102, -0.014),
        (0.225, 0.098, -0.015),
    ]

    def profile(y, w, z, back):
        return np.array(
            [
                [w * u, y, z + 0.019 * u * u - (0.005 if back else 0)]
                for u in (-1, -0.70, -0.35, 0, 0.35, 0.70, 1)
            ]
        )

    front = [profile(*r, False) for r in rows]
    rear = [profile(*r, True) for r in rows]
    for i in range(1, len(rows)):
        for j in range(1, len(front[0])):
            for face, rev in ((front, False), (rear, True)):
                q = [face[i - 1][j - 1], face[i - 1][j], face[i][j], face[i][j - 1]]
                obj.face(q[::-1] if rev else q, bright if i == 1 else metal)
        for j in (0, -1):
            q = [front[i - 1][j], front[i][j], rear[i][j], rear[i - 1][j]]
            obj.face(q if j == 0 else q[::-1], hard)
    for i in (0, -1):
        for j in range(1, len(front[0])):
            q = [front[i][j - 1], front[i][j], rear[i][j], rear[i][j - 1]]
            obj.face(q if i == -1 else q[::-1], bright)
    for sign in (-1, 1):
        obj.rod(
            [sign * 0.019, 0.224, -0.011],
            [sign * 0.097, 0.224, 0.003],
            0.009,
            hard,
            facets=8,
        )
    obj.rod([0, 0.092, -0.012], [0, 0.243, 0], 0.005, metal, 0.022)
    obj.rod([0, 0.236, 0], [0, 0.332, 0], 0.022, hard, 0.019)
    obj.rod([0, 0.312, 0], [0, 0.324, 0], 0.0205, brass)
    obj.rod([0, 0.321, 0], [0, 0.854, 0], RADIUS, wood, grain=True)
    obj.rod([0, 0.835, 0], [0, 0.876, 0], 0.020, blue)
    obj.rod([0, 0.84, 0], [0, 0.85, 0], 0.0208, brass)
    for s in (-1, 1):
        obj.rod([s * 0.006, 0.87, 0], [s * 0.078, 0.946, 0], 0.012, blue)
        obj.rod([s * 0.078, 0.937, 0], [s * 0.078, BAR, 0], 0.012, blue)
        obj.rod([s * 0.068, BAR, 0], [s * 0.089, BAR, 0], 0.019, blue)
        obj.rod([s * 0.085, BAR, 0], [s * 0.09, BAR, 0], 0.009, brass)
    obj.rod([-0.075, BAR, 0], [0.075, BAR, 0], RADIUS, wood, grain=True)
    return obj


def glb(obj):
    points, normals, colors = obj.arrays()
    views = []
    access = []
    buf = bytearray()
    for i, data in enumerate(
        (points, normals, colors, np.arange(len(points), dtype="<u4"))
    ):
        views.append(
            dict(
                buffer=0,
                byteOffset=len(buf),
                byteLength=data.nbytes,
                target=34963 if i == 3 else 34962,
            )
        )
        access.append(
            dict(
                bufferView=i,
                count=len(points),
                componentType=5125 if i == 3 else 5126,
                type="SCALAR" if i == 3 else "VEC3",
            )
        )
        buf.extend(data.tobytes())
    access[0].update(min=points.min(0).tolist(), max=points.max(0).tolist())
    p = dict(attributes=dict(POSITION=0, NORMAL=1, COLOR_0=2), indices=3, material=0)
    doc = dict(
        asset=dict(version="2.0", generator="AGC 434"),
        scene=0,
        scenes=[dict(nodes=[0])],
        nodes=[dict(mesh=0, name="GardenSpade434")],
        meshes=[dict(primitives=[p])],
        materials=[
            dict(
                name="Spade434",
                pbrMetallicRoughness=dict(roughnessFactor=0.68, metallicFactor=0.15),
                doubleSided=True,
            )
        ],
        buffers=[dict(byteLength=len(buf))],
        bufferViews=views,
        accessors=access,
    )
    head = json.dumps(doc, separators=(",", ":")).encode()
    head += b" " * (-len(head) % 4)
    return (
        struct.pack(
            "<5I", 0x46546C67, 2, 28 + len(head) + len(buf), len(head), 0x4E4F534A
        )
        + head
        + struct.pack("<2I", len(buf), 0x004E4942)
        + buf
    )


def evaluate(doc, arr, side, order, inv, mode, result, p, idx, full=True):
    faces, labels, groups, pts = skin.surface(doc, arr, side)
    tr = {(k, "rotation"): q[None, :] for k, q in result["fingers"].items()}
    world = h.pose(doc["nodes"], order, tr, 1)
    base = result["matrix"] @ np.linalg.inv(world[side + "Hand"][0])
    q = skin.deform(
        groups, {k: base @ v[0] @ inv[k] for k, v in world.items()}, len(pts)
    )
    center = np.array(MODES[mode][side]) * 1000
    plane = [1, 2] if mode == "press" and side == "Left" else [0, 2]
    tri = q[faces] - center
    samples = np.stack(
        [
            tri[:, 0],
            tri[:, 1],
            tri[:, 2],
            tri.mean(1),
            (tri[:, 0] + tri[:, 1]) / 2,
            (tri[:, 1] + tri[:, 2]) / 2,
            (tri[:, 0] + tri[:, 2]) / 2,
        ]
    )
    radial = np.linalg.norm(samples[:, :, plane], axis=-1).min(0) - RADIUS * 1000
    gap = {
        k: round(float(radial[np.array(labels) == k].min()), 4)
        for k in ["Hand"] + [d + "Distal" for d in h.DIGITS]
    }
    # Exact crossing candidates use all blade and hardware faces.
    hits = tool_hits(q, faces, labels, p, idx) if full else None
    folds = (
        skin.intersections(q, faces, labels, skin.candidates(q, faces))
        if full
        else None
    )
    print(mode, side, gap, hits, folds, flush=True)
    return (
        q,
        faces,
        labels,
        dict(
            radial_gap_mm=gap,
            tool_crossings=hits,
            self_crossings=folds,
            skin_triangles=len(faces),
        ),
    )


def sheet(views, p, n, c, idx):
    from motion432_fist import tile_view
    from PIL import Image, ImageDraw, ImageFont

    img = Image.new("RGB", (1232, 886), (12, 17, 26))
    draw = ImageDraw.Draw(img)
    font = ImageFont.truetype("C:/Windows/Fonts/consola.ttf", 18)
    tool_color = np.clip(c, 0, 1) ** 0.4545 * 255

    def tile(positions, normals, colors, tri, right, front, center, extent):
        return tile_view(
            (positions - center) * (0.185 / extent),
            normals,
            (None, tri, colors),
            right,
            front,
            np.zeros(3),
        )

    for j, front in enumerate(([0, 0, 1], [1, 0, 0])):
        pic = tile(p, n, tool_color, idx, [0, 1, 0], front, [0, 0.52, 0], 1.14)
        img.paste(
            pic.rotate(90, expand=True)
            .resize((406, 696), Image.Resampling.LANCZOS)
            .crop((124, 0, 282, 696)),
            (j * 165 + 4, 85),
        )
    draw.text((12, 18), "434  /  +Y up    +Z face", font=font, fill="white")
    draw.text(
        (418, 18),
        "Palm and shaft contacts    /    428 bare hand skin",
        font=font,
        fill="white",
    )
    for i, (label, (q, fc, labels, station)) in enumerate(views.items()):
        a, b, d = q[fc].transpose(1, 0, 2)
        norm = unit(np.cross(b - a, d - a) + np.array([0, 0, 1e-8]))
        color = np.array(
            [
                [255, 171, 87] if s.startswith("Thumb") else [136, 194, 224]
                for s in labels
            ]
        )
        x = np.vstack([p, q[fc].reshape(-1, 3) / 1000])
        norms = np.vstack([n, np.repeat(norm, 3, axis=0)])
        colors = np.vstack([tool_color, np.repeat(color, 3, axis=0)])
        tri = np.arange(len(x)).reshape(-1, 3)
        y = 56 + 204 * i
        draw.text((344, y + 55), label.replace("/", "\n"), font=font, fill="white")
        for j, front in enumerate(([0.5, 0.3, 1], [-0.45, 0.25, -1])):
            pic = tile(
                x, norms, colors, tri, [1 if j == 0 else -1, 0, 0], front, station, 0.3
            )
            img.paste(pic, (431 + j * 342, y))
    img.save(OUT / "grips.png")


def verify():
    raw, doc, arr = read(h.SRC / "amemori_sumiha.glb")
    h.check(sha256(raw).hexdigest() == h.MODEL, "Wrong bind")
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "spade.glb"
    obj = mesh()
    path.write_bytes(glb(obj))
    buf, g, access = read(path)
    p, n, c = [access(i) for i in (0, 1, 2)]
    idx = access(3).reshape(-1, 3)
    h.check(
        all(np.array_equal(x, y) for x, y in zip((p, n, c), obj.arrays()))
        and idx.max() == len(p) - 1,
        "Invalid export",
    )
    h.check(np.any((p == 0).all(1)) and p[:, 1].min() == 0, "Edge origin")
    report = dict(
        model=h.MODEL,
        tool_sha256=sha256(buf).hexdigest(),
        tool_triangles=len(idx),
        frame="Metres. Edge center at origin. +Y toward grip and +Z toward shovel face. Matrices map hand-local points into tool space using column vectors.",
        reference="Garden take frames 380,400,600,620. Left upper glove and right shaft assignments provisional. Grip spacing, orientation and thumb opposition are authored.",
        grip_radius_m=RADIUS,
        limits="No old motion input. Static bare hands. Vertex, centroid and edge midpoint radial gaps to a nominal cylinder, not exact distance to the polygonal grip. No moving transitions, ground, glove or IK acceptance.",
        modes={},
    )
    order, inv, _ = h.rig(doc, arr)
    previews = {}
    for mode in MODES:
        r = solve(doc, arr, mode)
        hands = report["modes"][mode] = {}
        for side in h.SIDES:
            cfg = r[side]
            h.check(
                len(cfg["fingers"]) == 15
                and abs(np.linalg.det(cfg["rotation"]) - 1) < 1e-7,
                "Mirrored grip",
            )
            q, fc, labels, stats = evaluate(
                doc, arr, side, order, inv, mode, cfg, p, idx
            )
            h.check(
                not stats["tool_crossings"] and not stats["self_crossings"],
                "Hand collision",
            )
            h.check(
                all(0 <= d < 1 for d in stats["radial_gap_mm"].values()),
                "Loose contact",
            )
            previews[mode + "/" + side] = q, fc, labels, MODES[mode][side]
            hands[side] = dict(
                grip_center_m=MODES[mode][side],
                matrix=cfg["matrix"].tolist(),
                wrist_m=cfg["wrist"].tolist(),
                rotation=cfg["rotation"].tolist(),
                neutral_elbow_to_wrist=unit(
                    cfg["rotation"] @ np.array([0.0, 0.188, -0.006])
                ).tolist(),
                fingers_local_xyzw={k: q.tolist() for k, q in cfg["fingers"].items()},
                **stats,
            )
    (OUT / "check.json").write_text(
        json.dumps(report, indent=2, allow_nan=False), encoding="utf8"
    )
    sheet(previews, p, n, c, idx)


if __name__ == "__main__":
    verify()
