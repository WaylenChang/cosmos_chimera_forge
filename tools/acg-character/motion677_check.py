"""Subframe check for the vulnerable hand/leg and transfer intervals."""

from motion677_roll import OUT, arms, cases, setup, fk, inject, np, json
from motion445_skin import deform_blocks


def screen(rig, clip):
    t, q, _, _ = inject(*rig[:2], clip)
    data = np.load(OUT / (clip + ".npz"))
    assert np.array_equal(t, data["time"])
    q["Hips", "translation"] = data["hip"]
    for k in arms.ARMS:
        q[k, "rotation"] = data[k]
    m, (_, mat) = fk(rig, q, 4)
    names, x, j, w, chunks, pairs = arms.skin.surface
    p = 47 if clip == "chr_roll_dodge" else 30
    k = 36 if clip == "chr_roll_dodge" else 20
    regions = {
        "recovery": (range((p - 4) * 4, (p + 9) * 4), [("Left", "LeftLeg")]),
        "inversion": (
            range((k - (11 if k == 36 else 6)) * 4, (k + 5) * 4),
            [("Left", "Head"), ("Right", "Head"), ("Left", "Right")],
        ),
    }
    summary = {}
    for key, (indices, checks) in regions.items():
        tri = {
            g: chunks[g].reshape(-1, 3) for g in {a for pair in checks for a in pair}
        }
        idx = np.unique(np.concatenate(list(tri.values())))
        chunks2 = {
            g: np.searchsorted(idx, tri[g]).reshape(chunks[g].shape) for g in tri
        }
        xx, jj, ww = x[idx], j[idx], w[idx]
        hits = {}
        for i in indices:
            v = deform_blocks(mat[i], jj, ww, xx)
            z = arms.skin.hits(v, chunks2, checks)
            if z:
                hits[i / 4] = z
        summary[key] = dict(
            samples=len(indices),
            start_key=indices[0] / 4,
            last_key=indices[-1] / 4,
            pairs=checks,
            hits=hits,
        )
        print(clip, key, len(indices), hits, flush=True)
    (OUT / (clip + "_local.json")).write_text(json.dumps(summary, indent=2))


if __name__ == "__main__":
    rig = setup()
    for clip in cases:
        screen(rig, clip)
