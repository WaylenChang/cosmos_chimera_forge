"""Two independent skin grips on the project WoodAxe, in tool coordinates."""

from hashlib import sha256
import json
from collections import Counter

import numpy as np
from scipy.spatial.transform import Rotation as R
from scipy.spatial import ConvexHull
from human_deformation import read
import motion429_hands as h
import motion430_fist as fist

TOOL = h.BASE / "release-room/routes/media/WoodAxe.glb"
OUT = h.BASE / "motion430/axe"
TURN = np.diag([-1.0, 1.0, -1.0])
LEVELS = {"Left": 0.100, "Right": 0.235}
GRIP = (66.0, 38.5)
CURL = {
    "Index": (35, 50, 47),
    "Middle": (36.5, 54, 50),
    "Ring": (35, 50, 47),
    "Little": (26.5, 50, 46),
}
THUMB = {
    "Left": ((-7, 25, 8), (18, 22, -9), (14, 0, -7)),
    "Right": ((-6, 25, 8), (17, 22, -9), (13, 3, -7)),
}


def pose_grip(side, inv):
    # The shaft tapers toward the head, so the upper hand closes further.
    curl = {
        d: (a + (0.52 if side == "Right" else 0), b, c) for d, (a, b, c) in CURL.items()
    }
    return fist.hand_pose(side, inv, curl, THUMB[side])


def geometry():
    raw, g, a = read(TOOL)
    h.check(
        sha256(raw).hexdigest()
        == "44f8ec7aeb60276afff41fd5ece8493097a5afdb5518adf78ec5178741aeeca5",
        "Axe drift",
    )
    prim = g["meshes"][0]["primitives"][0]
    p = a(prim["attributes"]["POSITION"])
    p[:] = p @ TURN
    p[:, 1] -= p[:, 1].min()
    normal = a(prim["attributes"]["NORMAL"])
    normal[:] = normal @ TURN
    for key in ("POSITION", "NORMAL"):
        acc = g["accessors"][prim["attributes"][key]]
        array = a(prim["attributes"][key])
        for k, v in (("min", array.min(0)), ("max", array.max(0))):
            if k in acc:
                acc[k] = v.tolist()
    return raw, g, p.astype(float), a(prim["indices"]).reshape(-1, 3)


def station(points, side, grip=GRIP, level=None):
    # Recover the two handle stations from the actual end caps.
    # Individual triangles may repeat a center vertex. Use extreme midpoints.
    bottom, top = [
        (np.min(a, 0) + np.max(a, 0)) / 2 for a in (points[60:90], points[90:120])
    ]
    y = LEVELS[side] if level is None else level
    h.check(0.085 <= y <= 0.315, "Outside the lower grip zone")
    radial = (top - bottom) / np.linalg.norm(top - bottom)
    outward = np.array([1.0, 0.0, 0.0])
    distal = np.cross(outward, radial)
    sign = 1 if side == "Left" else -1
    frame = np.column_stack([sign * distal, sign * outward, radial])
    core = bottom + (y - bottom[1]) * radial / radial[1]
    wrist = core - distal * grip[0] / 1000 + sign * outward * grip[1] / 1000
    return wrist, frame


def solve(doc, arr):
    _, inv, _ = h.rig(doc, arr)
    _, _, points, _ = geometry()
    cutting = points[points[:, 2] > points[:, 2].max() - 0.00001]
    edge = (cutting.min(0) + cutting.max(0)) / 2
    out = dict(
        edge=edge, axis=np.array([0.0, 1.0, 0.0]), blade=np.array([0.0, 0.0, 1.0])
    )
    for side in h.SIDES:
        wrist, frame = station(points, side)
        fingers = pose_grip(side, inv)
        out[side] = dict(
            wrist=wrist,
            rotation=R.from_matrix(
                frame @ np.linalg.inv(inv[side + "Hand"])[:3, :3]
            ).as_matrix(),
            fingers=fingers,
        )
    return out


def save_mesh(raw, doc):
    import struct

    offset = struct.unpack_from("<I", raw, 12)[0]
    tail = raw[20 + offset :]
    head = json.dumps(doc, separators=(",", ":")).encode()
    head += b" " * (-len(head) % 4)
    glb = (
        struct.pack(
            "<5I", 0x46546C67, 2, 20 + len(head) + len(tail), len(head), 0x4E4F534A
        )
        + head
        + tail
    )
    OUT.mkdir(exist_ok=True, parents=True)
    (OUT / "axe.glb").write_bytes(glb)


