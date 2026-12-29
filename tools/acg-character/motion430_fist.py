"""Fresh bind-space bare-knuckle hand pose. Preserve original body and timestamps."""

from collections import Counter
from hashlib import sha256
import json

import numpy as np
from scipy.spatial.transform import Rotation as R
from scipy.spatial import cKDTree
from human_deformation import read, unit
import motion429_hands as h

SOURCE = h.BASE / "astraArt18/fitting/motion429/amemori_sumiha.glb"
OUT = h.BASE / "motion430/fist"
ACTIONS = {"chr_atk_unarmed_fist_" + k for k in ("dash", "front", "sweep")} | {
    "chr_wpn_unarmed_fist_block",
    "chr_wpn_unarmed_fist_idle",
}
CURL = {
    "Index": (51, 70, 65),
    "Middle": (59, 74, 65),
    "Ring": (59, 74, 65),
    "Little": (61, 72, 66),
}
THUMB = ((8, 25, 11), (15, 19, -4), (9, 8, -11))


def hand_pose(side, inv, curl=CURL, thumb=THUMB):
    sign = 1 if side == "Left" else -1
    basis = np.diag([sign, -1.0, 1.0])
    bind = {k: np.linalg.inv(v) for k, v in inv.items()}
    result = {}
    for d in h.DIGITS:
        parent = side + "Hand"
        previous = np.eye(3)
        for j, link in enumerate(h.LINKS):
            bone = side + d + link
            if d == "Thumb":
                start = bind[bone][:3, 3]
                end = (
                    bind[side + d + h.LINKS[j + 1]][:3, 3]
                    if j < 2
                    else start + basis @ np.array([0.0115, 0.002, 0.0075])
                )
                # Aim consecutive thumb rays across the outside of the folded fingers.
                ray = previous @ (basis @ (end - start))
                move = R.align_vectors(unit(thumb[j]), unit(ray))[0].as_matrix()
                following = move @ previous
                move = previous.T @ following
                previous = following
            else:
                move = R.from_euler("z", curl[d][j], degrees=True).as_matrix()
            rot = inv[parent][:3, :3] @ basis @ move @ basis @ bind[bone][:3, :3]
            result[bone] = R.from_matrix(rot).as_quat()
            parent = bone
    return result


def solve(doc, arr):
    _, inv, _ = h.rig(doc, arr)
    rotations = {k: v for side in h.SIDES for k, v in hand_pose(side, inv).items()}
    output = {}
    for c in doc["animations"]:
        name = c["name"]
        if name not in ACTIONS:
            continue
        out = {}
        for ch in c["channels"]:
            t = ch["target"]
            k = doc["nodes"][t["node"]].get("name")
            if k in rotations and t["path"] == "rotation":
                sampler = c["samplers"][ch["sampler"]]
                n = len(arr(sampler["input"]))
                h.check(
                    k not in out and len(arr(sampler["output"])) == n, "Invalid track"
                )
                out[k] = np.tile(rotations[k], (n, 1)).astype("<f4")
        h.check(
            set(out) == set(rotations) and name not in output,
            "Incomplete hand channels",
        )
        output[name] = out
    h.check(set(output) == ACTIONS, "Wrong clip set")
    return output


def surface(doc, arr, side):
    (skin,) = doc["skins"]
    names = [doc["nodes"][i]["name"] for i in skin["joints"]]
    (mesh,) = [n for n in doc["nodes"] if n.get("name") == "Fitting surface"]
    (prim,) = doc["meshes"][mesh["mesh"]]["primitives"]
    w, j, x = [
        arr(prim["attributes"][k]) for k in ("WEIGHTS_0", "JOINTS_0", "POSITION")
    ]
    owner = j[np.arange(len(w)), w.argmax(1)]
    labels = np.array([k[len(side) :] if k.startswith(side) else "" for k in names])
    hand = np.isin(
        labels[owner], ["Hand"] + [d + link for d in h.DIGITS for link in h.LINKS]
    )
    tri = arr(prim["indices"]).reshape(-1, 3)
    tri = tri[hand[tri].all(1)]
    ids, faces = np.unique(tri, return_inverse=True)
    faces = faces.reshape(-1, 3)
    # Keep all four skin weights for each selected vertex.
    groups = {}
    for b in np.unique(j[ids]):
        wj = np.where(j[ids] == b, w[ids], 0.0).sum(1)
        if np.any(wj):
            sub = np.where(wj > 0)[0]
            groups[names[b]] = (
                sub,
                wj[sub, None] * np.column_stack((x[ids[sub]], np.ones(len(sub)))),
            )
    face_labels = []
    for a, b, c in labels[owner[ids]][faces]:
        face_labels.append(b if b == c else a)
    return faces, face_labels, groups, x[ids] * 1000


def deform(groups, transforms, total):
    result = np.zeros((total, 3))
    for key, (sub, pts) in groups.items():
        result[sub] += pts @ transforms[key][:3].T
    return result * 1000


def dot(a, b):
    return (a * b).sum(1)


