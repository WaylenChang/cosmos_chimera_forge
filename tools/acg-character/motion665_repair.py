"""One local elbow adjustment for the 641 clip with no runtime clearance pass."""

import json
import numpy as np
from scipy.spatial.transform import Rotation as R, Slerp
import motion665_study as study
from motion665_study import (
    setup,
    OUT,
    tracks,
    capture,
    clips,
    check,
    dense,
    fk,
    mesh,
    deform_blocks,
    save,
    contact,
)
from motion445_skin import test, classify

CLIP = clips[1]
BONE = "RightLowerArm"


def candidate(doc, arr):
    q = tracks(doc, arr, CLIP)
    live, err = capture(doc, arr, CLIP, 445)
    check(err < 1e-6 and len(q["time"]) == 14, "Wrong timeline")
    out = q[BONE].copy()
    out[4] = Slerp([0, 1], R.from_quat([q[BONE][4], live[BONE][4]]))(0.45).as_quat()
    return q, q | {BONE: out}


def audit(doc, arr, src, q):
    m, d = fk(doc, arr, q)
    names = [doc["nodes"][i]["name"] for i in doc["skins"][0]["joints"]]
    x, n, j, w, f = mesh(doc, src, "Fitting surface")
    labels = np.asarray(names)[j[np.arange(len(j)), w.argmax(1)]]
    lab = np.array([classify(k) for k in labels])
    indices = {
        k: f[(lab[f] == k).any(1)]
        for k in ("Left", "Right", "Trunk", "Head", "LeftLeg", "RightLeg")
    }
    records = {}
    for i, t in enumerate(q["time"]):
        mats = np.stack([d[k][i, :3] for k in names])
        v = deform_blocks(mats, j, w, x)
        regions = {k: v[t] for k, t in indices.items()}
        for a, b in [("Left", "Right")] + [
            (side, k)
            for side in ("Left", "Right")
            for k in ("Trunk", "Head", "LeftLeg", "RightLeg")
        ]:
            n = test(regions[a], regions[b])
            if n:
                records.setdefault(a + "_" + b, {})[float(round(t * 30, 3))] = n
    return records


def main():
    doc, arr, smoothed, _, _ = setup()
    study.test = contact.binary()
    base, trial = candidate(doc, arr)
    rows = []
    hits = {}
    for mode, src in [("raw", arr), ("smooth", smoothed)]:
        model = study.model(doc, src)
        for key, q in [("641", base), ("665", trial)]:
            wide = dense(q)
            name = key + "_" + mode
            hits[name] = audit(doc, arr, src, wide)
            print(name, hits[name], flush=True)
            tight = dense(q, 16)
            out = study.review(model, doc, arr, CLIP, tight, name, range(48, 81))
            print(
                name,
                [
                    (k, min((r[k], r["frame30"]) for r in out))
                    for k in out[0]
                    if k.endswith("_mm")
                ],
                flush=True,
            )
            rows.extend(out)
            save("repair", rows)
    (OUT / "repair_hits.json").write_text(json.dumps(hits, indent=1))
    if all(not hits[k] for k in ("665_raw", "665_smooth")):
        np.savez(OUT / (CLIP + ".npz"), time=trial["time"], **{BONE: trial[BONE]})


if __name__ == "__main__":
    main()
