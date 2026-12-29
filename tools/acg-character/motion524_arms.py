"""Exact candidate-filtered upper arm / core crossing tests at every 524 key."""

import json
import numpy as np
from motion512_arms import contact
from motion434_screen import fk, skin_mesh
from motion524_body import OUT, SRC, read, CLIPS, prop, check


def run():
    _, doc, arr = read(SRC / "amemori_sumiha.glb")
    names, x, n, c, faces, j, w = skin_mesh(doc, arr)
    labels = np.asarray(names)[j[np.arange(len(j)), w.argmax(1)]]
    core = np.isin(labels, ["Hips", "Spine", "Chest", "UpperChest", "Neck", "Head"])
    body = faces[core[faces].any(1)]
    sides = ["Left", "Right"]
    arms = {s: faces[(labels[faces] == s + "UpperArm").any(1)] for s in sides}
    fingers = {
        (s, d): np.flatnonzero(np.char.startswith(labels, s + d))
        for s in sides
        for d in ["Thumb", "Index", "Middle", "Ring", "Little"]
    }
    # Smaller weighted vertex blocks keep memory bounded across concurrent scans.
    batches = []
    for k, b in enumerate(names):
        ids, slot = np.nonzero(j == k)
        if not len(ids):
            continue
        keep = w[ids, slot] > 0
        sub = ids[keep]
        if not len(sub):
            continue
        check(len(sub) == len(set(sub)), "Duplicate skin influence")
        batches.append(
            (
                b,
                sub,
                w[sub, slot[keep], None] * np.column_stack([x[sub], np.ones(len(sub))]),
            )
        )
    result = {}
    for clip in CLIPS:
        q = dict(np.load(OUT / (clip + ".npz")))
        _, delta = fk(doc, arr, q)
        rows = []
        for i in range(len(q["time"])):
            v = np.zeros_like(x, dtype=float)
            for name, sub, weighted in batches:
                v[sub] += np.einsum("nj,ij->ni", weighted, delta[name][i, :3])
            local = (v - q["origin"][i]) @ q["rotation"][i]
            row = {s: contact(v, arms[s], body, x) for s in sides}
            row["digit_to_shaft_radial_mm"] = {
                s + d: round(
                    float(
                        (
                            np.linalg.norm(local[ids][:, [0, 2]], axis=1).min()
                            - prop.GRIP
                        )
                        * 1000
                    ),
                    4,
                )
                for (s, d), ids in fingers.items()
            }
            rows.append(row)
        result[clip] = rows
        print(
            clip,
            {
                s: (
                    sum(bool(r[s]) for r in rows),
                    max((z for r in rows for z in r[s]), default=0),
                )
                for s in sides
            },
            rows[0]["digit_to_shaft_radial_mm"],
            flush=True,
        )
    (OUT.parent / "arms.json").write_text(json.dumps(result, indent=1), encoding="utf8")


if __name__ == "__main__":
    run()
