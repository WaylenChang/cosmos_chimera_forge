"""Solve the observed 486 greatsword brace from 428 bind-space with a chest clearance constraint."""

import torch as t
from motion712_melee import BASE, read, SRC, MODEL, sha256, elbow_cost, require
import motion495_body as design
import motion714_screen as screen
from motion495_body import BLOCK

OUT = BASE / "motion717"


def contact(shoulder, E, W, hand, s):
    loss = elbow_cost(shoulder, E, W, hand, s)
    if s == 1:
        # The left palm braces the blade flat, so its rigid frame determines the blade.
        local, palm = design.prop.palm(s, True)
        blade = hand @ hand.new_tensor(palm.T)
        ctr = W - blade @ hand.new_tensor(local)
        axis = blade[:, :, 1]
        # Keep the guard and the first section of steel on the forward side of the upper torso.
        margin = ctr[:, 2] + 0.132 * axis[:, 2] - shoulder[:, 2]
        loss = (
            loss
            + (260 * t.relu(0.121 - margin)).square().sum()
            + (22 * t.relu(-0.18 - axis[:, 2])).square().sum()
        )
        loss = (
            loss
            + 350 * ctr.diff(n=2, dim=0).square().sum()
            + 35 * blade.diff(n=2, dim=0).square().sum()
        )
    return loss


def run():
    raw, doc, arr = read(SRC / "amemori_sumiha.glb")
    require(sha256(raw).hexdigest() == MODEL, "428")
    design.OUT = OUT / "body"
    design.CLIPS = (BLOCK,)
    design.solve(doc, arr, contact)
    path = design.OUT / (BLOCK + ".npz")
    screen.OUT = OUT
    screen.items = lambda: [(495, BLOCK, path, design)]
    screen.main(False)
    screen.main(True)


def audit():
    import json
    import numpy as np
    from scipy.spatial.transform import Rotation as R, Slerp
    from motion434_screen import fk
    from motion445_skin import deform_blocks
    import motion495_verify as verify
    import motion431_contact as distance
    from motion702_contact import groups

    verify.OUT = OUT / "body"
    _, doc, arr = read(SRC / "amemori_sumiha.glb")
    q, data, d, labels = verify.setup(BLOCK)
    verify.views(BLOCK, q, data, d, labels)
    names, x, _, _, faces, j, w = data
    chunks, pairs = groups((names, x, None, faces, j, w, None))
    p = dict(np.load(verify.OUT / (BLOCK + "_prop.npz")))
    assert all(np.array_equal(p[k][::8], q[k]) for k in ("origin", "rotation"))
    u = p["time"]
    t0 = q["time"]
    assert np.allclose(u[::8], t0) and len(u) == 249
    dense = {
        b: Slerp(t0, R.from_quat(z))(u).as_quat()
        for b, z in q.items()
        if z.shape == (32, 4)
    }
    dense.update(**p, hip=np.stack([np.interp(u, t0, col) for col in q["hip"].T], 1))
    m, delta = fk(doc, arr, dense)
    report = screen.metrics(495, BLOCK, design, dense, m, delta)
    geo = design.prop.geometry()
    mats = np.stack([delta[n][:, :3] for n in names], axis=1)
    torso = np.ascontiguousarray(
        faces[np.isin(labels[faces], ["Chest", "UpperChest", "Spine"]).any(1)],
        dtype=np.int32,
    )
    group = np.zeros(len(torso), dtype=np.int32)
    if not (
        distance.CACHE
        / ("distance_" + sha256(distance.C.encode()).hexdigest()[:12] + ".dll")
    ).exists():
        distance.CACHE = OUT
    measure = distance.binary()
    gaps = []
    hits = {}
    for i, mat in enumerate(mats):
        v = np.ascontiguousarray(deform_blocks(mat, j, w, x), dtype=np.float64)
        a = screen.hits(v, chunks, pairs)
        b = screen.broad((v - p["origin"][i]) @ p["rotation"][i], faces, labels, geo)
        if a or b:
            hits[i] = [a, b]
        sword = (geo[0] @ p["rotation"][i].T + p["origin"][i])[geo[2]]
        gap = min(
            measure(v, torso, group, part, 1)[0, 0]
            for part in np.array_split(sword, (len(sword) + 167) // 168)
        )
        gaps.append(float(1000 * np.sqrt(gap)))
        if i % 80 == 0:
            print("sample", i, "gap", round(gaps[-1], 2), len(hits), flush=True)
    report.update(
        chest_min_mm=min(gaps),
        chest_min_f30=int(np.argmin(gaps)) / 8,
        clearance_mm=gaps,
        hits=hits,
    )
    (OUT / "dense.json").write_text(json.dumps(report, indent=2, default=int))
    print(
        "clearance", min(gaps), report["chest_min_f30"], "hits", len(hits), flush=True
    )
    require(not hits and min(gaps) > 0, "Dense contact")


if __name__ == "__main__":
    import sys

    if "--audit" in sys.argv:
        audit()
    else:
        run()
