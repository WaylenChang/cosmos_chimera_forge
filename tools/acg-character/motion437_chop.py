"""437 standing cut. Re-solve from 431 observations under bilateral wrist costs."""

# ruff: noqa: E402 -- set worker thread limits before loading numerical libraries.
import os

for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[key] = "1"

import json
from types import FunctionType
import numpy as np
import torch as T

import motion431_chop as source
import motion431_contact as contact
import motion435_dense as dense
from motion431_chop import S, grip, read
from motion429_rig import require

OUT = dense.OUT.parent.parent / "motion437/chop"


def fit(gripdata, A, anchor, rotation, chest, head, clearance=None):
    T.set_num_threads(1)
    block = np.array(
        json.loads((dense.OUT / "kinematics.json").read_bytes())["edge"][23]
    )

    def t(x):
        return T.as_tensor(x, dtype=T.float64)

    def norm(x):
        return T.linalg.vector_norm(x, dim=-1, keepdim=True)

    def vec(x):
        return x / (norm(x) + 1e-12)

    def apply(r, x):
        return (r @ x[..., None]).squeeze(-1)

    def smooth(x):
        return 2 * x - x.roll(1, 0) - x.roll(-1, 0)

    def sq(x):
        return x.square().sum()

    aims = t(anchor[:-1])
    tools = t(rotation[:-1])
    shoulders = t(A[:-1])
    poles = t(
        np.stack([chest.apply([s * 0.68, -1, -0.23]) for s in (1, -1)], axis=1)[:-1]
    )
    _, _, points, _ = grip.geometry()
    handle_axis = grip.station(points, "Left")[1][:, 2]
    offset = t(np.array([gripdata[k]["wrist"] - [0, 0.1675, 0] for k in S]))
    eye = t(head[:-1])
    edge = t(gripdata["edge"] - [0, 0.1675, 0])
    # Position, orientation correction, and independent elbow swivel.
    p = T.zeros((32, 8), dtype=T.float64, requires_grad=True)
    opt = T.optim.LBFGS(
        [p], lr=1, max_iter=370, line_search_fn="strong_wolfe", tolerance_change=1e-8
    )

    def closure(out=False):
        opt.zero_grad()
        center = aims + p[:, :3] * 0.035
        x, y, z = (p[:, 3:6] * 0.125).unbind(1)
        o = x * 0
        one = o + 1
        r = T.stack([one, -z, y, z, one, -x, -y, x, one], 1).reshape(-1, 3, 3)
        # Orthonormalize the small tool correction without a singular exponential.
        u = vec(r[:, :, 0])
        v = vec(T.linalg.cross(u, r[:, :, 1]))
        r = T.stack([u, T.linalg.cross(v, u), v], 2) @ tools
        if out:
            target_residual = t(block) - apply(r, edge)[23] - center[23]
            require(norm(target_residual).item() < 0.001, "Unresolved impact residual")
            center = center.clone()
            center[23] += target_residual
        wrists = center[:, None, :] + apply(r[:, None], offset)
        d = wrists - shoulders
        dist = norm(d)
        axis = vec(d)
        tangent = vec(T.linalg.cross(axis, poles))
        normal = T.linalg.cross(tangent, axis)
        ang = p[:, 6:, None] * 0.36
        pole = normal * T.cos(ang) + tangent * T.sin(ang)
        a = 0.184
        b = np.hypot(0.188, 0.006)
        h = (a * a - b * b + dist**2) / (2 * dist)
        elbows = (
            shoulders + h * axis + pole * T.sqrt((a * a - h * h).clamp(min=0.00012))
        )
        fore = vec(wrists - elbows)
        # Radial deviation is more restricted than flexion. Bind thumb is +Z.
        local = fore @ r
        aim = apply(r, edge) + center
        if out:
            return center, r, elbows, wrists, aim, dist, local
        cost = sq(p[:, :3]) + sq(p[:, 3:6]) + 1.6 * sq(p[:, 6:])
        cost += sq((dist - 0.365).relu() / 0.001) + sq((0.205 - dist).relu() / 0.005)
        cost += (
            sq(local[:, :, 0] / 0.39)
            + sq(local[:, :, 1] / 0.28)
            + sq((1 - local[:, :, 2]) / 0.22)
        )
        cost += sq((local[:, :, 1].abs() - 0.42).relu() / 0.03) + sq(
            (local[:, :, 0].abs() - 0.60).relu() / 0.074
        )
        # Penalize bending in the actual hand bind frame. The grip station
        # slopes with the handle at the radial edge and the two grip normals
        # oppose each other. Use a tighter budget for thumb-side deviation.
        radial = t(handle_axis)
        distal = t(np.cross([1.0, 0.0, 0.0], handle_axis))
        away = (local * radial).sum(2)
        toward = (local * distal).sum(2)
        signed = local[:, :, 0] * t([1.0, -1.0])
        cost += sq((away - 0.26).relu() / 0.024) + sq((-away - 0.235).relu() / 0.023)
        cost += sq((signed.abs() - 0.37).relu() / 0.028)
        cost += sq((0.895 - toward).relu() / 0.018)
        cost += sq((local - local.roll(1, 0)) / 0.17)
        hinge = vec(T.linalg.cross(fore, elbows - shoulders))
        axis2 = vec(T.linalg.cross(fore, hinge))
        cost += sq((hinge - hinge.roll(1, 0)) / 0.22) + sq(smooth(hinge) / 0.14)
        cost += sq(((r[:, None, :, 1] * axis2).sum(2).neg() + 0.5).relu() / 0.042)
        direction = r[:, None, :, 1]
        turn = (direction * hinge).sum(2)
        cost += sq((turn - turn.roll(1, 0)) / 0.11) + sq(
            (turn - turn.roll(2, 0)) / 0.20
        )
        cost += sq((0.17 - norm(elbows[:, 0] - elbows[:, 1])).relu() / 0.01)
        cost += sq(
            (0.145 - norm(elbows - t(A[:-1].mean(1)[:, None, :] - [0, 0.17, 0]))).relu()
            / 0.008
        )
        cost += (
            sq(smooth(elbows) / 0.019)
            + sq(smooth(center) / 0.017)
            + sq(smooth(r) / 0.25)
        )
        cost += sq((aim[23] - aim[24]) / 0.003) + sq(aim[23, 0] / 0.028)
        # Pin the inherited target and constrain the loaded tool through the impact hold.
        cost += sq((aim[23] - t(block)) / 0.00055) + sq((aim[24] - t(block)) / 0.0020)
        for y in (0, 0.14, 0.34, 0.53):
            pos = center + r[:, :, 1] * y
            cost += sq((0.185 - norm(pos - eye)).relu() / 0.009)
        if clearance is not None:
            # Keep the finite shaft outside the crown and ribbon volume at every station.
            d = eye - center
            along = (d * r[:, :, 1]).sum(1).clamp(-0.1675, 0.699)
            near = center + r[:, :, 1] * along[:, None]
            cost += sq((clearance - norm(near - eye)).relu() / 0.003)
        cost.backward()
        return cost

    opt.step(closure)

    def array(a):
        b = a.detach().numpy()
        return np.concatenate([b, b[:1]])

    return [array(b) for b in closure(True)]


