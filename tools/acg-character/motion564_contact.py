"""Locate the rejection gesture's forearm contacts on the fitted 428 body."""

import json
import numpy as np
from scipy.spatial.transform import Rotation as R
from motion445_skin import test, classify, deform_blocks, skin_mesh, fk
from motion430_stage import require, MODEL, continuous
from human_deformation import read
import motion560_stage as room

BASE = room.OUT.parent
OUT = BASE / "motion564"
KEY = "chr_emote_no"
ARM = ["LeftUpperArm", "LeftLowerArm", "RightUpperArm", "RightLowerArm"]
LIVE = BASE / "motion445/views" / (KEY + ".json")


def data(doc, arr):
    frames = json.loads(LIVE.read_bytes())["frames"]
    keys = frames[0]["joints"].keys()
    (clip,) = [a for a in doc["animations"] if a["name"] == KEY]
    raw = {}
    for ch in clip["channels"]:
        name = doc["nodes"][ch["target"]["node"]]["name"]
        path = ch["target"]["path"]
        if (
            name not in keys
            or path != "rotation"
            and (path != "translation" or name != "Hips")
        ):
            continue
        s = clip["samplers"][ch["sampler"]]
        t = arr(s["input"]).ravel()
        require(np.allclose(t, np.arange(112) / 30), "keys")
        raw["hip" if path == "translation" else name] = arr(s["output"]).astype(float)
    raw["time"] = t
    q = dict(raw)
    for k in ARM:
        v = np.array([f["joints"][k][3:] for f in frames])
        q[k] = continuous(np.vstack([v, v[0]]))
        print(
            k,
            "end discrepancy",
            np.degrees((R.from_quat(v[0]).inv() * R.from_quat(v[-1])).magnitude()),
        )
    return q, raw


def surface(parts):
    names, p, _, _, f, j, w = parts
    bone = np.asarray(names)[j[np.arange(len(j)), w.argmax(1)]]
    lab = np.array([classify(k) for k in bone])
    masks = {
        k: lab == k for k in ["Left", "Right", "Trunk", "Head", "LeftLeg", "RightLeg"]
    }
    for tag in [
        "LeftLowerArm",
        "LeftHand",
        "LeftIndex",
        "LeftThumb",
        "LeftRing",
        "LeftMiddle",
        "LeftLittle",
    ]:
        masks[tag] = np.char.startswith(bone, tag)
    return {k: f[m[f].any(1)] for k, m in masks.items()}


def evaluate(doc, arr, q, parts, faces, frames, detail=False):
    names, x, _, _, _, idx, w = parts
    m, d = fk(doc, arr, {k: v[frames] for k, v in q.items()})
    hits = {}
    for j, i in enumerate(frames):
        mats = np.stack([d[k][j, :3] for k in names])
        v = deform_blocks(mats, idx, w, x)
        a = v[faces["Left"]]
        b = v[faces["Trunk"]]
        n = test(a, b)
        if n:
            hits[int(i)] = (
                [
                    n,
                    {
                        k: count
                        for k in list(faces)[6:]
                        if (count := test(v[faces[k]], b))
                    },
                ]
                if detail
                else n
            )
    return hits


def correct(doc, arr, q, amount):
    m, _ = fk(doc, arr, q)
    time = np.arange(len(q["time"]))

    def ramp(a, b):
        t = ((time - a) / (b - a)).clip(0, 1)
        return t * t * (3 - 2 * t)

    gain = ramp(6, 11) * (1 - ramp(14, 20)) + ramp(61, 68) * (1 - ramp(74, 81))
    a = "LeftUpperArm"
    old = R.from_quat(q[a])
    parent = R.from_matrix(m[a][:, :3, :3]) * old.inv()
    target = R.from_euler("y", (amount * gain)[:, None], degrees=True)
    return q | {a: continuous((parent.inv() * target * parent * old).as_quat())}


def main():
    OUT.mkdir(exist_ok=True)
    _, doc, arr = read(room.STAGE / MODEL)
    q, raw = data(doc, arr)
    parts = skin_mesh(doc, arr)
    faces = surface(parts)
    frames = np.r_[8:18, 65:78]
    for label, x in [("live", q)]:
        print(label, evaluate(doc, arr, x, parts, faces, frames, True), flush=True)
    for deg in [2, 4, 6, 8, 10, 12]:
        v = correct(doc, arr, q, deg)
        hits = evaluate(doc, arr, v, parts, faces, frames)
        print(deg, hits, flush=True)
        if not hits:
            np.savez(OUT / (KEY + ".npz"), time=q["time"], **{k: v[k] for k in ARM})
            break


if __name__ == "__main__":
    main()
