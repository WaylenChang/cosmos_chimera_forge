"""Independent bare skin and actual shaft contact check, including native transition knots."""

import json
import numpy as np
from motion728_build import OUT, BLOCK, IDLE, setup, sample, fk, prop
from motion702_contact import groups
from motion434_screen import skin_mesh
from motion445_skin import deform_blocks
from motion675_skin import hits
from motion610_verify import broad


def load(ctx, name):
    if name in [IDLE, BLOCK]:
        q = sample(ctx, name)
        patch = dict(np.load(OUT / "body" / (name + ".npz")))
        assert np.array_equal(q["time"], patch["time"])
        q.update(patch)
        return q
    return dict(np.load(OUT / "transitions" / (name + ".npz")))


def run():
    ctx = setup()
    geometry = prop.geometry()
    names, x, _, _, faces, j, w = skin_mesh(*ctx[:2])
    labels = np.asarray(names)[j[np.arange(len(j)), w.argmax(1)]]
    chunks, pairs = groups((names, x, None, faces, j, w, None))
    report = {}
    names0 = [BLOCK + "_in", IDLE, BLOCK] + [
        p.stem
        for p in sorted((OUT / "transitions").glob("*.npz"))
        if p.stem != BLOCK + "_in"
    ]
    for name in names0:
        q = load(ctx, name)
        _, d = fk(*ctx[:2], q)
        mats = np.stack([d[key][:, :3] for key in names], axis=1)
        contact = {}
        low = []
        for i, mat in enumerate(mats):
            v = deform_blocks(mat, j, w, x)
            low.append(float(v[:, 1].min() * 1000))
            a = hits(v, chunks, pairs)
            tool = (v - q["origin"][i]) @ q["rotation"][i]
            other = broad(tool, faces, labels, geometry)
            if a or other:
                contact[i] = {"body": a, "tool": other}
        report[name] = dict(
            samples=len(mats),
            intersections=contact,
            lowest_mm=min(low),
            largest_gap_mm=max(low),
        )
        (OUT / "contact.json").write_text(json.dumps(report, indent=2, default=int))
        print(
            name,
            len(mats),
            len(contact),
            list(contact.items())[:1],
            min(low),
            max(low),
            flush=True,
        )


if __name__ == "__main__":
    run()