def isolated(function, **deps):
    """Substitute dependencies in a private namespace without patching any module."""
    fn = FunctionType(
        function.__code__,
        {**function.__globals__, **deps},
        function.__name__,
        function.__defaults__,
        function.__closure__,
    )
    fn.__kwdefaults__ = function.__kwdefaults__
    return fn


def build(clearance=0.27):
    _, doc, arr = read(dense.prior.STAGE / dense.base.MODEL)
    solve = isolated(source.solve, fit=fit)
    solve(doc, arr, output=OUT, clearance=clearance)
    k = json.loads((OUT / "kinematics.json").read_bytes())
    old = json.loads((dense.OUT / "kinematics.json").read_bytes())
    print(
        "impact drift mm",
        1000 * np.linalg.norm(np.array(k["edge"][23]) - old["edge"][23]),
        flush=True,
    )
    print("peak wrist", [(s, max(k["sides"][s]["wrist_deg"])) for s in S], flush=True)
    high = isolated(dense.dense, OUT=OUT)
    isolated(dense.build, MODEL=OUT / "character.glb", dense=high)()


def setup():
    m = contact
    inputs = isolated(m.inputs, MODEL=OUT / "character.glb", REVISION=437, DIVISIONS=8)
    doc, arr, world, inv, grid, joints, parents, axe, x, ix, metrics, errors, digest = (
        inputs()
    )
    path = OUT.parent / "contact"
    path.mkdir(exist_ok=True, parents=True)
    isolated(m.wrist_components, OUT=path, DIVISIONS=8)(world, inv, grid)
    target = np.array(
        json.loads((dense.OUT / "kinematics.json").read_bytes())["edge"][23]
    )
    cyl = target[[0, 2]] + [0, 0.105]
    edge = grip.solve(doc, arr)["edge"]
    stroke = (axe @ np.r_[edge, 1])[:, :3]
    gap = np.linalg.norm(stroke[:, [0, 2]] - cyl, axis=1) - 0.105
    head = x[ix[120:]].reshape(-1, 3)
    pts = head @ axe[:, :3, :3].transpose(0, 2, 1) + axe[:, :3, 3][:, None, :]
    over = np.linalg.norm(pts[:, :, [0, 2]] - cyl, axis=2) - 0.105
    at = np.argmin(gap)
    print(
        "first closest",
        at / 8,
        "edge mm",
        round(gap.min() * 1000, 3),
        "at k23",
        round(gap[184] * 1000, 3),
        "head vertex minimum",
        round(over.min() * 1000, 3),
        flush=True,
    )
    for info in metrics:
        print(
            {
                k: v
                for k, v in info.items()
                if k.startswith(("wrist", "forearm", "side"))
            },
            flush=True,
        )
    gripdata = grip.solve(doc, arr)
    delta = {}
    for side in S:
        goal = np.eye(4)
        goal[:3, 3] = gripdata[side]["wrist"]
        goal[:3, :3] = gripdata[side]["rotation"]
        test = np.linalg.inv(axe @ goal) @ world[side + "Hand"]
        delta[side] = dict(
            max_mm=1000 * float(np.linalg.norm(test[:, :3, 3], axis=1).max()),
            max_deg=float(
                np.degrees(source.R.from_matrix(test[:, :3, :3]).magnitude()).max()
            ),
        )
    require(at == 23 * 8 and abs(gap[at]) < 0.00001, "Strike drift")
    require(max(v["max_mm"] for v in delta.values()) < 0.5, "Interpolation drift")
    print("grip residual", delta, flush=True)
    check = dict(
        model_sha256=digest,
        grip=delta,
        impact_key=float(at / 8),
        old_target=target.tolist(),
        impact=stroke[184].tolist(),
        min_edge_mm=float(gap.min() * 1000),
        min_head_vertex_mm=float(over.min() * 1000),
        edge_gap_mm=(gap * 1000).tolist(),
        head_vertex_gap_mm=(over.min(axis=1) * 1000).tolist(),
        wrists=[
            {
                k: v
                for k, v in info.items()
                if k.startswith(("wrist", "forearm", "side"))
            }
            for info in metrics
        ],
    )
    (path / "grip.json").write_text(json.dumps(check, indent=2, default=float))
    return (
        doc,
        arr,
        world,
        inv,
        grid,
        joints,
        parents,
        axe,
        x,
        ix,
        metrics,
        digest,
        path,
    )


