"""New 428 watering action. Reuse FK equations only. No prior animated pose tracks."""

import csv
import hashlib
import json
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation as R, Slerp

import motion429_hands as h
from motion429_rig import require
from motion431_legs import profile
from motion433_grip import grip
from motion436_gloves import THUMB
from motion430_fist import hand_pose
from motion454_break import frame
from human_deformation import read
import motion465_prop as prop


NAME = "chr_craft_water"
OUT = h.BASE / "motion465/body"
SOURCE = h.SRC / "amemori_sumiha.glb"
COUNT = 115


def evidence():
    obs = json.loads((h.BASE / "motion459/observations.json").read_bytes())
    (shot,) = [v for v in obs["records"] if v["clip"] == NAME and v["shot"] == "bottle"]
    points = {s["frame"]: s["points"] for s in shot["observations"]}
    require(points[2434]["bottle"][1] > points[2464]["bottle"][1] + 30, "Visible lift")
    require(
        points[2488]["flow_base"][1] > points[2488]["flow_top"][1] + 50,
        "Pour toward soil",
    )
    require(points[2518]["bottle"][1] > points[2488]["bottle"][1], "Reset")
    f0, f1 = min(points), max(points)
    grid = {i: round((i - f0) * (COUNT - 1) / (f1 - f0)) for i in points}
    require(grid[2476] == prop.START, "Water cue")
    with (h.BASE / "motion429/expansion/sources/candidates.csv").open(
        encoding="utf-8-sig"
    ) as f:
        (row,) = [r for r in csv.DictReader(f) if r["clip"] == NAME]
    require(
        int(row["selected_samples"]) == COUNT
        and abs(float(row["duration_s"]) - (COUNT - 1) / 30) < 1e-5,
        "Duration drift",
    )
    return grid, shot["url"]


def plan(grid):
    # Calibrated torso controls, then independent arm elevation, swing, roll and wrist.
    # Right shoulder advances, left hand opens to balance. Feet stay planted as the
    # source silhouette cannot establish a separate footfall.
    # fmt: off
    rest=[0,.818,.0, -1,0,4,-1,0,0, 43,-78,12,-50,-14,4, -28,-75,-4,-10,3,-8]
    keys={
        0:rest,
        18:[-.003,.817,.002, 0,1,5,-1,0,0, 45,-77,14,-49,-14,4, -26,-75,-4,-10,3,-8],
        grid[2458]:[-.008,.805,.009, 2,6,9,0,0,0, 52,-74,16,-43,-17,5, -17,-65,-2,1,6,3],
        grid[2464]:[-.014,.806,.018, 4,12,11,1,0,0, 60,-71,21,-40,-21,6, 6,-42,5,19,10,19],
        48:[-.015,.805,.020, 5,15,13,2,0,0, 62,-70,22,-39,-21,6, 17,-41,10,7,43,23],
        54:[-.017,.799,.028, 6,15,16,2,0,0, 64,-69,24,-38,-21,6, 24,-47,14,-14,76,25],
        grid[2476]:[-.018,.796,.031, 6,15,17,2,0,0, 65,-68,25,-37,-21,6, 26,-50,16,-21,90,28],
        grid[2488]:[-.019,.790,.035, 6,15,18,2,0,0, 65,-68,26,-37,-21,6, 26,-52,14,-25,98,29],
        83:[-.018,.793,.035, 6,14,18,2,0,0, 63,-69,24,-38,-20,6, 25,-52,14,-24,95,28],
        86:[-.017,.794,.033, 6,14,17,2,0,0, 62,-70,23,-38,-19,6, 24,-52,14,-23,89,28],
        grid[2500]:[-.016,.797,.032, 5,13,16,2,0,0, 60,-71,22,-40,-18,6, 20,-53,13,-13,72,24],
        98:[-.009,.804,.019, 2,7,11,1,0,0, 53,-74,16,-45,-16,5, 7,-56,4,3,26,12],
        108:[-.002,.817,.002, 0,1,5,-1,0,0, 44,-77,12,-49,-14,4, -23,-73,-3,-9,4,-6],
        grid[2518]:rest}
    # fmt: on
    return PchipInterpolator(list(keys), list(keys.values()))(np.arange(COUNT))


def continuous(a):
    q = np.array(a)
    sign = np.cumprod(np.r_[1, np.where((q[1:] * q[:-1]).sum(axis=1) < 0, -1, 1)])
    return (q * sign[:, None]).astype("<f4")


