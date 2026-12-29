"""Sample the bare surface in the mobile actions. Compare 793 and the new legs at matched clocks."""

import os
import sys

os.environ["OPENBLAS_NUM_THREADS"] = "1"
import numpy as np
from motion794_stage import HOME, m, read, write
from motion434_screen import fk, skin_mesh
from motion445_skin import test, classify
from motion742_check import linear
from motion732_skin import regions, hits
from motion431_legs import profile
from motion430_fist import candidates, deform, intersections, surface
from human_deformation import unit


def run():
    out = HOME / "mobile"
    _, doc, arr = m.read(HOME / "baseline" / m.MODEL)
    fingers = {s: surface(doc, arr, s) for s in ["Left", "Right"]}
    B = profile(doc, arr)
    names, x, _, _, faces, j, w = skin_mesh(doc, arr)
    dominant = j[np.arange(len(j)), w.argmax(1)]
    label = np.array(names)[dominant]
    groups = np.array([classify(b) for b in names])[dominant]
    torso = faces[(groups == "Trunk")[faces].any(1)]
    arms = {}
    for side, sign in [("Left", 1), ("Right", -1)]:
        b = side + "UpperArm"
        far = (label == b) & ((x[:, 0] - B[b][0, 3]) * sign > 0.063)
        arms[side] = faces[far[faces].all(1)]
    blocks, checks = regions(names, faces, j, w, x)
    skin = linear(names, x, j, w)
    result = {}
    original = read(out / "contact.json") if "--final" in sys.argv else {}
    for r in read(out / "trial.json"):
        k = r["clip"]
        fixed = original and (r["camera"] == 446 or "harpoon" in k)
        source = out / (("fixed_" if fixed else "") + k + ".npz")
        if original and not fixed:
            assert original[k]["source"] == m.digest(source)
            result[k] = original[k]
            continue
        q = dict(np.load(source))
        mtx, D = fk(doc, arr, q)
        e = r["event"] * 4
        picks = [0, e - 48, e - 24, e - 8, e, e + 8, e + 24, e + 48, len(q["time"]) - 1]
        mats = (
            np.stack([D[b][picks, :3] for b in names], 1)
            .transpose(0, 1, 3, 2)
            .reshape(len(picks), -1, 3)
        )
        body = {}
        upper = {}
        digits = {}
        roll = {}
        for side, sign in [("Left", 1), ("Right", -1)]:
            A, E, W = [
                mtx[side + b][:, :3, 3] for b in ("UpperArm", "LowerArm", "Hand")
            ]
            fore = unit(W - E)
            up = unit(A - E - fore * ((A - E) * fore).sum(1)[:, None])
            edge = D[side + "LowerArm"][:, :3, 2]
            curve = np.rad2deg(
                np.arctan2(
                    sign * (np.cross(up, edge) * fore).sum(1), (up * edge).sum(1)
                )
            )
            roll[side] = [
                float(curve.min()),
                float(curve.max()),
                float(abs(np.diff(curve)).max()),
            ]
        for i, a in zip(picks, mats):
            v = skin @ a
            hit = hits(v, blocks, checks)
            if hit:
                body[i] = {key: int(count) for key, count in hit.items()}
            for s, tri in arms.items():
                z = test(v[tri], v[torso])
                if z:
                    upper.setdefault(s, {})[i] = z
                if i in (e - 24, e, e + 24):
                    f, labels, g, pts = fingers[s]
                    p = deform(g, {b: D[b][i] for b in g}, len(pts))
                    z = intersections(p, f, labels, candidates(p, f))
                    if z:
                        digits.setdefault(s, {})[i] = dict(z)
        feet = np.minimum(*[mtx[s + "Foot"][:, 1, 3] for s in ["Left", "Right"]])
        assert (
            feet[e] > 0.3
            if k.endswith("_jump")
            else q["hip"][-1, 2] - q["hip"][0, 2] > 0.6
        )
        aim = D["Head"][e, :3, 2]
        result[k] = dict(
            source=m.digest(source),
            picks=picks,
            body=body,
            upper=upper,
            digits=digits,
            roll=roll,
            heading=float(np.rad2deg(np.arctan2(aim[0], aim[2]))),
            ankles=float(feet[e]),
        )
        if not original:
            write(out / "contact.json", result)
        print(k, len(body), len(upper), len(digits), flush=True)

    if original:
        write(out / "final.json", result)


if __name__ == "__main__":
    run()
