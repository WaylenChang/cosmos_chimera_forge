"""Use a single rigid pose for fast triangle clearance checks during design."""

import numpy as np
from motion672_audit import (
    setup,
    grip,
    distances,
    contact,
    geometry,
    fk,
    SIDES,
    CLIP,
    OUT,
)


def main():
    doc, arr, src, _, _ = setup()
    q = dict(np.load(OUT / f"body/{CLIP}_133.npz"))
    from motion672_body import fit, frame, PLAN

    cfg = fit(doc, arr)
    _, v, _, _, _ = frame(cfg, "ranged_arc", np.array(PLAN[18]))
    for key, value in v.items():
        if key in q:
            q[key][72] = value
    _, d = fk(doc, arr, q)
    names = [doc["nodes"][i]["name"] for i in doc["skins"][0]["joints"]]
    A = np.stack([d[k][72] for k in names])
    measure = contact.binary()
    for s in SIDES:
        for mode, act in [("raw", arr), ("viewer", src)]:
            hand, tags = grip(s, doc, act)
            print(
                s,
                mode,
                np.round(
                    distances(
                        hand,
                        tags,
                        A,
                        q["origin"][72],
                        q["rotation"][72],
                        geometry()["staff"],
                        measure,
                    ),
                    3,
                ),
            )


if __name__ == "__main__":
    main()
