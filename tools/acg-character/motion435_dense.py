"""Preserve a two-hand grip during interpolation, with no change to limb lengths."""

import json
import numpy as np
from scipy.spatial.transform import Rotation as R, Slerp
from human_deformation import read
import motion430_axe as axe
import motion430_stage as base
import motion433_stage as prior
from motion429_rig import require
from motion431_stage import NAME

OUT = base.OUT.with_name("motion435") / "chop"
MODEL = OUT / "character.glb"


def unit(x):
    return x / np.linalg.norm(x, axis=-1, keepdims=True)


def shortest(f, t):
    return R.from_quat(np.column_stack((np.cross(f, t), 1 + (f * t).sum(1))))


def dense(doc, arr, div=4):
    g = axe.solve(doc, arr)
    rig = json.loads((base.prev.OUT / "rig.json").read_bytes())
    angles = np.load(OUT / "sample.npz")
    grid = np.arange(div * 32 + 1) / div

    def interp(a):
        return Slerp(np.arange(33), R.from_quat(a))(grid)

    q = {k: interp(angles[k]) for k in rig["core"]}
    hips = np.column_stack([np.interp(grid, np.arange(33), x) for x in angles["xyz"].T])
    local = {k: np.array(rig["bones"][k]["bind_local"])[:3, 3] for k in rig["core"]}
    parent = {k: rig["bones"][k]["parent"] for k in rig["core"]}
    x = {}
    w = {}

    def update(k):
        p = parent[k]
        if p:
            w[k] = w[p] * q[k]
            x[k] = x[p] + w[p].apply(hips if k == "Hips" else local[k])
        else:
            w[k] = q[k]
            x[k] = np.tile(local[k], (len(grid), 1))

    for k in rig["core"]:
        update(k)
    # Right hand defines the physical tool. Re-solve the other arm around its
    # interpolated elbow pole at every intermediate sample, never stretching.
    tool = w["RightHand"] * R.from_matrix(g["Right"]["rotation"]).inv()
    desired = x["RightHand"] + tool.apply(g["Left"]["wrist"] - g["Right"]["wrist"])
    palm = tool * R.from_matrix(g["Left"]["rotation"])
    top = "LeftUpperArm"
    fore = "LeftLowerArm"
    hand = "LeftHand"
    A = x[top]
    E = x[fore]
    W = x[hand]
    distance = np.linalg.norm(desired - A, axis=1)
    u, v = [np.linalg.norm(local[k]) for k in [fore, hand]]
    require(distance.max() < u + v and distance.min() > abs(u - v), "out of reach")
    axis = unit(desired - A)
    normal = unit(E - A - axis * ((E - A) * axis).sum(1)[:, None])
    y = (distance**2 + u * u - v * v) / (2 * distance)
    elbow = A + axis * y[:, None] + normal * np.sqrt(u * u - y * y)[:, None]
    q[top] = w[parent[top]].inv() * shortest(unit(E - A), unit(elbow - A)) * w[top]
    update(top)
    q[fore] = w[top].inv() * shortest(unit(W - E), unit(desired - elbow)) * w[fore]
    update(fore)
    q[hand] = w[fore].inv() * palm
    update(hand)
    require(
        np.max(np.linalg.norm(x[hand] - desired, axis=1)) < 0.000001, "hand constraint"
    )
    k = json.loads((OUT / "kinematics.json").read_bytes())
    edge = x["RightHand"] + tool.apply(g["edge"] - g["Right"]["wrist"])
    require(
        np.linalg.norm(edge[::div] - k["edge"], axis=1).max() < 0.000001, "axe changed"
    )
    print(
        "grid",
        len(grid),
        "interpolated drift mm before",
        1000 * np.max(np.linalg.norm(W - desired, axis=1)),
        "after",
        1000 * np.max(np.linalg.norm(x[hand] - desired, axis=1)),
    )
    return (
        (grid / 30).astype("<f4"),
        hips.astype("<f4"),
        {k: base.continuous(v.as_quat()).astype("<f4") for k, v in q.items()},
    )


def build():
    raw, doc, arr = read(prior.STAGE / base.MODEL)
    clip = dense(doc, arr)
    names = [x["name"] for x in doc["animations"]]
    require(names.count(NAME) == 1, "missing cut")
    doc["animations"].pop(names.index(NAME))
    glb = base.prev.append_glb(
        doc,
        raw,
        {NAME: clip},
        expected_count=195,
        study="435 original standing cut, clearance and closed chain",
    )
    MODEL.write_bytes(glb)
    _, d, a = read(MODEL)
    require([x["name"] for x in d["animations"]] == names, "catalog drift")


if __name__ == "__main__":
    build()
