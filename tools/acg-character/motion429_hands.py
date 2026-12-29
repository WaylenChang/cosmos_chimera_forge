"""Audit unmodified Amemori 428 hand tracks and skin before player overlays."""

import csv
import json
import hashlib
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation, Slerp

from human_deformation import read, unit

BASE = Path(__file__).resolve().parents[2] / "Art/_incoming"
SRC = BASE / "astraArt18/fitting/cloth428"
OUT = BASE / "motion429/hands"
SIDES = ("Left", "Right")
DIGITS = ("Thumb", "Index", "Middle", "Ring", "Little")
LINKS = ("Proximal", "Intermediate", "Distal")
SLEEVE = "chr_sleeve_cycle"
PLAYER = "c3ebc5be8cebdb3325be7d399bc6447da04b28050fe6dca65331e5d09af65d39"
MODEL = "5867ebc7e16596991ba967f8510413f2dd4940fb8a4c0e0f379be0fa6a5cefe1"


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def sleeve():
    # studio.js 13094-13114, same ease and endpoints, double precision.
    t = np.arange(187)

    def ease(v):
        u = v.clip(0, 1)
        return u * u * (3 - 2 * u)

    f = ease((t - 18) / 60) - ease((t - 108) / 60)
    data = {}
    for name, a, b in json.loads((SRC / "original.json").read_bytes())["bones"]:
        delta = np.array(a) + f[:, None] * (np.array(b) - a)
        data[name, "translation"] = delta[:, :3]
        data[name, "scale"] = delta[:, 7:]
        data[name, "rotation"] = Slerp([0, 1], Rotation.from_quat([a[3:7], b[3:7]]))(
            f
        ).as_quat()
    return SLEEVE, t / 30, data


def clips(doc, array, wanted):
    for c in doc["animations"]:
        data = {}
        inputs = {s["input"] for s in c["samplers"]}
        check(len(inputs) == 1, "Expected shared key times")
        t = array(inputs.pop()).ravel()
        check(len(t) > 1 and np.all(np.diff(t) > 0), "Invalid grid")
        for ch in c["channels"]:
            target = ch["target"]
            name = doc["nodes"][target["node"]].get("name")
            if name not in wanted:
                continue
            key = name, target["path"]
            s = c["samplers"][ch["sampler"]]
            values = array(s["output"])
            check(
                key not in data
                and s.get("interpolation", "LINEAR") == "LINEAR"
                and len(values) == len(t)
                and np.isfinite(values).all(),
                f"Bad track {key}",
            )
            data[key] = values.astype(float)
        yield c["name"], t, data
    yield sleeve()


def rig(doc, array):
    (skin,) = doc["skins"]
    nodes = doc["nodes"]
    names = [nodes[i]["name"] for i in skin["joints"]]
    parents = {k: i for i, n in enumerate(nodes) for k in n.get("children", [])}
    order = {}

    def visit(i):
        name = nodes[i]["name"]
        if name in order:
            check(order[name][0] == i, "Duplicate name")
            return
        if i in parents:
            visit(parents[i])
        order[name] = (i, nodes[parents[i]]["name"] if i in parents else None)

    for side in SIDES:
        for d in DIGITS:
            visit(skin["joints"][names.index(side + d + "Distal")])
    inv = dict(
        zip(
            names,
            array(skin["inverseBindMatrices"])
            .reshape(-1, 4, 4)
            .transpose(0, 2, 1)
            .astype(float),
        )
    )
    check(len(inv) == len(names) == 276, "Rig changed")
    (mesh,) = [n for n in nodes if n.get("name") == "Fitting surface"]
    (prim,) = doc["meshes"][mesh["mesh"]]["primitives"]
    attrs = prim["attributes"]
    pos, weights, ids = (array(attrs[k]) for k in ("POSITION", "WEIGHTS_0", "JOINTS_0"))
    # Average the outermost 3 mm of each high-weight tip. Preserve all
    # skin influences, including calibration offsets between adjacent rays.
    patches = {}
    for side in SIDES:
        for d in DIGITS:
            name = side + d + "Distal"
            p = np.linalg.inv(inv[name])[:3, 3]
            axis = unit(p - np.linalg.inv(inv[side + d + "Intermediate"])[:3, 3])
            idx = np.where(((ids == names.index(name)) & (weights > 0.8)).any(1))[0]
            reach = (pos[idx] - p) @ axis
            idx = idx[reach >= reach.max() - 0.003]
            check(
                len(idx) > 1 and np.allclose(weights[idx].sum(1), 1, atol=1e-5),
                "Bad tip",
            )
            patch = {}
            for j in np.unique(ids[idx]):
                w = np.where(ids[idx] == j, weights[idx], 0.0).sum(1).astype(float)
                if np.any(w):
                    patch[names[j]] = (
                        inv[names[j]] @ np.r_[w @ pos[idx], w.sum()] / len(idx)
                    )
            patches[side + d] = patch
    return order, inv, patches


