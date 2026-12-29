"""Move the elbow plane while preserving both hand transforms and all digit channels."""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
from motion794_stage import HOME, read, write, m
from motion434_screen import fk, skin_mesh
from motion431_legs import profile
from motion742_check import linear
from motion445_skin import test, classify
from human_deformation import unit
import numpy as np
from scipy.spatial.transform import Rotation as R


def turn(q, side, gain, d, a):
    n, _ = fk(d, a, q)
    p, A, E, W = [side + b for b in ("Shoulder", "UpperArm", "LowerArm", "Hand")]
    axis = unit(n[W][:, :3, 3] - n[A][:, :3, 3])
    Q = R.from_rotvec(axis * np.deg2rad(gain)[:, None]).as_matrix()
    world = {b: n[b][:, :3, :3] for b in (p, A, E, W)}
    world[A] = Q @ world[A]
    world[E] = Q @ world[E]
    t = q.copy()
    for b, c in [(p, A), (A, E), (E, W)]:
        t[c] = m.continuous(
            R.from_matrix(world[b].transpose(0, 2, 1) @ world[c]).as_quat()
        )
    nodes, D = fk(d, a, t)
    assert np.max(abs(n[W] - nodes[W])) < 1e-6
    return t, D


def run(side):
    _, d, a = m.read(HOME / "baseline" / m.MODEL)
    B = profile(d, a)
    names, x, _, _, faces, j, w = skin_mesh(d, a)
    labels = np.array(names)[j[np.arange(len(j)), w.argmax(1)]]
    groups = np.array([classify(b) for b in names])[j[np.arange(len(j)), w.argmax(1)]]
    torso = faces[(groups == "Trunk")[faces].any(1)]
    sign = 1 if side == "Left" else -1
    far = (labels == (side + "UpperArm")) & (
        (x[:, 0] - B[(side + "UpperArm")][0, 3]) * sign > 0.063
    )
    arm = faces[far[faces].all(1)]
    used = np.unique(np.vstack((arm, torso)))
    skin = linear(names, x[used], j[used], w[used])
    torso = np.searchsorted(used, torso)
    arm = np.searchsorted(used, arm)

    def check(D, ids):
        mats = (
            np.stack([D[b][ids, :3] for b in names], 1)
            .transpose(0, 1, 3, 2)
            .reshape(len(ids), -1, 3)
        )
        issues = {}
        for i, mat in zip(ids, mats):
            v = skin @ mat
            t = v[arm]
            lo, hi = t.min((0, 1)), t.max((0, 1))
            rows = torso
            for ax in np.argsort(hi - lo):
                z = v[:, ax]
                above_min, h = z >= lo[ax], z <= hi[ax]
                A, C, E = rows.T
                rows = rows[
                    (above_min[A] | above_min[C] | above_min[E]) & (h[A] | h[C] | h[E])
                ]
                if not len(rows):
                    break
            cnt = test(t, v[rows]) if len(rows) else 0
            if cnt:
                issues[int(i)] = cnt
        return issues

    folder = HOME / "mobile"
    result = {}
    for row in read(folder / "trial.json"):
        if not (
            row["camera"] == 446
            if side == "Right"
            else row["held"] == "gun" and "harpoon" in row["clip"]
        ):
            continue
        path = folder / (row["clip"] + ".npz")
        q = dict(np.load(path))
        total = len(q["time"])
        ids = np.arange(total)
        candidates = {}
        for angle in (0, 6, -6, 12, -12, 18, -18, 24, -24, 30, -30):
            u = np.clip((q["idx"] / 4 - 2) / 8, 0, 1)
            factor = (1 - u * u * (3 - 2 * u)) if side == "Right" else np.ones_like(u)
            new, D = turn(q, side, angle * factor, d, a)
            z = check(D, ids[::8])
            candidates[angle] = len(z)
            if not z:
                errors = check(D, ids)
                if not errors:
                    result[row["clip"]] = dict(
                        degrees=angle, samples=total, tests=candidates, kept_wrist=True
                    )
                    np.savez(folder / ("fixed_" + path.name), **new)
                    break
        print(row["clip"], candidates, flush=True)
    return result


if __name__ == "__main__":
    result = run("Right") | run("Left")
    assert len(result) == 8
    write(HOME / "mobile/elbow.json", result)