def solve(doc, arr):
    B = profile(doc, arr)
    rig = json.loads((h.BASE / "motion429/rig.json").read_bytes())
    parents = {k: v["parent"] for k, v in rig["bones"].items()}
    for k in rig["core"]:
        require(
            np.linalg.norm(B[k][:3, 3] - rig["bones"][k]["origin_m"]) < 1e-6,
            "Bind mismatch",
        )
    grid, url = evidence()
    controls = plan(grid)
    inv = {k: np.linalg.inv(v) for k, v in B.items()}
    hands = {side: grip(side, inv) for side in h.SIDES}
    thumb = hand_pose("Right", inv, thumb=THUMB)
    for link in h.LINKS:
        key = "RightThumb" + link
        hands["Right"][2][key] = thumb[key]
    # The unused left hand has a small balance response shared by the digits.
    loose = hand_pose(
        "Left",
        inv,
        {
            "Index": (15, 18, 9),
            "Middle": (19, 21, 11),
            "Ring": (22, 25, 14),
            "Little": (26, 29, 17),
        },
        ((12, 13, 17), (17, 9, 6), (12, 5, 1)),
    )
    opened = hand_pose(
        "Left",
        inv,
        {
            "Index": (6, 8, 5),
            "Middle": (9, 12, 6),
            "Ring": (13, 16, 8),
            "Little": (15, 19, 9),
        },
        ((14, 11, 18), (18, 7, 7), (13, 3, 4)),
    )
    solved = [frame(row, B, parents, hands) for row in controls]
    pos, local, matrices, reports = zip(*solved)
    time = np.arange(COUNT) / 30
    curves = {k: continuous([q[k] for q in local]) for k in rig["core"]}
    t = PchipInterpolator([0, 27, 53, 72, 91, 114], [0, 0.06, 0.88, 1, 0.72, 0])(
        np.arange(COUNT)
    ).clip(0, 1)
    for k in loose:
        curves[k] = continuous(
            Slerp([0, 1], R.from_quat([loose[k], opened[k]]))(t).as_quat()
        )
    head = R.from_quat(curves["Head"])
    nod = PchipInterpolator([0, 32, 44, 63, 84, 105, 114], [8, 16, 15, 20, 20, 11, 8])(
        np.arange(COUNT)
    )
    # Convert world-right pitch to a local bind axis.
    correction = (
        B["Head"][:3, :3].T
        @ R.from_euler("x", nod[:, None], degrees=True).as_matrix()
        @ B["Head"][:3, :3]
    )
    curves["Head"] = continuous((head * R.from_matrix(correction)).as_quat())
    hips = np.array([p["Hips"] for p in pos])
    m = np.array([p["Right"] for p in matrices])
    origin, rotation = m[:, :3, 3], m[:, :3, :3]
    flow = prop.water(origin, rotation)
    OUT.mkdir(exist_ok=True, parents=True)
    np.savez(
        OUT / (NAME + ".npz"),
        time=time,
        hip=hips,
        origin=origin,
        rotation=rotation,
        mount=hands["Right"][-1],
        **flow,
        **curves,
    )
    np.savez(OUT / "world.npz", **{k: np.array([p[k] for p in pos]) for k in pos[0]})
    meta = dict(
        clip=NAME,
        url=url,
        picture_to_target=grid,
        release=[prop.START, prop.STOP],
        visible=np.flatnonzero(flow["flow_visible"]).tolist(),
        joint_ranges={},
    )
    for side in h.SIDES:
        meta["joint_ranges"][side] = {}
        for k in ["elbow", "wrist", "knee", "twist"]:
            v = [r[side][k] for r in reports]
            meta["joint_ranges"][side][k] = [min(v), max(v)]
    (OUT / "events.json").write_text(json.dumps(meta, indent=2), encoding="utf8")
    return {NAME: (time.astype("<f4"), hips.astype("<f4"), curves)}


def tube(path):
    """Diagnostic water tube for the sheet. Use NPZ centerline for playback."""
    n = 8
    t = np.arange(n) * 2 * np.pi / n
    points = []
    triangles = []
    for i, p in enumerate(path):
        d = path[min(i + 1, len(path) - 1)] - path[max(0, i - 1)]
        a = np.cross([1.0, 0.0, 0.0], d)
        a /= max(np.linalg.norm(a), 1e-10)
        b = np.cross(d, a)
        b /= max(np.linalg.norm(b), 1e-10)
        points.extend(p + 0.005 * (np.cos(t[:, None]) * a + np.sin(t[:, None]) * b))
        if i:
            for k in range(n):
                x = (i - 1) * n + k
                y = (i - 1) * n + (k + 1) % n
                triangles.extend([[x, x + n, y], [x + n, y + n, y]])
    return (
        np.array(points),
        np.tile([0.18, 0.80, 0.99], (len(points), 1)),
        np.array(triangles),
    )


