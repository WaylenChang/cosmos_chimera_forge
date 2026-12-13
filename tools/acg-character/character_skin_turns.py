"""Locate parent/child half-turns worth replaying with Blender Preserve Volume.

glTF skinning is linear. This screen uses its inverse binds and shared vertex
weights to locate risks in a related dual-quaternion rig, not to certify poses.
"""
import argparse
from collections import defaultdict
import json
from pathlib import Path

import numpy as np

from character_timeline import _block, _item, _rows, mapped_glb


def bind_rotation(parent_inverse, child_inverse):
    for matrix in (parent_inverse, child_inverse):
        if (np.shape(matrix) != (4, 4) or not np.isfinite(matrix).all()
                or not np.allclose(matrix[3], [0, 0, 0, 1])):
            raise ValueError("invalid inverse bind")
    # The parent world transform cancels when comparing two skin transforms.
    rotation = (parent_inverse @ np.linalg.inv(child_inverse))[:3, :3]
    if (not np.allclose(rotation.T @ rotation, np.eye(3), atol=1e-4)
            or not np.isclose(np.linalg.det(rotation), 1., atol=1e-4)):
        raise ValueError("non-rigid relative bind")
    # Recover xyzw using the column with the largest diagonal for stability.
    a = np.empty((4, 4))
    tr = np.trace(rotation)
    a[:3, :3] = rotation + rotation.T + (1-tr)*np.eye(3)
    a[:3, 3] = a[3, :3] = [rotation[2, 1]-rotation[1, 2],
                            rotation[0, 2]-rotation[2, 0],
                            rotation[1, 0]-rotation[0, 1]]
    a[3, 3] = tr+1
    q = a[:, np.argmax(a.diagonal())]
    return q / np.linalg.norm(q)


def crossing_windows(times, rotations, bind):
    times = np.asarray(times, dtype=float)
    q = np.asarray(rotations, dtype=float)
    if (times.ndim != 1 or not len(times) or q.shape != (len(times), 4)
            or not np.isfinite(times).all() or not np.isfinite(q).all()
            or np.any(np.diff(times) <= 0)):
        raise ValueError("invalid quaternion timeline")
    norms = np.linalg.norm(q, axis=1)
    if min(norms) < 1e-8:
        raise ValueError("zero quaternion")
    q = q / norms[:, None]
    # Sign changes in the stored keys do not imply rotation through a half-turn.
    local = (q[:-1]*q[1:]).sum(1)
    dots = q @ bind
    hits = ((dots[:-1]*dots[1:]*np.sign(local) < 0)
            | (np.abs(dots[:-1]) <= 1e-7) | (np.abs(dots[1:]) <= 1e-7)
            | (np.abs(local) <= 1e-7))
    return [[float(times[i]), float(times[i+1])] for i in np.flatnonzero(hits)]


def blended(doc, buf, primitive, joints):
    arrays = []
    for key, fmt in (("JOINTS_0", {5121: "4B", 5123: "4H"}), ("WEIGHTS_0", {5126: "4f"})):
        a = _item(doc["accessors"], primitive["attributes"][key])
        if (a["type"] != "VEC4" or a["componentType"] not in fmt or a.get("normalized")
                or "sparse" in a):
            raise ValueError(f"unsupported {key} layout")
        arrays.append(np.asarray(_block(doc, buf, a, a["count"], fmt[a["componentType"]])))
    ids, weights = arrays
    if (ids.shape != weights.shape or not np.isfinite(weights).all()
            or np.any(weights < 0) or np.any(ids >= len(joints))):
        raise ValueError("invalid skin attributes")
    if "JOINTS_1" in primitive["attributes"] or "WEIGHTS_1" in primitive["attributes"]:
        raise ValueError("more than four influences")
    parent = {c: p for p in joints for c in doc["nodes"][p].get("children", [])}
    paired = set()
    for i in range(4):
        for j in range(i):
            valid = (weights[:, i] > 0) & (weights[:, j] > 0)
            for value in np.unique(ids[valid, i]*len(joints)+ids[valid, j]):
                left, right = divmod(int(value), len(joints))
                p, c = joints[left], joints[right]
                if parent.get(c) == p:
                    paired.add((p, c))
                if parent.get(p) == c:
                    paired.add((c, p))
    return paired


