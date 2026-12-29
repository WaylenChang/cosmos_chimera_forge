"""603 two-link IK mechanics with a new world muzzle and shoulder constraint."""
from motion603_body import mv,tr,t
import motion747_prop as prop
import numpy as np
from motion782_body import GOAL
def arms(X, A, dimensions, core, anchor):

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
    base = T(X[:, :3] + A[-1])
    yaw, elevation, tilt = T(np.deg2rad(X[:, 3:6])).T
    strength = 1 - t.cos(t.linspace(0, 2 * np.pi, n, dtype=t.float64))
    maxdev = 0.55 + 0.45 * t.minimum(strength * 4, t.ones_like(strength))

    def calculate():
        z = t.cat([anchor[0], x[1:], anchor[0]], 0) if anchor else t.cat([x, x[:1]], 0)
        u = z * maxdev[:, None]
        M = mat(yaw, 1) @ mat(-elevation, 0) @ mat(tilt, 2)
        ctr = base - M @ T(prop.REF) + 0.022 * u[:, :3]
        phase=t.arange(n,dtype=t.float64)-64
        weight=t.exp(-.5*(phase/12).square())[:,None]
        ctr=ctr+weight*(T(GOAL)-M[64]@T(prop.MUZZLE)-ctr[64])
        pad=ctr+M@T(prop.PAD)-T(A[-1])
        loss = 10 * (z[:, :3] ** 2).sum() + 0.085 * (z[:, 6:] ** 2).sum()
        loss = (
            loss
            + 12 * (z.diff(dim=0) ** 2).sum()
            + 38 * (z.diff(n=2, dim=0) ** 2).sum()
        )
        loss=loss+(t.relu(.034-pad[:,1])*350).square().sum()+(t.relu(pad[:,1]-.068)*200).square().sum()
        result = {}
        for j, s in enumerate((1, -1)):
            local, palm = prop.palm(s)
            adj = mat(z[:, 6 + j] * 0.52, 1)

            H = M @ T(prop.tilt(s)) @ adj
            W = ctr + M @ T(prop.seat(s)) + H @ T(local)
            hand = H @ T(palm)
            shoulder = T(A[s])
            d = t.linalg.vector_norm(W - shoulder, dim=1, keepdim=True)
            a, b = dimensions[s]
            ax = unit(W - shoulder)
            length = t.clamp(d, min=0.145, max=a + b - 0.003)
            loss = (
                loss
                + ((d - length) / 0.0013).square().sum()
                + ((d - 0.290) / 0.115).square().sum()
            )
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
                    E[:, 1] - shoulder[:, 1] + 0.112 - t.relu(W[:, 1] - 1.24) * 0.6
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
            chest = T(core[:, 2])
            yaw0 = T(np.deg2rad(X[:, 6]))
            transverse = s * (
                (E[:, 0] - chest[:, 0]) * t.cos(yaw0)
                - (E[:, 2] - chest[:, 2]) * t.sin(yaw0)
            )
            loss = (
                loss
                + (t.relu(0.188 - transverse) * 180).square().sum()
                + (t.relu(0.169 - s * E[:, 0]) * 45).square().sum()
            )
            for v in (hand, E * 9, bend):
                loss = (
                    loss
                    + 0.95 * v.diff(dim=0).square().sum()
                    + 2.4 * v.diff(n=2, dim=0).square().sum()
                )
            result[s] = (W, E, hand)
        return loss, ctr, M, result

    opt = t.optim.LBFGS(
        [x], max_iter=185, line_search_fn="strong_wolfe", tolerance_change=1e-6
    )

    def closure():
        opt.zero_grad()
        loss = calculate()[0]
        loss.backward()
        return loss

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