def render(draw, sheet, col, i, world, faces, arms, v, data, bottle, plant):
    import motion430_skin as sk
    from PIL import ImageDraw

    body = (v / 1000, np.tile([0.77, 0.81, 0.87], (len(v), 1)), faces)
    parts = [body, bottle, plant]
    if data["flow_visible"][i]:
        parts.append(tube(data["line"][i]))
    xyz = np.vstack([p for p, c, f in parts])
    color = np.vstack([c for p, c, f in parts])
    base = 0
    indices = []
    for p, c, f in parts:
        indices.append(f + base)
        base += len(p)
    indices = np.ascontiguousarray(np.vstack(indices), dtype=np.int32)
    a, b, c = xyz[indices].transpose(1, 0, 2)
    normals = sk.unit(
        np.column_stack(
            [
                np.bincount(
                    indices.ravel(), weights=np.repeat(v, 3), minlength=len(xyz)
                )
                for v in np.cross(b - a, c - a).T
            ]
        )
    )
    views = [
        ([1.0, 0, 0], [-0.13, 0.1, 1], [0, 0.79, 0.25], 1.89),
        ([0, 0, 1], [-1, 0.11, 0.03], [0, 0.79, 0.25], 1.89),
        ([0, 0, -1], [1, 0.16, 0.1], [0, 0.79, 0.25], 1.89),
    ]
    rot = data["rotation"][i]
    center = data["origin"][i]
    for eye in ([1.3, 0.53, -1.5], [-1.5, 0.42, -1.18]):
        z = rot @ eye
        views.append((np.cross(rot[:, 1], z), z, center, 0.322))
    center = world["LeftMiddleProximal"][i, :3, 3]
    views.append(([1, 0, 0], [0.45, 0.05, 1.0], center, 0.25))
    views.append(([1, 0, 0], [0, 1.7, 0.45], prop.BED + [0, 0.055, 0], 0.48))
    for row, (right, front, center, width) in enumerate(views):
        local = indices
        if row in (3, 4, 5):
            side = "Right" if row != 5 else "Left"
            local = np.ascontiguousarray(
                np.vstack((indices[: len(faces)][arms[side]], indices[len(faces) :]))
            )
        tile = sk.tile(
            draw, xyz, normals, (None, local, color * 255), right, front, center, width
        )
        ImageDraw.Draw(tile).text((8, 6), f"f{i}", fill="white")
        sheet.paste(tile, (col * sk.W, row * sk.H))


