"""Derive the target from inverse binds only. No animation keys enter the fit."""

import csv
import json
from collections import defaultdict
from hashlib import sha256
from pathlib import Path

import numpy as np
from human_deformation import read

HOME = Path(__file__).resolve().parents[2] / "Art/_incoming"
OUT = HOME / "motion429"
ROOM = HOME / "astraArt18/fitting/cloth428"
SHA = "5867ebc7e16596991ba967f8510413f2dd4940fb8a4c0e0f379be0fa6a5cefe1"
SIDES = ["Left", "Right"]
DIGITS = ["Thumb", "Index", "Middle", "Ring", "Little"]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def profile():
    raw, doc, arr = read(ROOM / "amemori_sumiha.glb")
    require(sha256(raw).hexdigest() == SHA, "Unexpected target")
    (skin,) = doc["skins"]
    joints = skin["joints"]
    nodes = doc["nodes"]
    by_index = {i: nodes[i]["name"] for i in joints}
    parent = {c: i for i, n in enumerate(nodes) for c in n.get("children", [])}
    matrices = (
        arr(skin["inverseBindMatrices"])
        .astype(float)
        .reshape(-1, 4, 4)
        .transpose(0, 2, 1)
    )
    binds = dict(zip(by_index.values(), np.linalg.inv(matrices), strict=True))
    require(len(binds) == len(joints) == 276, "Ambiguous skin")
    core = "Root Hips Spine Chest UpperChest Neck Head".split()
    for side in SIDES:
        core.extend(
            side + x
            for x in "Shoulder UpperArm LowerArm Hand UpperLeg LowerLeg Foot Toes".split()
        )
        core.extend(
            side + d + j for d in DIGITS for j in ("Proximal", "Intermediate", "Distal")
        )
    require(len(core) == 53 and set(core) <= binds.keys(), "Incomplete humanoid rig")
    bones = {}
    for i, key in by_index.items():
        p = by_index.get(parent.get(i))
        require(p is not None or key == "Root", key)
        local = np.linalg.solve(binds[p], binds[key]) if p else binds[key]
        require(np.linalg.det(local[:3, :3]) > 0, "Reflected frame " + key)
        bones[key] = dict(
            parent=p,
            bind_local=local.tolist(),
            origin_m=binds[key][:3, 3].tolist(),
            length_m=float(np.linalg.norm(local[:3, 3])),
        )
    for side in SIDES:
        require((binds[side + "Hand"][0, 3] > 0) == (side == "Left"), "Side reversal")
    require(
        binds["Head"][1, 3] > binds["Hips"][1, 3]
        and binds["LeftToes"][2, 3] > binds["LeftFoot"][2, 3],
        "Axis drift",
    )

    # Round trip the entire hierarchy, including accessory branches and sockets.
    def world(k):
        b = bones[k]
        return (world(b["parent"]) if b["parent"] else np.eye(4)) @ np.array(
            b["bind_local"]
        )

    error = max(
        abs(world(k) @ m - np.eye(4)).max()
        for k, m in zip(by_index.values(), matrices, strict=True)
    )
    require(error < 1e-8, "Bind reconstruction error")
    return dict(
        target_sha256=SHA,
        units="metres",
        space="skin bind, +X actor left, +Y up, +Z forward",
        axes="local 4x4 row arrays acting on column vectors",
        core=core,
        bones=bones,
        roundtrip_max=float(error),
    )


def normalized_screen(rig):
    folder = OUT / "forge"
    samples = defaultdict(dict)
    with (folder / "pose.csv").open(encoding="utf8") as handle:
        for r in csv.DictReader(handle):
            pts = int(r["pts_ms"])
            require(r["joint"] not in samples[pts], "Duplicate detection")
            samples[pts][r["joint"]] = r
    require(
        len(samples) == 125 and all(len(v) == 6 for v in samples.values()),
        "Missing rows",
    )
    bad = set(
        json.loads((folder / "quality.json").read_bytes())["short_right_forearm_ms"]
    )
    frames = []
    for pts, rows in sorted(samples.items()):
        result = {}
        for side in SIDES:
            chain = [
                rows[side.lower() + "_" + j] for j in ["shoulder", "elbow", "wrist"]
            ]
            if any(r["status"] != "estimate" for r in chain) or (
                side == "Right" and pts in bad
            ):
                continue
            pixels = np.array([[float(r["x_px"]), -float(r["y_px"])] for r in chain])
            vec = np.diff(pixels, axis=0)
            length = np.linalg.norm(vec, axis=1)
            require(np.all(length > 0), "Collapsed segment")
            lengths = [rig["bones"][side + k]["length_m"] for k in ("LowerArm", "Hand")]
            fitted = vec / length[:, None] * np.array(lengths)[:, None]
            require(np.allclose(np.linalg.norm(fitted, axis=1), lengths), "Stretch")
            result[side] = np.vstack([np.zeros(2), fitted.cumsum(axis=0)]).tolist()
        frames.append(dict(pts_ms=pts, chains=result))
    return dict(
        space="2D screen +X right +Y up, shoulder relative, projected directions only",
        limitation="Unit directions scaled to target segment lengths for comparison only. No depth, world heading, finger or lower-body solution.",
        target_sha256=SHA,
        video_sha256=json.loads((folder / "quality.json").read_bytes())["video_sha256"],
        apply=False,
        complete_arms=sum(len(f["chains"]) == 2 for f in frames),
        frames=frames,
    )


if __name__ == "__main__":
    rig = profile()
    check = normalized_screen(rig)
    for path, report in [(OUT / "rig.json", rig), (OUT / "forge/screen.json", check)]:
        path.write_text(json.dumps(report, indent=2, allow_nan=False), encoding="utf8")
    print(
        len(rig["bones"]),
        len(rig["core"]),
        rig["roundtrip_max"],
        check["complete_arms"],
    )
    for k in ["LeftLowerArm", "LeftHand", "LeftLowerLeg", "LeftFoot"]:
        print(k, rig["bones"][k]["length_m"])