def audit(doc, buf):
    nodes = doc["nodes"]
    pairs = defaultdict(set)
    seen, skipped = set(), []
    for node in nodes:
        if "skin" not in node or "mesh" not in node:
            continue
        skin_id = node["skin"]
        skin = _item(doc["skins"], skin_id)
        meshes = {node["mesh"], *node.get("extras", {}).get("wardrobeMeshes", [])}
        for mesh in meshes:
            if (mesh, skin_id) in seen:
                continue
            seen.add((mesh, skin_id))
            for i, p in enumerate(_item(doc["meshes"], mesh)["primitives"]):
                try:
                    for a, b in sorted(blended(doc, buf, p, skin["joints"])):
                        pairs[skin_id, a, b].add(mesh)
                except (KeyError, ValueError) as exc:
                    skipped.append(dict(mesh=mesh, primitive=i, reason=str(exc)))
    by_node, matrices = defaultdict(list), {}
    for (skin_id, p, c), meshes in pairs.items():
        skin = doc["skins"][skin_id]
        if "inverseBindMatrices" not in skin:
            matrices.setdefault(skin_id, dict.fromkeys(skin["joints"], np.eye(4)))
        if skin_id not in matrices:
            acc = _item(doc["accessors"], skin["inverseBindMatrices"])
            if (acc["type"] != "MAT4" or acc["componentType"] != 5126
                    or acc["count"] != len(skin["joints"]) or "sparse" in acc):
                raise ValueError("unsupported inverse bind layout")
            rows = _block(doc, buf, acc, acc["count"], "16f")
            matrices[skin_id] = dict(zip(skin["joints"], np.asarray(rows).reshape(-1, 4, 4).transpose(0, 2, 1)))
        inv = matrices[skin_id]
        try:
            bind = bind_rotation(inv[p], inv[c])
        except (np.linalg.LinAlgError, ValueError) as exc:
            skipped.append(dict(skin=skin_id, parent=p, child=c, reason=str(exc)))
            continue
        by_node[c].append((skin_id, p, bind, sorted(meshes)))
    if not by_node:
        skipped.append(dict(reason="no usable weighted parent/child pairs"))
    results = []
    fixed_steps = 0
    variable_steps = 0
    for animation in doc["animations"]:
        hits, checked = [], 0
        for ch in animation["channels"]:
            target = ch["target"]
            c = target.get("node")
            if target["path"] != "rotation" or c not in by_node:
                continue
            sp = _item(animation["samplers"], ch["sampler"])
            mode = sp.get("interpolation", "LINEAR")
            t = [r[0] for r in _rows(doc, buf, sp["input"], "SCALAR")]
            q = _rows(doc, buf, sp["output"], "VEC4")
            if mode == "STEP":
                # A held pose has no continuous transition between rotation keys.
                crossing_windows(t, q, np.array([0., 0., 0., 1.]))
                a = np.asarray(q)
                if np.all((a == a[0]).all(1) | (a == -a[0]).all(1)):
                    fixed_steps += 1
                    continue
                # For a step sampler this brackets a change, not an interpolated pose.
                variable_steps += 1
            if mode not in ("LINEAR", "STEP"):
                skipped.append(dict(clip=animation["name"], node=c, reason=mode))
                continue
            for skin_id, p, bind, meshes in by_node[c]:
                checked += 1
                windows = crossing_windows(t, q, bind)
                if windows:
                    hits.append(dict(parent=nodes[p].get("name", p), child=nodes[c].get("name", c),
                                     skin=skin_id, meshes=meshes, interpolation=mode, intervals_s=windows))
        results.append(dict(clip=animation["name"], checked=checked, hits=hits))
    return dict(pairs=len(pairs), fixed_steps=fixed_steps, variable_steps=variable_steps, skipped=skipped, clips=results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    with mapped_glb(args.source) as (model, digest, binary):
        report = audit(model, binary)
    with args.report.open("x", encoding="utf8") as f:
        json.dump(dict(source_sha256=digest, **report), f, indent=1, ensure_ascii=False)
    print("pairs", report["pairs"], "flagged clips", sum(bool(x["hits"]) for x in report["clips"]),
          "skipped", len(report["skipped"]))