def verify(doc, arr):
    """Undressed FK and all-key contact tests, with focused finger self checks."""
    from PIL import Image
    import motion430_skin as sk
    import motion430_fist as hand
    from scipy.spatial import cKDTree
    from collections import Counter

    def tool_hits(v, faces, labels, points, indices):
        # Vectorised broad phase in mm. Test both directions for strict crossings.
        a = v[faces]
        b = points[indices] * 1000
        ab = [x.min(1) for x in [a, b]]
        bb = [x.max(1) for x in [a, b]]
        center = [(lower + upper) / 2 for lower, upper in zip(ab, bb)]
        radius = [(upper - lower).max(1) / 2 for lower, upper in zip(ab, bb)]
        neighbors = cKDTree(center[0]).query_ball_point(
            center[1], radius[0].max() + radius[1] + 1e-6, p=np.inf
        )
        j = np.repeat(np.arange(len(b)), [len(row) for row in neighbors])
        if not len(j):
            return Counter()
        i = np.concatenate(neighbors).astype(int)
        ok = ((ab[0][i] <= bb[1][j]) & (ab[1][j] <= bb[0][i])).all(1)
        i, j = i[ok], j[ok]
        hit = hand.crossing(a[i], b[j]) | hand.crossing(b[j], a[i])
        return Counter(labels[x] for x in i[hit])

    from motion433_check import surface
    from motion449_check import order_all
    from scipy.spatial import ConvexHull
    from motion450_replace import tracks as unpack

    sample = [0, 32, 41, 57, 63, 73, 87, 96, 114]
    order, inv, _ = h.rig(doc, arr)
    order_all(doc, order)
    data = dict(np.load(OUT / (NAME + ".npz")))
    t, hips, q = unpack({NAME: data})[NAME]
    tracks = {(k, "rotation"): a for k, a in q.items()}
    tracks["Hips", "translation"] = hips
    world = h.pose(doc["nodes"], order, tracks, len(t))
    expected = dict(np.load(OUT / "world.npz"))
    err = max(np.max(np.abs(world[k][:, :3, 3] - v)) for k, v in expected.items())
    require(err < 1e-5, "FK mismatch")
    mat = world["RightHand"] @ data["mount"]
    me = max(
        np.max(abs(mat[:, :3, :3] - data["rotation"])),
        np.max(abs(mat[:, :3, 3] - data["origin"])),
    )
    require(me < 1e-5, "Mount error")
    drift = max(
        np.linalg.norm(world[s + k][:, :3, 3] - world[s + k][0, :3, 3], axis=1).max()
        for s in h.SIDES
        for k in ("Foot", "Toes")
    )
    require(drift < 1e-5, "Foot or toe drift")
    require(
        all(np.allclose(a[0], a[-1]) for a in list(q.values()) + [hips]),
        "Endpoint mismatch",
    )
    report = dict(
        name=NAME,
        keys=COUNT,
        channels=54,
        body_sha256=h.MODEL,
        max_fk_m=float(err),
        max_mount=float(me),
        planted_drift_m=float(drift),
        finger_self={},
        bottle_crossings={},
        plant_crossings={},
        water_crossings={},
        support={},
    )
    p = prop.geometry()
    bottle, col, idx = p["bottle"]
    plant, pcolor, pidx = p["plant"]
    plant = plant + data["plant_origin"]
    axis = data["axis"][:, 1]
    flow = slice(prop.START, prop.STOP + 1)
    impact = data["landing"]
    radial = np.linalg.norm((impact - prop.BED)[:, [0, 2]], axis=1)
    require(
        radial.max() < prop.SOIL_RADIUS
        and np.max(abs(impact[:, 1] - prop.SOIL)) < 1e-7,
        "Missed soil",
    )
    require(
        np.max(abs(data["line"][flow, 0] - data["lip"][flow])) < 1e-7, "Detached source"
    )
    require(np.allclose(data["line"][data["wet"], -1, 1], prop.SOIL), "Wet plane")
    report["flow"] = dict(
        release=[prop.START, prop.STOP],
        visible=np.flatnonzero(data["flow_visible"])[[0, -1]].tolist(),
        soil_contact=np.flatnonzero(data["wet"])[[0, -1]].tolist(),
        mouth_tilt_from_vertical_deg=np.degrees(np.arccos(axis[flow]))
        .round(2)[[0, np.argmin(axis[flow]), -1]]
        .tolist(),
        landing_from_center_mm=(np.array([radial.min(), radial.max()]) * 1000)
        .round(2)
        .tolist(),
        landing_to_stem_mm=(
            np.linalg.norm(impact - prop.BED - prop.STEM, axis=1) * 1000
        )
        .round(2)[[0, -1]]
        .tolist(),
    )
    draw = sk.renderer()
    sk.W = sk.H = 242
    sheet = Image.new("RGB", (len(sample) * sk.W, 7 * sk.H))
    groups, total, faces, labels = surface(doc, arr)
    names = ["LowerArm", "Hand"] + [d + link for d in h.DIGITS for link in h.LINKS]
    arms = {s: np.isin(labels, [s + name for name in names]) for s in h.SIDES}
    body = ~(
        arms["Left"]
        | arms["Right"]
        | np.isin(labels, [s + "UpperArm" for s in h.SIDES])
    )
    report["forearm_hand_crossings"] = {}
    closest = {s: [] for s in h.SIDES}
    for i in range(COUNT):
        v = hand.deform(
            groups, {k: a[i] @ inv[k] for k, a in world.items() if k in inv}, total
        )
        xyz = bottle @ mat[i, :3, :3].T + mat[i, :3, 3]
        if i in sample:
            render(
                draw,
                sheet,
                sample.index(i),
                i,
                world,
                faces,
                arms,
                v,
                data,
                (xyz, col, idx),
                (plant, pcolor, pidx),
            )
        tri = v[faces]
        lo, hi = tri.min(1), tri.max(1)
        tree = cKDTree(v[np.unique(faces[body])])
        for side in h.SIDES:
            indices = faces[arms[side]]
            close = v[np.unique(indices)]
            closest[side].append(float(tree.query(close)[0].min()))
            mask = body & ((lo <= close.max(0)) & (hi >= close.min(0))).all(1)
            if mask.any():
                cross = tool_hits(v, faces[mask], labels[mask], v / 1000, indices)
                if cross:
                    report["forearm_hand_crossings"][f"{i}_{side}"] = dict(cross)
        for tool, ind, key in [
            (xyz, idx, "bottle_crossings"),
            (plant, pidx, "plant_crossings"),
        ]:
            near = ((lo <= tool.max(0) * 1000) & (hi >= tool.min(0) * 1000)).all(1)
            if near.any():
                cross = tool_hits(v, faces[near], labels[near], tool, ind)
                if cross:
                    report[key][i] = dict(cross)
        if data["flow_visible"][i] and i > prop.START:
            stream, _, si = tube(data["line"][i])
            near = ((lo <= stream.max(0) * 1000) & (hi >= stream.min(0) * 1000)).all(1)
            if near.any() and tool_hits(v, faces[near], labels[near], stream, si):
                report["water_crossings"][i] = "skin"
            foliage = pidx[(plant[pidx, 1].max(1) > prop.SOIL + 1e-6)]
            if tool_hits(stream * 1000, si, ["water"] * len(si), plant, foliage):
                report["water_crossings"][i] = "foliage"
            if tool_hits(stream * 1000, si, ["water"] * len(si), xyz, idx):
                report["water_crossings"][i] = "bottle"
    report["nearest_arm_body_vertex_mm"] = {
        s: [int(np.argmin(x)), min(x)] for s, x in closest.items()
    }
    sheet.save(OUT.parent / (NAME + ".jpg"), quality=94)
    for side in h.SIDES:
        hf, hlabels, hgroups, pts = hand.surface(doc, arr, side)
        tool = np.linalg.inv(mat)
        transforms = {k: tool @ x @ inv[k] for k, x in world.items() if k in inv}
        planes = ConvexHull(
            bottle[np.isclose(np.abs(bottle[:, 1]), 0.057)] * 1000
        ).equations
        offsets = []
        self_hits = {}
        for i in range(COUNT):
            v = hand.deform(hgroups, {k: a[i] for k, a in transforms.items()}, len(pts))
            cross = hand.intersections(v, hf, hlabels, hand.candidates(v, hf))
            if cross:
                self_hits[i] = dict(cross)
            if side == "Right":
                tri = v[hf]
                sampled = np.stack(
                    [
                        *tri.transpose(1, 0, 2),
                        tri.mean(1),
                        *((tri + np.roll(tri, 1, 1)) * 0.5).transpose(1, 0, 2),
                    ]
                )
                signed = (sampled @ planes[:, :3].T + planes[:, 3]).max(2).min(0)
                offsets.append(
                    [
                        float(signed[np.array(hlabels) == d + "Distal"].min())
                        for d in h.DIGITS
                    ]
                )
        report["finger_self"][side] = self_hits
        if offsets:
            report["support"] = {
                k: [float(v.min()), float(v.max())]
                for k, v in zip(h.DIGITS, np.array(offsets).T)
            }
    report["max_local_step_deg"] = max(
        float(np.degrees((r[1:] * r[:-1].inv()).magnitude()).max())
        for r in map(R.from_quat, q.values())
    )
    (OUT.parent / "validation.json").write_text(
        json.dumps(report, allow_nan=False, indent=2), encoding="utf8"
    )
    print(report)
    require(
        not any(
            report[k]
            for k in [
                "forearm_hand_crossings",
                "water_crossings",
                "bottle_crossings",
                "plant_crossings",
            ]
        )
        and not any(report["finger_self"].values()),
        "Crossings",
    )


if __name__ == "__main__":
    raw, doc, arr = read(SOURCE)
    require(hashlib.sha256(raw).hexdigest() == h.MODEL, "Wrong source")
    solve(doc, arr)
    verify(doc, arr)
    print(json.loads((OUT / "events.json").read_bytes())["joint_ranges"])
    data = np.load(OUT / (NAME + ".npz"))
    print("lip", data["lip"][[0, 41, 57, 73, 86, 114]])
    print("landing", data["landing"].min(0), data["landing"].max(0))
