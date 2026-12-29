"""Distribute individual angular impulses without changing either palm frame."""

from motion824_stage import (
    base,
    c,
    SIDES,
    read,
    HOME,
    world,
    read_pose,
    check,
    shared,
)
from motion823_fair import free_turn
from motion823_arms import PARTS, project
from motion821_arms import ramp
from motion822_solve import quat
from motion822_body import np, unit, dot, norm
from motion810_blades import tr, swing
from motion822_check import increments
from scipy.spatial.transform import Rotation


def balance(q, W, side, cut, hz):
    step = hz // 30
    names = [side + n for n in PARTS]
    t = q["time"] * 30
    support = ramp((t - max(0, cut + 1)) / 0.86) * ramp((t[-1] - t) / 1.7)
    C0 = W["UpperChest"][0]
    (S, C), (U, A), (L, E), (H, P) = [W[n] for n in names]
    length = norm(A - C), norm(E - A), norm(P - E)
    limit = dot(unit(P - E), H[:, :, 1]).min() - 0.03
    chest = C0[:, :, 1]

    def score(vals):
        v = increments(np.stack([x[::step] for x in vals], axis=1))
        err = np.diff(v, axis=0)
        return err, np.sum(np.maximum(0, norm(err) - 22.2) ** 2) + np.sum(
            np.maximum(0, norm(v) - 40) ** 2
        )

    err, cost = score([q[n] for n in names])
    if cost < 0.01:
        return
    for j in range(52):
        a = norm(err)
        if a.max() <= 24.75:
            break
        # Spread the second difference into a short smooth pulse. If the
        # incoming velocity is protected, ease into the following frame.
        field = np.zeros((len(P), 4, 3))
        for i, bone in np.argwhere(a > 22.2):
            d = t - (i + 1)
            g = np.exp(-((d / 0.77) ** 2)) - 0.47 * np.exp(
                -(((abs(d) - 1.14) / 0.70) ** 2)
            )
            field[:, bone] += (
                g[:, None] * (err[i, bone] / a[i, bone]) * np.deg2rad(a[i, bone] - 22.2)
            )
        field *= support[:, None, None]
        refs = np.stack([C0, S, U, L], axis=1)
        free = free_turn(
            (refs @ field[..., None])[..., 0], np.stack([C, A, E, P], axis=1)
        )
        x = np.stack([S, U, L, H], axis=1)
        local = refs.swapaxes(-2, -1) @ x
        best = cost
        new = None
        for scale in (1.1, 0.62, 0.23, 0.08):
            R = (
                Rotation.from_rotvec((free * scale).reshape(-1, 3))
                .as_matrix()
                .reshape(x.shape)
            )
            D = refs.swapaxes(-2, -1) @ R @ refs @ local
            T = C0 @ D[:, 0]
            V = T @ D[:, 1]
            F = V @ D[:, 2]
            X = C + ((T @ tr(S)) @ (A - C)[..., None])[..., 0]
            Y = X + ((V @ tr(U)) @ (E - A)[..., None])[..., 0]
            old = ((F @ tr(L)) @ (P - E)[..., None])[..., 0]
            Z, B = X, Y
            for n in range(6):
                Z, B = project(C, Z, B, P, length, 0.65)
            if abs(norm(B - Z) - length[1]).max() > 1e-8:
                continue
            if norm(Z - A).max() > 0.016 or norm(B - E).max() > 0.02:
                continue
            ray = unit(P - Z)
            pole = B - Z - ray * dot(ray, B - Z)[:, None]
            if (
                dot(pole, chest).max() >= 0
                or dot(unit(P - B), H[:, :, 1]).min() < limit
            ):
                continue
            M = swing(X - C, Z - C) @ T
            N = swing(Y - X, B - Z) @ V
            forearm = swing(old, P - B) @ F
            vals = [
                quat(tr(r) @ p) for r, p in zip((C0, M, N, forearm), (M, N, forearm, H))
            ]
            nxt, test = score(vals)
            if test < best:
                best = test
                new = (M, N, forearm, Z, B, nxt, vals)
        if new is None:
            break
        S, U, L, A, E, err, vals = new
        for key, v in zip(names, vals):
            q[key] = v
        cost = best


def apply(s):
    plans = read(HOME / "824d" / "plans.json")
    scores = read(HOME / "824d" / "arms.json")
    edits = {}
    for k in sorted(scores, key=lambda x: x in s.routes):
        route = s.routes.get(k)
        prior = edits.get(route["from"]) if route else None
        if prior is None and scores[k]["motion"]["delta"] <= 25:
            continue
        q = read_pose(s, k)
        if prior is not None:
            shared(q, prior, route)
        W = world(q, s.b)
        for side in SIDES:
            balance(q, W, side, route["tick"] if route else -1, plans[k]["hz"])
        if prior is not None:
            shared(q, prior, route)
        after = check(q, s.b)
        if (
            any(after[side]["rev"] or after[side]["pole"] > 0 for side in SIDES)
            or after["motion"]["frame"] > 45
            or after["motion"]["native"] > 20
        ):
            print("reject", k, after, flush=True)
            if prior is not None:
                raise ValueError(k)
            continue
        print(
            k,
            round(scores[k]["motion"]["delta"], 2),
            round(after["motion"]["delta"], 2),
            flush=True,
        )
        edits[k] = q
    return edits


if __name__ == "__main__":
    apply(c.Study(base.STAGE.with_name("motion824d")))