def crossing(a, b):
    # Both segment directions tested by the caller. Exclude tangencies and shared edges.
    e1, e2 = b[:, 1] - b[:, 0], b[:, 2] - b[:, 0]
    hit = np.zeros(len(a), bool)
    for j in (0, 1, 2):
        d = a[:, j] - a[:, j - 1]
        v = a[:, j - 1] - b[:, 0]
        p = np.cross(d, e2)
        q = np.cross(v, e1)
        det = dot(p, e1)
        f = np.divide(1, det, where=abs(det) > 1e-10, out=np.zeros_like(det))
        u = dot(v, p) * f
        w = dot(d, q) * f
        t = dot(e2, q) * f
        hit |= (
            (u > 1e-7) & (w > 1e-7) & (u + w < 1 - 1e-7) & (t > 1e-7) & (t < 1 - 1e-7)
        )
    return hit


def candidates(points, faces, pad=0.001):
    tri = points[faces]
    lo, hi = tri.min(1), tri.max(1)
    c = (lo + hi) * 0.5
    radius = np.max((hi - lo) * 0.5, axis=1) + pad
    tree = cKDTree(c)
    pairs = []
    # The larger box always sees its smaller partner within twice its own radius.
    for i, neighbors in enumerate(tree.query_ball_point(c, 2 * radius, p=np.inf)):
        pairs.extend((i, j) for j in neighbors if j != i)
    ij = np.unique(np.sort(np.array(pairs), axis=1), axis=0)
    i, j = ij.T
    keep = ((hi[i] + 2 * pad >= lo[j]) & (hi[j] + 2 * pad >= lo[i])).all(1)
    i, j = i[keep], j[keep]
    keep = ~(faces[i, :, None] == faces[j, None, :]).any((1, 2))
    return i[keep], j[keep]


def intersections(points, faces, labels, ij):
    i, j = ij
    a, b = points[faces[i]], points[faces[j]]
    hit = crossing(a, b) | crossing(b, a)
    return Counter(
        "/".join(sorted([labels[p], labels[q]])) for p, q in zip(i[hit], j[hit])
    )


def verify():
    raw, doc, arr = read(SOURCE)
    digest = sha256(raw).hexdigest()
    h.check(
        digest == "c44458e8d0528a59d214ee69a5ee3e1bb5473ad7d670db5ba77f525ea9c75c3c",
        "Wrong source",
    )
    order, inv, patches = h.rig(doc, arr)
    solution = solve(doc, arr)
    data = {}
    cache = {}
    report = dict(source_sha256=digest, clips={}, skin={})
    for side in h.SIDES:
        faces, labels, groups, pts = surface(doc, arr, side)
        data[side] = (faces, labels, groups, pts)
    for name, t, tracks in h.clips(doc, arr, order):
        if name not in solution:
            continue
        for k, q in solution[name].items():
            tracks[k, "rotation"] = q
        world = h.pose(doc["nodes"], order, tracks, len(t))
        rows = {}
        for side, sign in zip(h.SIDES, (1, -1)):
            hand = side + "Hand"
            origin = np.linalg.inv(inv[hand])[:3, 3]
            unpose = np.linalg.inv(inv[hand]) @ np.linalg.inv(world[hand])
            info = rows[side] = {}
            for k in ("Hand", "LowerArm"):
                r = R.from_quat(tracks[side + k, "rotation"])
                step, i = h.angular_metrics(r)
                info[k] = dict(local_step_deg=step, key=i, seconds=float(t[i]))
            for d in h.DIGITS:
                tip = sum(world[k] @ v for k, v in patches[side + d].items())
                xyz = ((unpose @ tip[..., None])[:, :3, 0] - origin) * [
                    sign * 1000,
                    -1000,
                    1000,
                ]
                info[d] = xyz[0].round(3).tolist()
                h.check(np.max(abs(xyz - xyz[0])) < 0.001, "Tip drift")
            faces, labels, groups, pts = data[side]
            mats = {k: unpose @ world[k] @ inv[k] for k in groups}
            if side not in report["skin"]:
                transforms = {k: v[0] for k, v in mats.items()}
                q = deform(groups, transforms, len(pts))
                cache[side] = (q, candidates(q, faces))
                report["skin"][side] = dict(
                    triangles=len(faces),
                    vertices=len(q),
                    crossings={},
                    keys=0,
                    max_delta_mm=0,
                )
            skin = report["skin"][side]
            control, ij = cache[side]
            tips = [info[k] for k in h.DIGITS]
            h.check(
                tips[0][1] > max(p[1] for p in tips[1:])
                and max(p[0] for p in tips[1:]) < 61,
                "Thumb or finger placement",
            )
            for frame in range(len(t)):
                posed = deform(groups, {k: v[frame] for k, v in mats.items()}, len(pts))
                change = float(np.max(np.abs(posed - control)))
                h.check(change < 0.001, "Rebuild triangle broad phase")
                skin["max_delta_mm"] = max(skin["max_delta_mm"], change)
                skin["keys"] += 1
                crossed = intersections(posed, faces, labels, ij)
                if crossed:
                    skin["crossings"][f"{name}/{frame}"] = crossed
            # Hand transforms are fixed in palm space. Include wrist boundary skin.
            shift = max(np.max(np.abs(v - v[0])) for v in mats.values())
            info["matrix_change"] = float(shift)
        report["clips"][name] = dict(keys=len(t), sides=rows)
    print(report["skin"], flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "check.json").write_text(
        json.dumps(report, indent=2, allow_nan=False), encoding="utf8"
    )
    h.check(
        not any(s["crossings"] for s in report["skin"].values()), "Finger intersection"
    )


if __name__ == "__main__":
    verify()
