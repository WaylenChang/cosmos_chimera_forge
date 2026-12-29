"""Localize the proximal arm folds during late recovery on the 671 hinge candidate."""

import json
import numpy as np
from motion671_verify import load, projector, classify, test, skin_mesh, live
from motion671_climb import fk, OUT, CLIP, SIDES


def check():
    doc, arr, inv, q, _ = load()
    patch = dict(np.load(OUT / "hinge" / (CLIP + ".npz")))
    m, d = fk(doc, arr, live({k: v[60:85] for k, v in (q | patch).items()}, 4))
    names, x, _, _, faces, idx, w = skin_mesh(doc, arr)
    tags = np.array(names)[idx[np.arange(len(w)), w.argmax(1)]]
    label = np.array([classify(b) for b in tags])
    trunk = faces[(label[faces] == "Trunk").any(1)]
    place = projector(x, idx, w, len(names))
    groups = {}
    for side in SIDES:
        k = side + "UpperArm"
        arm = faces[((tags[faces] == k) & (np.abs(x[faces, 0]) > 0.220)).all(1)]
        ref = np.linalg.inv(inv[k])[:3, 3]
        dist = np.linalg.norm(x[arm] - ref, axis=2)
        groups[side] = (arm, arm[dist.max(1) > 0.125])
    results = {}
    for i in range(97):
        v = place(np.stack([d[b][i, :3] for b in names]))
        for side in SIDES:
            arm, distal = groups[side]
            count = test(v[arm], v[trunk])
            if count:
                results[f"{side}_{60 + i / 4}"] = {
                    "all": count,
                    "any_arm_vertex_beyond_125mm_from_shoulder_bind": test(
                        v[distal], v[trunk]
                    ),
                }
    print(
        len(results),
        "affected side samples",
        max(
            a["any_arm_vertex_beyond_125mm_from_shoulder_bind"]
            for a in results.values()
        ),
    )
    (OUT / "hinge" / "folds.json").write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    check()
