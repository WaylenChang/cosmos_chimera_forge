"""610 two-bone formulation with grip-length-aware torso, target and leverage terms."""

import torch as t
import numpy as np
import motion757_prop as prop
from motion610_body import GROUND, FRONT, EVENT, mv, tr


def arms(X, A, dimensions, core, anchor, k, arm_cost=None):

    def T(a):
        return t.as_tensor(a, dtype=t.float64)

    def unit(v):
        return v / t.linalg.vector_norm(v, dim=-1, keepdim=True)

    def rot(x):
        # Right-handed elementary rotations, one per frame
        s, c = t.sin(x), t.cos(x)
        o = s * 0
        return t.stack([o + 1, o, o, o, c, -s, o, s, c], 1).reshape(-1, 3, 3)

    def mat(x, i):
        return t.roll(rot(x), shifts=(i, i), dims=(1, 2))

    n = len(X)
    x = t.zeros((n - 1, 10), dtype=t.float64, requires_grad=True)
    base = T(X[:, :3])
    yaw, elevation, tilt = T(np.deg2rad(X[:, 3:6])).T
    strength = 1 - t.cos(t.linspace(0, 2 * np.pi, n, dtype=t.float64))
    maxdev = 0.55 + 0.45 * t.minimum(strength * 4, t.ones_like(strength))

    def calculate():
        z = t.cat([anchor[0], x[1:], anchor[0]], 0) if anchor else t.cat([x, x[:1]], 0)
        u = z * maxdev[:, None]
        ctr = base + 0.036 * u[:, :3]
        M = (
            mat(yaw + 0.11 * u[:, 3], 1)
            @ mat(-elevation + 0.11 * u[:, 4], 0)
            @ mat(-tilt + 0.09 * u[:, 5], 2)
        )
        loss = (
            5 * z[:, 5].square().sum()
            + 6 * t.relu(-elevation - 1.2).clamp(max=0.4).dot(z[:, 4].square())
            + (z[:, :6] ** 2).sum()
            + 0.085 * (z[:, 6:] ** 2).sum()
        )
        # Keep the front face on the forward corridor despite the longer hand baseline.
        strike = 4 * EVENT[k]
        marker = T(prop.mark(k))
        if k != FRONT and k != GROUND:
            marker = marker[[2, 1, 0]]
        point = ctr + M @ marker
        if k != GROUND:
            goal = T(GOAL[k])
            phase = t.arange(n, dtype=t.float64) - strike
            slope = T([0.007, -0.045, 0.002] if k == FRONT else [0.048, 0.002, 0.005])
            err = point - goal - phase[:, None] * slope
            loss = loss + (err[strike] * 1020).square().sum()
            loss = (
                loss + (err * t.exp(-(phase[:, None] / 4).square()) * 57).square().sum()
            )
            loss = loss + (point.diff(n=2, dim=0) * 155).square().sum()

        if k == GROUND:
            j = 4 * EVENT[k]
            center_x = ctr[:, 0] + M[:, 0, 1] * 0.52 + M[:, 0, 2] * 0.15
            loss = loss + ((center_x[j - 4 : j + 6]) * 13).square().sum()
            phase = t.arange(n, dtype=t.float64) - j
            p = T(prop.geometry(k)[0])
            loss = (
                loss
                + (
                    ((M[:, 0, 1] + 0.53 * t.exp(-(phase / 15).square())) * 36).square()
                ).sum()
            )
            loss = (
                loss
                + (t.relu(0.607 - point[:, 2]) * t.exp(-(phase / 7).square()) * 87)
                .square()
                .sum()
            )
            loss = loss + ((point.diff(n=2, dim=0)) * 153).square().sum()
            lowest = (M[:, 1] @ p.T).min(1).values + ctr[:, 1]
            loss = (
                loss
                + (
                    t.relu(
                        0.002
                        + (0.032 if refine else 0.03) * t.relu(-phase).clamp(max=2)
                        + (0.004 if refine else 0.03) * t.relu(phase).clamp(max=2)
                        - lowest
                    )
                    * 1300
                )
                .square()
                .sum()
                + (
                    (lowest[j] - (0.0020 if refine else 0.0015))
                    * (6300 if refine else 3900)
                ).square()
                + ((z[j, 4]) * 6).square()
            )
        loss = (
            loss
            + 12 * (z.diff(dim=0) ** 2).sum()
            + 38 * (z.diff(n=2, dim=0) ** 2).sum()
        )
        # Keep finial and rear knuckles in front of the supporting hip.
        tail = ctr - 0.366 * M[:, :, 1]
        guard = (
            t.exp(-((t.arange(n, dtype=t.float64) - 95) / 9).square())
            if k == GROUND
            else 1
        )
        pelvis = T(core[:, 0])
        front = (tail[:, 2] - pelvis[:, 2]) * 0.82 + 0.56 * (
            tail[:, 0] - pelvis[:, 0]
        ).abs()
        loss = loss + (t.relu(0.205 - front) * 510 * guard).square().sum()
        loss = (
            loss
            + (t.relu(0.217 - t.linalg.vector_norm(tail - pelvis, dim=1)) * 590 * guard)
            .square()
            .sum()
        )
        loss = loss + (t.relu(0.045 - tail[:, 2]) * 360 * guard).square().sum()
        if k == FRONT:
            loss = loss + (t.relu(0.222 - ctr[:, 2]) * 260).square().sum()
        result = {}
        for j, s in enumerate((1, -1)):
            local, palm = prop.palm(s)
            adj = mat(z[:, 6 + j] * 0.52, 1)

            H = M @ adj
            W = ctr + H @ T(local)
            hand = H @ T(palm)
            if s == 1:
                loss = loss + (t.relu(0.070 - W[:, 2]) * 390 * guard).square().sum()
            shoulder = T(A[s])
            d = t.linalg.vector_norm(W - shoulder, dim=1, keepdim=True)
            a, b = dimensions[s]
            ax = unit(W - shoulder)
            length = t.clamp(d, min=0.132, max=a + b - 0.003)
            loss = (
                loss
                + (
                    (d - length)
                    / ((0.00018 if refine else 0.00053) if k == GROUND else 0.0013)
                )
                .square()
                .sum()
                + ((d - 0.290) / 0.115).square().sum()
            )
            if arm_cost:
                # Keep a reach penalty, but close the actual triangle inside the safe extension limit.
                length = t.clamp(d, min=abs(a - b) + 0.0005, max=a + b - 0.0005)
            along = (length**2 + a * a - b * b) / (2 * length)
            initial = T([1.1 * s, -0.53, -0.08]) + ax * 0
            tangent = unit(t.linalg.cross(ax, initial))
            ref = t.linalg.cross(tangent, ax)
            ang = z[:, 8 + j : 9 + j] * 0.57 * s
            bend = t.cos(ang) * ref + t.sin(ang) * tangent
            E = shoulder + along * ax + bend * t.sqrt(a * a - along * along)
            L = unit(W - E)
            fore = mv(tr(hand), L)
            normal = unit(t.linalg.cross(L, s * (E - shoulder)))
            twist = (normal * hand[:, :, 2]).sum(1)
            loss = (
                loss
                + 4.1 * (1 - twist).square().sum()
                + 130 * t.relu(0.40 - twist).square().sum()
                + 3200
                * t.relu(
                    E[:, 1]
                    - shoulder[:, 1]
                    + 0.112
                    - t.relu(ctr[:, 1] - 1.215) * 0.90
                    - t.relu(1.10 - ctr[:, 1]) * 0.3
                )
                .square()
                .sum()
            )
            loss = (
                loss
                + ((1 - s * fore[:, 0]) * 19).square().sum()
                + (fore[:, 2] * 4.0).square().sum()
            )
            loss = (
                loss
                + (t.relu(fore[:, 2].abs() - 0.28) * 53).square().sum()
                + (t.relu(0.81 - s * fore[:, 0]) * 60).square().sum()
            )
            if k == GROUND:
                loss = (
                    loss
                    + (t.relu(fore[:, 2].abs() - 0.30) * 160).square().sum()
                    + 14 * bend.diff(n=2, dim=0).square().sum()
                )
            for point, radius in [
                (E, 0.092),
                ((E + shoulder) * 0.5, 0.072),
                ((E + W) * 0.5, 0.053),
            ]:
                loss = (
                    loss
                    + 27000
                    * t.relu(
                        radius
                        - t.linalg.vector_norm(
                            t.linalg.cross(point - ctr, M[:, :, 1]), dim=1
                        )
                    )
                    .square()
                    .sum()
                )
            if s == 1:
                rel = T(core) - ctr[:, None]
                projections = (
                    rel
                    - t.clamp((rel * M[:, None, :, 1]).sum(2), -0.38, 0.71)[:, :, None]
                    * M[:, None, :, 1]
                )
                loss = (
                    loss
                    + 52000
                    * t.relu(
                        (0.146 if k == GROUND else 0.179)
                        - t.linalg.vector_norm(projections, dim=2)
                    )
                    .square()
                    .sum()
                )
            chest = T(core[:, 2])
            yaw0 = T(np.deg2rad(X[:, 6]))
            transverse = s * (
                (E[:, 0] - chest[:, 0]) * t.cos(yaw0)
                - (E[:, 2] - chest[:, 2]) * t.sin(yaw0)
            )
            loss = (
                loss
                + (t.relu((0.096 if k == GROUND else 0.163) - transverse) * 165)
                .square()
                .sum()
                + (t.relu(0.139 - s * E[:, 0]) * 42).square().sum()
            )
            for v in (hand, E * 9, bend):
                loss = (
                    loss
                    + 0.95 * v.diff(dim=0).square().sum()
                    + 2.4 * v.diff(n=2, dim=0).square().sum()
                )
            if k == GROUND:
                for v in (hand.reshape(n, -1), E * 8, W * 9, L, normal, bend):
                    loss = (
                        loss
                        + 9000
                        * t.relu(t.linalg.vector_norm(v.diff(dim=0), dim=1) - 0.157)
                        .square()
                        .sum()
                        + 430 * v.diff(n=2, dim=0).square().sum()
                    )
            if k == GROUND and refine and s == -1:
                head = T(core[:, 5]) + T([0, 0.084, 0.014])
                for delta in (
                    W,
                    W - 0.22 * (W - E),
                    W - 0.42 * (W - E),
                    ctr + 0.245 * M[:, :, 1],
                ):
                    loss = (
                        loss
                        + 190000
                        * t.relu(0.185 - t.linalg.vector_norm(delta - head, dim=1))
                        .square()
                        .sum()
                    )
            if arm_cost is not None:
                loss = loss + arm_cost(shoulder, E, W, hand, s, ground=(k == GROUND))
            result[s] = (W, E, hand)
        return loss, ctr, M, result

    opt = t.optim.LBFGS(
        [x],
        max_iter=(845 if arm_cost and k == GROUND else 270 if arm_cost else 185),
        line_search_fn="strong_wolfe",
        tolerance_change=1e-6,
    )

    def closure():
        opt.zero_grad()
        loss = calculate()[0]
        loss.backward()
        return loss

    refine = False
    opt.step(closure)
    if k == GROUND:
        refine = True
        opt = t.optim.LBFGS(
            [x], max_iter=475, line_search_fn="strong_wolfe", tolerance_change=1e-7
        )
        opt.step(closure)
    with t.no_grad():
        _, ctr, M, sol = calculate()
        if not anchor:
            anchor.append(x[:1].detach().clone())
        return (
            ctr.numpy(),
            M.numpy(),
            {s: tuple(v.numpy() for v in seq) for s, seq in sol.items()},
        )


GOAL = {}
