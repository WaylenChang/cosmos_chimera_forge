"""Assess interpolated boot, elbow and hand clearance around the lateral foot sweep."""

import json
import numpy as np
from scipy.spatial.transform import Rotation as R, Slerp
from scipy.interpolate import interp1d
from motion485_climb import read, STAGE, MODEL, CLIP, OUT, source, fk
from motion434_screen import skin_mesh
from motion445_skin import test, classify


def main():
    _, doc, arr = read(STAGE / MODEL)
    q, _, _ = source(doc, arr)
    q.update(dict(np.load(OUT / (CLIP + ".npz"))))
    t = q["time"]
    f = np.arange(41, 54.125, 0.25)
    u = f / 30
    rows = {"time": u, "hip": interp1d(t, q["hip"], axis=0)(u)}
    for name, data in q.items():
        if name in rows:
            continue
        rows[name] = Slerp(t, R.from_quat(data))(u).as_quat()
    _, delta = fk(doc, arr, rows)
    names, x, _, _, faces, j, w = skin_mesh(doc, arr)
    tags = np.asarray(names)[j[np.arange(len(j)), w.argmax(1)]]
    body = np.array([classify(k) for k in tags])
    checks = {
        "Left": body == "Left",
        "Right": body == "Right",
        "Upper": tags == "RightUpperArm",
        "Boot": np.isin(tags, ["RightFoot", "RightToes"]),
        "Knee": body == "RightLeg",
    }
    groups = {k: faces[v[faces].any(1)] for k, v in checks.items()}
    hits = {}
    for i, frame in enumerate(f):
        transform = np.stack([delta[k][i, :3] for k in names])
        M = np.einsum("ntij,nt->nij", transform[j], w)
        vertices = np.einsum("nij,nj->ni", M[:, :, :3], x) + M[:, :, 3]
        tri = {k: vertices[idx] for k, idx in groups.items()}
        for p, r in [
            ("Left", "Boot"),
            ("Right", "Boot"),
            ("Right", "Knee"),
            ("Upper", "Knee"),
        ]:
            n = test(tri[p], tri[r])
            if n:
                hits.setdefault(p + "-" + r, {})[float(frame)] = n
    print(hits)
    (OUT / "sweep.json").write_text(
        json.dumps(dict(sample_keys=f.tolist(), crossings=hits), indent=2),
        encoding="utf8",
    )


if __name__ == "__main__":
    main()
