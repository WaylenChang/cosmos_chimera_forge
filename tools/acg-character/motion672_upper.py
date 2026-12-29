"""Screen upper arm centres and distal upper-arm skin away from the axilla seam."""

import json
import numpy as np
from motion672_audit import OUT, CLIP, setup, fk, mesh, SIDES
from motion445_skin import test, deform_blocks


def main():
    doc, arr, src, _, _ = setup()
    q = dict(np.load(OUT / f"body/{CLIP}_133.npz"))
    m, d = fk(doc, arr, q)
    names = [doc["nodes"][i]["name"] for i in doc["skins"][0]["joints"]]
    A = np.stack([d[k][:, :3] for k in names], axis=1)
    result = {}
    for mode, act in [("raw", arr), ("viewer", src)]:
        x, n, j, w, f = mesh(doc, act, "Fitting surface")
        region = np.array(names)[j[np.arange(len(x)), w.argmax(1)]]
        trunk = f[
            np.isin(
                region[f], ["Hips", "Spine", "Chest", "UpperChest", "Neck", "Head"]
            ).all(1)
        ]
        upper = {}
        for s in SIDES:
            t = f[(region[f] == s + "UpperArm").all(1)]
            inv = np.linalg.inv(d[s + "UpperArm"][0])

            def bind(k):
                return (inv @ m[s + k][0])[:3, 3]

            shoulder, elbow = (
                bind("UpperArm"),
                (np.linalg.inv(d[s + "LowerArm"][0]) @ m[s + "LowerArm"][0])[:3, 3],
            )
            u = elbow - shoulder
            alpha = (x[t].mean(1) - shoulder) @ u / (u @ u)
            upper[s] = t[alpha >= 0.33]
        subset = np.unique(np.vstack([trunk, *upper.values()]))

        def reduce(arr):
            return np.searchsorted(subset, arr)

        trunk = reduce(trunk)
        upper = {s: reduce(t) for s, t in upper.items()}
        pairs = []
        for i, M in enumerate(A):
            v = deform_blocks(M, j[subset], w[subset], x[subset])
            for s in SIDES:
                n = test(v[upper[s]], v[trunk])
                if n:
                    pairs.append((i / 4, s, n))
        result[mode] = dict(
            upper_faces={s: len(t) for s, t in upper.items()},
            trunk_faces=len(trunk),
            crossings=pairs,
        )
        print(mode, str(result[mode])[:240])
    (OUT / "upper.json").write_text(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
