"""Re-solve only the measured 486 greatsword attacks on the 428 bind. Preserve the 499 event contract."""

import json
from functools import lru_cache
import numpy as np
import torch as t
from motion712_melee import BASE, read, SRC, MODEL, sha256, elbow_cost, require
import motion495_body as design
import motion714_screen as screen
from motion495_body import FRONT, SWEEP
from motion499_stage import EVENT
from motion434_screen import fk

OUT = BASE / "motion721"
CLIPS = (FRONT, SWEEP)

study = lru_cache(maxsize=2)(design.study)


def contact(shoulder, E, W, hand, s):
    k = FRONT if len(W) == 30 else SWEEP
    i, anchor = EVENT[k]
    loss = elbow_cost(shoulder, E, W, hand, s)
    # In both cylindrical grips the blade axis survives local adjustment about the handle.
    if k == SWEEP:
        normalize = t.nn.functional.normalize
        U = s * normalize(E - shoulder)
        L = normalize(W - E)
        normal = normalize(t.linalg.cross(L, U))
        upper = t.stack([U, normal, t.linalg.cross(U, normal)], dim=2)
        X = study(k)
        turn, lean, _, _, x, _, rise = X[:, 7:].T
        rotation = design.rot
        frame = (
            rotation("y", turn)
            @ rotation("x", lean)
            @ rotation("z", -x * 63)
            @ rotation("y", -s * (21 + 0.27 * rise))
            @ rotation("z", s * (rise - 2))
        )
        upper = t.as_tensor(frame.transpose(0, 2, 1), dtype=upper.dtype) @ upper
        thumb = hand[:, :, 2]
        bend = hand[:, :, 0] * (s * 0.99951) - hand[:, :, 1] * 0.0313
        spoke = (
            thumb - (bend + L) * ((thumb * L).sum(1) / (1 + (bend * L).sum(1)))[:, None]
        )
        radial = normalize(-U * s + L * (L * U * s).sum(1)[:, None])
        loss = loss + 7600 * t.relu(0.086 - (spoke * radial).sum(1)).square().sum()
        loss = (
            loss
            + 230 * upper.diff(n=2, dim=0).square().sum()
            + 120 * hand.diff(n=2, dim=0).square().sum()
        )
        loss = (
            loss
            + 1800
            * t.relu(t.linalg.vector_norm(upper.diff(dim=0), dim=(1, 2)) - 0.235)
            .square()
            .sum()
        )
    if s == 1:
        local, palm = design.prop.palm(s, False)
        frame = hand @ hand.new_tensor(palm.T)
        ctr = W - frame @ hand.new_tensor(local)
        axis = frame[:, :, 1]
        world = ctr + 0.76 * axis
        u = world[i] - world.new_tensor(anchor)
        v = 15 * (world[i + 1] - world[i - 1])
        velocity = world.new_tensor(
            [0.0, -5.0, 2.9] if k == FRONT else [5.2, -0.25, 0.0]
        )
        loss = (
            loss
            + ((u / (0.005 if k == SWEEP else 0.004)) ** 2).sum()
            + (((v - velocity) / 0.15) ** 2).sum()
        )
        loss = (
            loss
            + 1900 * world.diff(n=2, dim=0).square().sum()
            + 130 * axis.diff(n=2, dim=0).square().sum()
        )
    return loss


def check(doc, arr):
    rows = {}
    for k in CLIPS:
        path = OUT / "body" / (k + ".npz")
        q = dict(np.load(path))
        m, d = fk(doc, arr, q)
        rep = screen.metrics(495, k, design, q, m, d)
        i, target = EVENT[k]
        point = q["origin"] + 0.76 * q["rotation"][:, :, 1]
        vel = 15 * (point[i + 1] - point[i - 1])
        speed = float(np.linalg.norm(vel))
        align = float(vel @ q["rotation"][i, :, 2] / speed)
        err = float(np.linalg.norm(point[i] - target))
        valid = (
            err < 0.1
            and speed > 2
            and align > 0.90
            and point[i, 2] > 0.9
            and (vel[0] > 4 if k == SWEEP else vel[1] < -2)
        )
        rep.update(
            offset_mm=1000 * err,
            alignment=align,
            reference=target,
            frame=i,
            point=point[i].tolist(),
            velocity_mps=vel.tolist(),
            speed=speed,
            ok=bool(valid),
            sha=sha256(path.read_bytes()).hexdigest(),
        )
        rows[k] = rep
        print(
            k,
            "point",
            point[i].round(3),
            "vel",
            vel.round(2),
            "offset",
            round(1000 * err, 1),
            "align",
            round(align, 3),
            "step",
            round(rep["step_max"], 2),
            *[[round(a, 3) for a in rep[side].values()] for side in ["Left", "Right"]],
            flush=True,
        )
    (OUT / "direction.json").write_text(json.dumps(rows, indent=2))
    return rows


def run():
    raw, doc, arr = read(SRC / "amemori_sumiha.glb")
    require(sha256(raw).hexdigest() == MODEL, "428")
    design.OUT = OUT / "body"
    design.CLIPS = CLIPS
    design.solve(doc, arr, contact)
    rows = check(doc, arr)
    require(all(rep["ok"] for rep in rows.values()), "499 event")
    screen.OUT = OUT
    screen.items = lambda: [(495, k, design.OUT / (k + ".npz"), design) for k in CLIPS]
    screen.main(False)
    screen.main(True)
    import motion495_verify as verify

    verify.OUT = OUT / "body"
    for k in CLIPS:
        result = verify.setup(k)
        verify.views(k, *result)


if __name__ == "__main__":
    run()