def pose(nodes, order, tracks, count):
    world = {}
    for name, (i, parent) in order.items():
        n = nodes[i]
        check("matrix" not in n, "Unexpected matrix")

        def sample(path, default):
            return tracks.get(
                (name, path),
                np.broadcast_to(n.get(path, default), (count, len(default))),
            )

        rot = sample("rotation", [0, 0, 0, 1])
        check(
            np.max(abs(np.linalg.norm(rot, axis=1) - 1)) < 0.001, "Invalid quaternion"
        )
        a = np.zeros((count, 4, 4))
        a[:, 3, 3] = 1
        a[:, :3, 3] = sample("translation", [0, 0, 0])
        scale = sample("scale", [1, 1, 1])
        check(np.min(scale) > 0, "Negative or zero scale")
        a[:, :3, :3] = Rotation.from_quat(rot).as_matrix() * scale[:, None, :]
        world[name] = world[parent] @ a if parent else a
    return world


def degrees(q):
    return np.degrees(q.magnitude())


def angular_metrics(rot):
    delta = degrees(rot[1:] * rot[:-1].inv())
    return float(delta.max()), int(delta.argmax() + 1)


def motion_span(track):
    if track is None:
        return "absent"
    # Compare all keys for tracks only when a first-key comparison
    # cannot resolve the 0.01 degree threshold.
    q = unit(track)
    eps = np.cos(np.deg2rad(0.01) / 2)
    if np.min(abs(q @ q[0])) < eps or np.min(abs(q @ q.T)) < eps:
        return "active"
    return "constant"


def measure(name, t, tracks, world, order, inv, patches, out):
    rows = []
    for side, sign in zip(SIDES, (1, -1)):
        hand = side + "Hand"
        # Map deformed world points back into the T-pose wrist frame.
        unpose = np.linalg.inv(inv[hand]) @ np.linalg.inv(world[hand])
        origin = np.linalg.inv(inv[hand])[:3, 3]

        def in_palm(x):
            return ((unpose @ x[..., None])[:, :3, 0] - origin) * [
                sign * 1000,
                -1000,
                1000,
            ]

        tips = {}
        for d in DIGITS:
            tip = sum(world[k] @ v for k, v in patches[side + d].items())
            tips[d] = in_palm(tip)
            out[side + d + "_palm_mm"] = tips[d]
            out[side + d + "_world_mm"] = tip[:, :3] * 1000
        info = dict(clip=name, side=side, keys=len(t), duration_s=float(t[-1]))
        for bone, label in ((hand, "wrist"), (side + "LowerArm", "forearm")):
            parent = order[bone][1]
            # Relative deformation in the bind basis. Twist is about
            # anatomical distal X, not the GLB bone's local X.
            rel = np.linalg.inv(world[parent] @ inv[parent]) @ (world[bone] @ inv[bone])
            r = Rotation.from_matrix(rel[:, :3, :3])
            q = r.as_quat(canonical=True)
            twist = np.degrees(2 * np.arctan2(q[:, 0] * sign, q[:, 3]))
            info[label + "_twist_abs_deg"] = float(abs(twist).max())
            info[label + "_twist_key"] = int(abs(twist).argmax())
            info[label + "_step_deg"], info[label + "_step_key"] = angular_metrics(r)
            info[label + "_swing_deg"] = float(
                np.degrees(np.arccos(r.as_matrix()[:, 0, 0].clip(-1, 1))).max()
            )
            out[side + label + "_twist_deg"] = twist
        info["thumb_index_min_mm"] = float(
            np.linalg.norm(tips["Thumb"] - tips["Index"], axis=1).min()
        )
        info["thumb_little_min_mm"] = float(
            np.linalg.norm(tips["Thumb"] - tips["Little"], axis=1).min()
        )
        info["radial_order_min_mm"] = float(
            np.min(
                -np.diff(np.stack([tips[d][:, 2] for d in DIGITS[1:]], axis=1), axis=1)
            )
        )
        for d in DIGITS:
            states = []
            bends = []
            for link in LINKS:
                k = side + d + link
                states.append(motion_span(tracks.get((k, "rotation"))))
                # Compare joint deformation in the moving parent basis.
                # Positive means the distal axis rotates toward the palm.
                parent = order[k][1]
                m = np.linalg.inv(world[parent] @ inv[parent]) @ (world[k] @ inv[k])
                bends.append(np.degrees(np.arctan2(-sign * m[:, 1, 0], m[:, 0, 0])))
            angles = np.stack(bends, axis=1)
            out[side + d + "_bend_deg"] = angles
            for i, link in enumerate(LINKS):
                info[f"{d}_{link}_min_deg"] = float(angles[:, i].min())
                info[f"{d}_{link}_max_deg"] = float(angles[:, i].max())
            info[d + "_track"] = "/".join(states)
            for j, label in enumerate(("distal", "palmar", "radial")):
                info[d + "_" + label + "_min_mm"] = float(tips[d][:, j].min())
                info[d + "_" + label + "_max_mm"] = float(tips[d][:, j].max())
            info[d + "_dorsal_key"] = int(tips[d][:, 1].argmin())
        rows.append(info)
    return rows