def digits(data):
    import csv

    doc, arr, world, inv, grid, joints, parents, axe, x, ix, metrics, digest, path = (
        data
    )
    skin = contact.skin
    inverse = np.linalg.inv(axe)
    measure = contact.binary()
    rows = []
    for side in S:
        groups, f, _, rest = skin.surface(doc, arr, side)
        labels = ["Hand", *contact.h.DIGITS]
        weights = np.zeros((len(rest), 7))
        for name, (idx, coords) in groups.items():
            digit = next(
                (i for i, s in enumerate(labels) if name.startswith(side + s)), 6
            )
            weights[idx, digit] += coords[:, 3]
        regions = weights[f].sum(axis=1).argmax(axis=1)
        mask = regions < 6
        f = np.ascontiguousarray(f[mask], dtype=np.int32)
        ids = np.ascontiguousarray(regions[mask], dtype=np.int32)
        coords = np.zeros_like(rest, dtype=float)
        mats = {k: inverse @ world[k] @ inv[k] for k in groups}
        for key in range(len(grid)):
            coords.fill(0)
            for name, (idx, pts) in groups.items():
                coords[idx] += pts @ mats[name][key, :3].T
            gap = measure(coords, f, ids, x[ix[:120]], len(labels))
            for label, (dist, face, tid, hits) in zip(labels, gap):
                rows.append(
                    dict(
                        side=side,
                        key=key / 8,
                        region=label,
                        clearance_mm=float(np.sqrt(dist) * 1000),
                        touch_faces=int(hits),
                    )
                )
    with (path / "hand_regions.csv").open("w", encoding="utf-8-sig", newline="") as fp:
        writer = csv.DictWriter(fp, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    for side in S:
        for label in labels:
            gaps = [
                r["clearance_mm"]
                for r in rows
                if r["side"] == side and r["region"] == label
            ]
            print(side, label, round(min(gaps), 3), round(max(gaps), 3), flush=True)


def audit():
    import csv

    doc, arr, world, inv, grid, joints, parents, axe, x, ix, metrics, digest, path = (
        setup()
    )
    m = contact
    measure = m.binary()
    transform, f, g, own = m.mesh(doc, arr, joints, parents)
    inverse = np.linalg.inv(axe)
    mats = {k: inverse @ world[k] @ inv[k] for k in joints}
    rows = []
    for key, t in enumerate(grid):
        pos = transform({name: a[key] for name, a in mats.items()})
        for what, tri, off in [("Handle", ix[:120], 0), ("Head", ix[120:], 120)]:
            values = measure(pos, f, g, x[tri], len(m.GROUPS))
            for group, (dist, face, tid, hits) in zip(m.GROUPS, values):
                rows.append(
                    dict(
                        key=key / 8,
                        seconds=t,
                        axe=what,
                        group=group,
                        min_mm=round(float(np.sqrt(dist)) * 1000, 5),
                        touch_faces=int(hits),
                        node=doc["nodes"][own[int(face)]]["name"],
                        character_tri=int(face),
                        axe_tri=int(tid) + off,
                    )
                )
        if key % 32 == 0:
            print(key, "of 256", flush=True)
    with (path / "contacts.csv").open("w", encoding="utf-8-sig", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    worst = []
    for group in m.GROUPS:
        for what in ["Handle", "Head"]:
            subset = [r for r in rows if r["group"] == group and r["axe"] == what]
            a = min(subset, key=lambda r: (r["min_mm"], -r["touch_faces"]))
            worst.append(
                dict(a, samples_with_contact=sum(r["touch_faces"] > 0 for r in subset))
            )
            print(
                group,
                what,
                a["key"],
                a["min_mm"],
                a["touch_faces"],
                a["node"],
                flush=True,
            )
    (path / "summary.json").write_text(
        json.dumps(
            dict(
                closest=worst,
                triangles=len(f),
                samples=len(grid),
                model_sha256=digest,
                revision=437,
                divisions=8,
            ),
            indent=2,
            default=float,
        )
    )
    views(doc, arr, world, inv, axe, x, ix, transform, f, g, own, worst, path)


def views(doc, arr, world, inv, axe, x, ix, transform, f, g, own, worst, path):
    from types import SimpleNamespace
    from hashlib import sha256
    import ctypes

    shared = contact.skin

    def existing():
        name = "raster_" + sha256(shared.C.encode()).hexdigest()[:12] + ".dll"
        raster = ctypes.CDLL(str(shared.OUT / name)).draw
        p, i = ctypes.c_void_p, ctypes.c_int
        raster.argtypes = [p, p, i, i, p, p, i]
        raster.restype = None
        return raster

    private = SimpleNamespace(**vars(shared))
    private.renderer = existing
    isolated(contact.reverse, skin=private, OUT=path, REVISION=437, DIVISIONS=8)(
        doc, arr, world, inv, axe, x, ix, transform, f, g, own, worst
    )


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--views-only", action="store_true")
    parser.add_argument("--digits-only", action="store_true")
    parser.add_argument("--audit-only", action="store_true")
    args = parser.parse_args()
    if args.views_only:
        (
            doc,
            arr,
            world,
            inv,
            grid,
            joints,
            parents,
            axe,
            x,
            ix,
            metrics,
            digest,
            path,
        ) = setup()
        summary = json.loads((path / "summary.json").read_bytes())
        require(summary["model_sha256"] == digest, "Prior check mismatch")
        transform, f, g, own = contact.mesh(doc, arr, joints, parents)
        views(
            doc,
            arr,
            world,
            inv,
            axe,
            x,
            ix,
            transform,
            f,
            g,
            own,
            summary["closest"],
            path,
        )
        raise SystemExit(0)
    if args.digits_only:
        digits(setup())
        raise SystemExit(0)
    if not args.audit_only:
        build()
    audit()
