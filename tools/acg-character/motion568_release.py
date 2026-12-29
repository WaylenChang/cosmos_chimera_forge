"""Bound radial gaps and hand-to-handle drift along the 428 interpolation."""

from motion568_check import load, read, h, SOURCE, prop, OUT, require, hand
from motion430_axe import tool_hits
import numpy as np
import json


def verify():
    raw, doc, arr = read(SOURCE)
    order, inv, _ = h.rig(doc, arr)
    v, c, faces = prop.geometry()["trap"]
    samples = np.arange(625) / 16
    out = {}
    for count in [40, 157]:
        data, w, skin_at, f, labels, q = load(count)
        curve = np.stack(
            [
                np.interp(samples, np.linspace(0, 39, count), z)
                for z in data["origin"].T
            ],
            axis=1,
        )
        require(
            np.allclose(curve[320:], data["impact"]) and curve[:, 1].min() > -1e-6,
            "Landing",
        )
        report = dict(min_y=float(curve[:, 1].min()))
        for side, sgn in zip(h.SIDES, [1, -1]):
            hom = w[side + "Hand"]
            target = np.linalg.inv(hom[0]) @ np.r_[curve[0] + prop.grip(sgn), 1.0]
            drift = (hom @ target)[:353, :3] - curve[:353] - prop.grip(sgn)
            report[side] = dict(
                drift_mm=float(np.linalg.norm(drift, axis=1).max() * 1000), crossings={}
            )
            tri, lab, g, p = hand.surface(doc, arr, side)
            grip = faces[-240:-120] if sgn == 1 else faces[-120:]
            if count == 157:
                for i in range(348, 407):
                    vs = hand.deform(g, {k: w[k][i] @ inv[k] for k in g}, len(p))
                    hits = tool_hits(vs, tri, lab, v + curve[i], grip)
                    if hits:
                        report[side]["crossings"][str(i / 16)] = dict(hits)
        out[count] = report
        print(count, str(report)[:300], flush=True)
    (OUT.parent / "release.json").write_text(json.dumps(out, indent=2), encoding="utf8")


if __name__ == "__main__":
    verify()