def main():
    pins = json.loads((SRC / "428.json").read_bytes())["inputs"]
    raw, doc, array = read(SRC / "amemori_sumiha.glb")
    check(
        hashlib.sha256(raw).hexdigest() == MODEL == pins["amemori_sumiha.glb"],
        "Wrong model",
    )
    for f in ("studio.js", "original.json"):
        check(
            hashlib.sha256((SRC / f).read_bytes()).hexdigest() == pins[f],
            "Changed player",
        )
    check(pins["studio.js"] == PLAYER, "Wrong revision")
    order, inv, patches = rig(doc, array)
    bind = pose(doc["nodes"], order, {}, 1)
    bind_error = max(abs(bind[k] @ inv[k] - np.eye(4)).max() for k in order)
    check(bind_error < 1e-5, f"Bind error {bind_error}")
    rows, seen, trajectories = [], set(), {}
    for name, t, tracks in clips(doc, array, order):
        check(name not in seen, "Duplicate clip")
        seen.add(name)
        world = pose(doc["nodes"], order, tracks, len(t))
        out = dict(seconds=t)
        rows.extend(measure(name, t, tracks, world, order, inv, patches, out))
        for k, v in out.items():
            check(np.isfinite(v).all(), "Nonfinite output")
            trajectories[name + "/" + k] = v
    check(len(seen) == 159 and len(rows) == 318, "Incomplete inventory")
    for r in rows:
        flags = []
        for region, step in (("wrist", 30), ("forearm", 45)):
            if r[region + "_twist_abs_deg"] > 120:
                flags.append(region + "_twist")
            if r[region + "_step_deg"] > step:
                flags.append(region + "_step")
        if not any("active" in r[d + "_track"] for d in DIGITS):
            flags.append("static_digits")
        if "unarmed_fist" in r["clip"] and r["Index_distal_min_mm"] > 100:
            flags.append("check_fist_closure")
        r["review"] = "|".join(flags) or "unreviewed"
    OUT.mkdir(exist_ok=True, parents=True)
    with (OUT / "hands.csv").open("w", encoding="utf8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0])
        w.writeheader()
        for row in rows:
            w.writerow(
                {k: round(v, 5) if isinstance(v, float) else v for k, v in row.items()}
            )
    np.savez_compressed(OUT / "tracks.npz", **trajectories)
    print(
        "Clips",
        len(seen),
        "keys",
        sum(r["keys"] for r in rows[::2]),
        "bind error",
        bind_error,
    )


if __name__ == "__main__":
    main()
