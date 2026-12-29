"""Cross-body reach check against the opposite upper arm at mounted key times."""

import json
import numpy as np
from motion471_skin import (
    predictions,
    STAGE,
    MODEL,
    read,
    skin_mesh,
    SIDES,
    OUT,
    NAMES,
    classify,
    test,
)


def inspect(d, a, data, k):
    pos, D, D1, _, _ = predictions(d, a, k)
    names, x, n, c, faces, j, w = data
    tags = np.asarray(names)[j[np.arange(len(j)), w.argmax(1)]]
    labels = np.asarray([classify(b) for b in tags])
    ids = [
        faces[np.isin(arr[faces], g).any(1)]
        for arr in [labels, tags]
        for g in (SIDES if arr is labels else ["LeftUpperArm", "RightUpperArm"])
    ]
    selected, indices = np.unique(np.vstack(ids), return_inverse=True)
    parts = np.split(indices.reshape(-1, 3), np.cumsum(list(map(len, ids)))[:-1])
    report = {}
    for method, delta in [("445", D), ("471", D1)]:
        frames = {}
        for i in range(len(pos["Hips"])):
            xform = np.stack([delta[b][i, :3] for b in names])
            M = np.einsum("ntij,nt->nij", xform[j[selected]], w[selected])
            v = np.einsum("nij,nj->ni", M[:, :, :3], x[selected]) + M[:, :, 3]
            for side, arm, upper in zip(SIDES, parts[:2], parts[:1:-1]):
                count = test(v[arm], v[upper])
                if count:
                    frames.setdefault(side, {})[i] = count
        report[method] = frames
    print(k, report, flush=True)
    return report


if __name__ == "__main__":
    _, d, a = read(STAGE / MODEL)
    data = skin_mesh(d, a)
    result = {k: inspect(d, a, data, k) for k in NAMES[::-1]}
    (OUT / "opposite.json").write_text(json.dumps(result, indent=2), encoding="utf8")