def evaluate(doc, arr, side):
    order, inv, _ = h.rig(doc, arr)
    _, _, points, _ = geometry()
    wrist, frame = station(points, side)
    faces, labels, groups, pts = fist.surface(doc, arr, side)
    tr = {(k, "rotation"): q[None, :] for k, q in pose_grip(side, inv).items()}
    world = h.pose(doc["nodes"], order, tr, 1)
    ts = {k: m[0] @ inv[k] for k, m in world.items()}
    q = fist.deform(groups, ts, len(pts))
    origin = np.linalg.inv(inv[side + "Hand"])[:3, 3]
    v = (q - origin * 1000) @ frame.T + wrist * 1000
    planes = ConvexHull(points[:120] * 1000).equations
    planes = np.unique(np.round(planes, 7), axis=0)
    dist = (v @ planes[:, :3].T + planes[:, 3]).max(1)
    # Samples of the faceted handle plane offsets near each distal link.
    # A plane offset is a proximity diagnostic, not exact surface distance.
    tri = v[faces]
    sampled = np.stack(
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
    bounds = (sampled @ planes[:, :3].T + planes[:, 3]).max(2).min(0)
    by_label = {
        k: float(bounds[np.array(labels) == k].min())
        for k in ["Hand"] + [d + "Distal" for d in h.DIGITS]
    }
    return v, faces, labels, dist, by_label


def tool_hits(v, faces, labels, points, indices):
    a = v[faces]
    b = points[indices] * 1000
    lo, hi = a.min(1), a.max(1)
    hits = Counter()
    for tri in b:
        selected = np.where(((lo <= tri.max(0)) & (hi >= tri.min(0))).all(1))[0]
        if not len(selected):
            continue
        q = a[selected]
        p = np.broadcast_to(tri, q.shape)
        crossed = fist.crossing(p, q) | fist.crossing(q, p)
        hits.update(labels[i] for i in selected[crossed])
    return hits


def verify():
    raw, doc, arr = read(h.SRC / "amemori_sumiha.glb")
    h.check(sha256(raw).hexdigest() == h.MODEL, "Expected the 428 control")
    buffer, g, p, idx = geometry()
    saved = OUT / "axe.glb"
    if not saved.exists():
        save_mesh(buffer, g)
    _, loaded, a = read(saved)
    pos = a(loaded["meshes"][0]["primitives"][0]["attributes"]["POSITION"])
    h.check(np.array_equal(pos, p), "Stale mesh")
    output = solve(doc, arr)
    report = dict(
        model=h.MODEL,
        source_sha256=sha256(TOOL.read_bytes()).hexdigest(),
        mesh_sha256=sha256(saved.read_bytes()).hexdigest(),
        geometry="metres, butt at origin, shaft +Y, working edge +Z",
        reference="motion430/video/strokes.jpg, frames 704 and 708. Spacing and individual wrist roll are design assumptions.",
        limits="Isolated 428 bind skin with neutral wrist. No full arm solver, dynamic contact, gloves or equipment overlays included.",
        source_to_tool_translation_m=[0.0, 0.2703906297683716, 0.0],
        source_to_tool_rotation=TURN.tolist(),
        edge=output["edge"].tolist(),
        hands={},
    )
    for side in h.SIDES:
        result = output[side]
        h.check(
            len(result["fingers"]) == 15
            and abs(np.linalg.det(result["rotation"]) - 1) < 1e-6,
            "Grip handedness",
        )
        vertices, faces, labels, dist, by_label = evaluate(doc, arr, side)
        crossings = tool_hits(vertices, faces, labels, p, idx)
        self_hits = fist.intersections(
            vertices, faces, labels, fist.candidates(vertices, faces)
        )
        h.check(not crossings and not self_hits and dist.min() > 0, "Interpenetration")
        axis = result["rotation"] @ np.array([0.0, 0.188, -0.006])
        hand = dict(
            wrist_m=result["wrist"].tolist(),
            rotation=result["rotation"].tolist(),
            neutral_elbow_to_wrist_unit=(axis / np.linalg.norm(axis)).tolist(),
            skin_triangles=len(faces),
            tool_triangles=len(idx),
            tool_crossings=crossings,
            self_crossings=self_hits,
            min_handle_support_offset_mm=by_label,
            fingers_local_xyzw={k: q.tolist() for k, q in result["fingers"].items()},
        )
        report["hands"][side] = hand
        print(side, hand["wrist_m"], by_label, flush=True)
    (OUT / "check.json").write_text(
        json.dumps(report, indent=2, allow_nan=False), encoding="utf8"
    )


if __name__ == "__main__":
    verify()
