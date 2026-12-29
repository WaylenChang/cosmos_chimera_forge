"""Surface intersections on deformed 698 meshes using the same 675 pair definitions."""

import json
import numpy as np
from motion702_body import OUT, cases, setup, tracks, fk, apply
from motion675_skin import hits, classify


def groups(mesh):
    names, x, _, faces, j, w, _ = mesh
    tag = np.array([classify(k) for k in names])[j[np.arange(len(j)), w.argmax(1)]]
    categories = ["Left", "Right", "LeftLeg", "RightLeg", "Head", "Trunk"]
    checks = [(arm, part) for arm in categories[:2] for part in categories[2:]] + [
        ("Left", "Right")
    ]
    chunks = {}
    for key in categories:
        tri = faces[(tag[faces] == key).any(1)]
        centres = x[tri].mean(1)
        parts = [np.arange(len(tri))]
        for _ in range(8):
            parts = [
                ids
                for p in parts
                for ids in np.array_split(
                    p[centres[p, np.ptp(centres[p], axis=0).argmax()].argsort()], 2
                )
            ]
        bound = max(map(len, parts))
        chunks[key] = np.stack(
            [tri[np.pad(p, (0, bound - len(p)), mode="edge")] for p in parts]
        )
    return chunks, checks


def run():
    rig = setup()
    blocks, checks = groups(rig[-1])
    detail = {}
    for clip in cases:
        t, q = tracks(*rig[:2], clip)
        with np.load(OUT / "body" / (clip + ".npz")) as f:
            r = apply(q, dict(f))
        _, (skin, _) = fk(rig, r, 4)
        mid = 47 if len(t) == 81 else 30
        keys = sorted(
            set(range(0, 4 * len(t) - 3, 4)) | set(range((mid - 6) * 4, (mid + 10) * 4))
        )
        found = {}
        for i in keys:
            val = hits(skin(i), blocks, checks)
            if val:
                found[i / 4] = {k: int(v) for k, v in val.items()}
        detail[clip] = {
            "native": len(t),
            "additional": len(keys) - len(t),
            "window_120": [mid - 6, mid + 10],
            "pairs": checks,
            "intersections": found,
        }
        print(clip, len(keys), found, flush=True)
        (OUT / "contact.json").write_text(json.dumps(detail, indent=2))


if __name__ == "__main__":
    run()
