"""Compare both sets of palm and finger triangles against the fixed lip at 480 Hz."""

import json
import numpy as np
from motion671_verify import live, load, projector
from motion671_climb import OUT, CLIP, SIDES, skin_mesh, TOP, EDGE, fk, support


def test():
    doc, arr, inv, q, control = load()
    candidate = dict(np.load(OUT / "hinge" / (CLIP + ".npz")))
    names, x, n, c, faces, idx, w = skin_mesh(doc, arr)
    tags = np.array(names)[idx[np.arange(len(w)), w.argmax(1)]]
    summary = {}
    for s in SIDES:
        hand = np.array(
            [
                k.startswith(s)
                and k.endswith(("Hand", "Distal", "Proximal", "Intermediate"))
                for k in tags
            ]
        )
        chosen = faces[hand[faces].any(axis=1)]
        vertices, local = np.unique(chosen, return_inverse=True)
        local = local.reshape(chosen.shape)
        a, b = np.unique(
            np.sort(
                np.concatenate((local[:, [0, 1]], local[:, [1, 2]], local[:, [2, 0]])),
                axis=1,
            ),
            axis=0,
        ).T
        project = projector(x[vertices], idx[vertices], w[vertices], len(names))
        summary[s] = {}
        for name, changes in [("control", control), ("hinge", candidate)]:
            poses = live({k: v[12:44] for k, v in (q | changes).items()}, 16)
            m, d = fk(doc, arr, poses)
            gaps = []
            for i in range(len(poses["time"])):
                v = project(np.stack([d[k][i, :3] for k in names]))
                y = v[:, 1] - TOP
                z = EDGE - v[:, 2]
                t = y - z
                pick = t[a] * t[b] < 0
                low = float(np.maximum(y, z).min())
                if pick.any():
                    u, h = a[pick], b[pick]
                    low = min(
                        low, float(np.min((t[u] * y[h] - t[h] * y[u]) / (t[u] - t[h])))
                    )
                gaps.append(1000 * low)
            gaps = np.asarray(gaps)
            if name == "control":
                baseline = gaps
            summary[s][name] = stats = {}
            for start, end in [(12, 43), (30, 37)] + (
                [(12, 30), (34, 42)] if s == "Left" else [(12, 33), (37, 40)]
            ):
                ii = slice((start - 12) * 16, (end - 12) * 16 + 1)
                record = {
                    "min_mm": float(gaps[ii].min()),
                    "max_mm": float(gaps[ii].max()),
                    "max_change_mm": float(abs(gaps[ii] - baseline[ii]).max()),
                }
                if start in (12, 34, 37) and end != 43:
                    target = support(s)[2][start]
                    record["target_error_mm"] = 1000 * float(
                        np.linalg.norm(m[s + "Hand"][ii, :3, 3] - target, axis=1).max()
                    )
                stats[str(start) + "_" + str(end)] = record
            stats["gaps_mm"] = gaps.round(5).tolist()
            print(s, name, stats["30_37"], stats["12_43"], flush=True)
    for name in ["control", "hinge"]:
        span = slice(18 * 16, 25 * 16 + 1)
        best = np.minimum(*[summary[s][name]["gaps_mm"][span] for s in SIDES])
        summary[name + "_max_distance_to_closer_hand_mm"] = float(best.max())
        print(name, "change of support maximum gap on nearer hand", best.max())
    (OUT / "hinge" / "support480.json").write_text(json.dumps(summary, indent=2) + "\n")


if __name__ == "__main__":
    test()
