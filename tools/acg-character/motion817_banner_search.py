"""Reproduce the offline shaft trajectory proposal. Recheck fitted skin with motion817_banner.py.

The bounded fit minimizes acceleration and bend over the full roll. Its capsules
are search guides only. The integration module applies the final pelvis lift.
"""

from motion816_heavy import (
    h,
    np,
    mv,
    tr,
    fk,
    arms,
    chest,
    phase,
    ease,
    saved,
    pulse,
    geometry,
)
from motion816_blades import leg
from motion816_stage import STAGE, Study
from motion817_banner import OUT, FREE, STEM
from scipy.optimize import minimize
import torch as T


def search():
    s = Study(STAGE)
    h.b = h.source.b = s.b
    q = s.read(FREE)
    v = geometry()[STEM]
    out = OUT
    out.mkdir(parents=True, exist_ok=True)
    C, B = chest(q)
    t = phase(q)
    A = arms(q)
    M = q["rotation"]
    P = sum(z[2] for z in A.values()) / 2
    T.set_num_threads(1)
    T.set_default_dtype(T.float64)

    def d(x):
        return T.as_tensor(x, dtype=T.float64)

    def norm(x):
        return T.linalg.vector_norm(x, dim=-1)

    def unitvec(x):
        return x / norm(x)[..., None]

    def dot(x, y):
        return (x * y).sum(-1)

    def rel(x):
        return d(mv(tr(B), x - C))

    def rot(k, x):
        co, si = T.cos(x), T.sin(x)
        a = T.zeros_like(x)
        b = a + 1
        return T.stack(
            [
                [b, a, a, a, co, -si, a, si, co],
                [co, a, si, a, b, a, -si, a, co],
                [co, -si, a, si, co, a, a, a, b],
            ][k],
            -1,
        ).reshape(-1, 3, 3)

    def blocked(x):
        return T.relu(x).square().sum()

    w = d(ease(t, 6, 11) * (1 - ease(t, 31, 37)))
    ref = d(tr(B) @ M)
    c = rel(P)
    rods = d(v)
    # Sample tapered leg capsules along both bent chains in chest space.
    pts = []
    for side in h.SIDES:
        hip, knee, foot = [rel(k[1]) for k in leg(q, h.b, side)[1:]]
        toe = (
            foot
            + rel(
                leg(q, h.b, side)[-1][1]
                + leg(q, h.b, side)[-1][0] @ np.array([0, 0.12, 0])
            )
            - foot
        )
        for a, b, r, z in [
            (hip, knee, 0.11, 0.084),
            (knee, foot, 0.084, 0.062),
            (foot, toe, 0.062, 0.062),
        ]:
            for x in np.linspace(0, 1, 8):
                pts.append((a * (1 - x) + b * x, r * (1 - x) + z * x))
    for bone in ["Hips", "Spine", "Chest", "UpperChest", "Neck", "Head"]:
        pts.append(
            (rel(fk(q, h.b)[bone][1]), 0.14 if bone in ["Hips", "Head"] else 0.129)
        )
    legpoints = T.stack([x[0] for x in pts], 1)
    radii = d([x[1] for x in pts])
    U = d(B[:, 1])
    Y = d(C[:, 1])
    base = {s: [rel(x) for x in g] for s, g in A.items()}
    sockets = {s: (d(p), d(H)) for s, (p, H) in saved("banner_2h").items()}
    pm = sum(p for p, H in sockets.values()) / 2

    # Fit the pole in the intersection of shoulder reach, floor and body constraints.
    def func(z):
        raw = T.tensor(z.reshape(-1, 8), requires_grad=True)
        x = raw * w[:, None]
        a, b, e = x[:, :3].T
        new = rot(1, b) @ rot(2, e) @ rot(0, a) @ ref
        ctr = c + x[:, 3:6] * 0.35
        origin = ctr - new @ pm
        axis = new[:, :, 1]
        ground = (
            Y
            + dot(U, origin)
            + ((U[:, None, :] @ new) @ rods.T).squeeze(1).min(-1).values
        )
        dist = legpoints - origin[:, None]
        radial = norm(
            dist
            - axis[:, None] * dot(dist, axis[:, None]).clamp(-0.61, 1.56)[..., None]
        )
        cost = (
            (x**2).sum()
            + 40000 * blocked(0.017 - ground)
            + 16000 * blocked(radii - radial)
        )
        cost += (
            70 * raw.diff(dim=0).square().sum()
            + 490 * raw.diff(n=2, dim=0).square().sum()
        )
        # Transport the original pole vector along each shoulder-to-hand arc.
        for j, (s, (anchor, elbow, hand)) in enumerate(base.items()):
            p, H = sockets[s]
            target = origin + new @ p
            ray = unitvec(target - anchor)
            old = unitvec(hand - anchor)
            pivot = T.linalg.cross(old, ray)
            vec = elbow - anchor
            upper = (
                vec
                + T.linalg.cross(pivot, vec)
                + T.linalg.cross(pivot, T.linalg.cross(pivot, vec))
                / (1 + dot(ray, old))[:, None]
            )
            direction = unitvec(upper - ray * dot(ray, upper)[:, None])
            u = x[:, 6 + j]
            pole = (
                direction * T.cos(u)[:, None]
                + T.linalg.cross(ray, direction) * T.sin(u)[:, None]
            )
            length = norm(target - anchor)
            span = (norm(vec) ** 2 - norm(hand - elbow) ** 2 + length**2) / (2 * length)
            reach = (norm(vec) ** 2 - span**2).clamp_min(0.00010).sqrt()
            E = anchor + span[:, None] * ray + reach[:, None] * pole
            cost += 65000 * blocked(length - 0.356) + 4500 * blocked(0.155 - length)
            cost += 9500 * blocked(0.192 - E[:, 0] * (1 if j == 0 else -1))
            cost += 80 * blocked(0.595 - dot(unitvec(target - E), new @ H[:, 1]))
            cost += 2500 * blocked(0.165 - norm(E - legpoints[:, -3]))
            cost += 1200 * (E.diff(n=2, dim=0).square().sum())
        cost.backward()
        return cost.item(), raw.grad.numpy().ravel()

    z = np.zeros((len(t), 8))
    z[:, 4] = 0.33 * ease(t, 21, 25) * (1 - ease(t, 29, 33))
    z[:, 1] = 0.32 * ease(t, 15, 19) * (1 - ease(t, 28, 32))
    z[:, 5] = 0.42 * pulse(t, 14, 6)
    z[:, 2] = -0.19 * pulse(t, 14, 4)
    res = minimize(
        func,
        z.ravel(),
        jac=True,
        method="L-BFGS-B",
        options=dict(maxiter=440, ftol=1e-9),
    )
    print(res.fun, res.nit, flush=True)
    x = res.x.reshape(-1, 8) * w.numpy()[:, None]
    with (out / "high.npy").open("xb") as file:
        np.save(file, x)


if __name__ == "__main__":
    search()
