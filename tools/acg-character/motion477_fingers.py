"""Check hand self crossings and pad-to-geometry spacing on the 428 skin."""

import json
import numpy as np
from motion477_body import SRC, read, OUT, prop
from motion434_screen import fk
from motion430_fist import candidates, intersections, surface, deform
from motion429_hands import DIGITS


def run():
    _, doc, arr = read(SRC / "amemori_sumiha.glb")
    q = dict(np.load(OUT / (prop.CLIP + ".npz")))
    m, d = fk(doc, arr, q)
    result = {}
    for s in ["Right", "Left"]:
        faces, labels, groups, pts = surface(doc, arr, s)
        mats = {k: np.linalg.inv(m[s + "Hand"]) @ d[k] for k in groups}

        def at(i):
            return deform(groups, {k: v[i] for k, v in mats.items()}, len(pts))

        posed = at(0)
        ij = candidates(posed, faces)
        hits = {}
        drift = 0.0
        for i in range(len(q["time"])):
            now = at(i)
            dist = np.max(abs(now - posed))
            drift = max(drift, float(dist))
            neighbors = ij if dist <= 0.001 else candidates(now, faces)
            count = intersections(now, faces, labels, neighbors)
            if count:
                hits[i] = dict(count)
        world = deform(groups, {k: d[k][30] for k in groups}, len(pts)) * 0.001
        gaps = {}
        for finger in DIGITS:
            x = world[faces[np.array([v.startswith(finger) for v in labels])]].reshape(
                -1, 3
            )
            if s == "Left":
                gap = (
                    np.sqrt((x[:, 1] - prop.BOARD) ** 2 + (x[:, 2] - prop.Z) ** 2)
                    - prop.RADIUS
                )
            else:
                v = abs(
                    (x - q["origin"][30]) @ q["rotation"][30] - [0, 0, -0.040218]
                ) - [0.01106, 0.015082, 0.065354]
                gap = np.linalg.norm(np.maximum(v, 0), axis=1) + np.minimum(
                    np.max(v, axis=1), 0
                )
            gaps[finger] = round(float(np.min(gap) * 1000), 4)
        result[s] = dict(
            hand_triangles=len(faces),
            hand_local_max_change_mm=drift,
            crossings=hits,
            vertex_to_ideal_surface_mm=gaps,
        )
        print(s, drift, list(hits.items())[:2], gaps, flush=True)
    (OUT / "fingers.json").write_text(json.dumps(result, indent=2), encoding="utf8")


if __name__ == "__main__":
    run()
