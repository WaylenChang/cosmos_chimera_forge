"""Measured support curves for the 828 sibling. Units are metres in model space."""

import numpy as np
from scipy.spatial.transform import Rotation as R
from scipy.spatial import ConvexHull
from shared_motion import Rig, require

STYLES = ("original", "alternate", "off")
SIDES = ("Left", "Right")


def measure(g, a):
    rig = Rig(g, a)
    (skin,) = g["skins"]
    names = [g["nodes"][i]["name"] for i in skin["joints"]]
    inv = (
        a(skin["inverseBindMatrices"])
        .reshape(-1, 4, 4)
        .transpose(0, 2, 1)
        .astype(float)
    )
    bind = np.linalg.inv(inv)

    def joint(name):
        return bind[names.index(name), :3, 3]

    fields = dict(hip_width_cm=100 * rig.width)
    surfaces, report = {}, {}
    for style in STYLES:
        parts = []
        for node in g["nodes"]:
            if "mesh" not in node:
                continue
            e = node.get("extras", {})
            if style == "off":
                if node.get("name") != "Fitting surface":
                    continue
                mesh = node["mesh"]
            else:
                if e.get("wardrobeSlot") != "footwear":
                    continue
                mesh = e["wardrobeMeshes"][STYLES.index(style)]
            require(node["skin"] == 0 and mesh is not None, style)
            for p in g["meshes"][mesh]["primitives"]:
                idx = np.unique(a(p["indices"]))
                parts.append(
                    [
                        a(p["attributes"][k])[idx]
                        for k in ("POSITION", "JOINTS_0", "WEIGHTS_0")
                    ]
                )
        pos, ids, w = map(np.concatenate, zip(*parts))
        if style == "off":
            fields["height_cm"] = 100 * np.ptp(pos[:, 1].astype(float))
        require(np.allclose(w.sum(1), 1, atol=1e-5), style)
        for side in SIDES:
            foot = side + "Foot"
            ankle = joint(foot)
            fields[side + "_leg_cm"] = 100 * sum(
                np.linalg.norm(rig.offset(side + x)) for x in ("LowerLeg", "Foot")
            )
            mask = pos[:, 0] * ankle[0] > 0
            if style == "off":
                mask &= pos[:, 1] < 0.26
            x = np.column_stack((pos[mask], np.ones(mask.sum())))
            local = x @ inv[names.index(foot)].T
            rest = x[:, :3] - ankle
            z = rest[:, 2]
            report[style + "_" + side] = dict(
                vertices=len(x),
                min_mm=1000 * local[:, :3].min(0),
                max_mm=1000 * local[:, :3].max(0),
                forward_mm=1000 * z.max(),
                rear_mm=1000 * z.min(),
                heel_to_toe_local_mm=[
                    1000 * local[i[rest[i, 1].argmin()], :3]
                    for i in np.array_split(z.argsort(), 4)
                ],
                heel_to_toe_floor_mm=[
                    1000 * y.min() for y in np.array_split(rest[z.argsort(), 1], 4)
                ],
            )
            # A rigid group's directional minimum is attained on its convex hull.
            rigid = w[mask].max(1) == 1
            groups = []
            for i in np.unique(ids[mask][w[mask] > 0]):
                weight = (w[mask] * (ids[mask] == i)).sum(1)
                points = x[(weight > 0) & rigid]
                if (
                    len(points) > 8
                    and np.linalg.matrix_rank(points[:, :3] - points[0, :3]) == 3
                ):
                    points = points[ConvexHull(points[:, :3]).vertices]
                blend = (weight > 0) & ~rigid
                groups.append(
                    (
                        names[i],
                        points @ inv[i].T,
                        np.flatnonzero(blend[~rigid]),
                        (x[blend] @ inv[i].T) * weight[blend, None],
                    )
                )
            surfaces[style, side] = (groups, (~rigid).sum())
    return rig, fields, surfaces, report


def pose(rig, data):
    cache = {}

    def get(n):
        if n not in cache:
            r = R.from_quat(data[n, "rotation"])
            p = data.get((n, "translation"), rig.offset(n))
            if rig.parents[n]:
                q, t = get(rig.parents[n])
                r, p = q * r, t + q.apply(p)
            cache[n] = r, p
        return cache[n]

    return get


def floor(get, surface, points_out=None):
    groups, count = surface
    low = np.inf
    y = None
    for n, points, index, weighted in groups:
        q, p = get(n)
        row = np.column_stack([q.as_matrix()[:, 1], p[:, 1]])
        if y is None:
            y = np.zeros((count, len(row)))
        if len(points):
            low = np.minimum(low, np.einsum("ij,kj->ik", points, row).min(0))
        y[index] += np.einsum("ij,kj->ik", weighted, row)
    if points_out is not None:
        # Follow the same indexed contact point into the next sample, including toe roll.
        xyz = np.zeros((count, len(row), 3))
        best = np.full(len(row), np.inf)
        for n, points, index, weighted in groups:
            q, p = get(n)
            matrix = np.concatenate((q.as_matrix(), p[:, :, None]), axis=2)
            xyz[index] += np.einsum("ij,klj->ikl", weighted, matrix)
            if len(points):
                heights = np.einsum("ij,kj->ik", points, matrix[:, 1])
                ids = heights.argmin(0)
                take = heights.min(0) < best
                best[take] = heights.min(0)[take]
                points_out[take] = np.einsum(
                    "ij,ilj->il", points[ids], np.roll(matrix, -1, axis=0) - matrix
                )[take]
        if count:
            series = xyz[y.argmin(0)]
            take = y.min(0) < best
            i = np.arange(len(row))
            points_out[take] = (series[i, (i + 1) % len(row)] - series[i, i])[take]
    return np.minimum(low, y.min(0, initial=np.inf))


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-10)


def align(a, b):
    x, y = unit(a), unit(b)
    return R.from_quat(np.column_stack((np.cross(x, y), 1 + (x * y).sum(1))))


def solve(rig, data, side, dy):
    get = pose(rig, data)
    u, l, f = [side + s for s in ("UpperLeg", "LowerLeg", "Foot")]
    parent = get(rig.parents[u])[0]
    thigh, h = get(u)
    shin, k = get(l)
    foot, a = get(f)
    goal = a.copy()
    goal[:, 1] += dy
    axis = unit(goal - h)
    pole = unit(k - h - axis * ((k - h) * axis).sum(1, keepdims=True))
    length = lambda v: np.linalg.norm(v, axis=1, keepdims=True)
    upper, lower = length(k - h), length(a - k)
    reach = np.clip(length(goal - h), abs(upper - lower) + 1e-8, upper + lower - 1e-8)
    along = (upper**2 - lower**2 + reach**2) / (2 * reach)
    knee = h + axis * along + pole * np.sqrt(np.maximum(0, upper**2 - along**2))
    end = h + axis * reach
    top = align(k - h, knee - h) * thigh
    bottom = align(a - k, end - knee) * shin
    for n, r in [
        (u, parent.inv() * top),
        (l, top.inv() * bottom),
        (f, bottom.inv() * foot),
    ]:
        old = data[n, "rotation"]
        v = r.as_quat()
        v[(v * old).sum(1) < 0] *= -1
        data[n, "rotation"] = np.where((abs(dy) > 1e-7)[:, None], v, old).astype("<f4")


def correct(rig, surfaces, style, clip, data):
    out = data.copy()
    stats = {}
    for side in SIDES:
        surface = surfaces[style, side]
        get = pose(rig, data)
        y = floor(get, surface)
        # Preserve takeoff and landing. Fade out positive-gap correction above contact.
        fade = np.clip((0.016 - y) / 0.012, 0, 1)
        dy = -y * fade**2 * (3 - 2 * fade)
        if clip == "chr_jump":
            dy[(np.arange(len(y)) >= 10) & (np.arange(len(y)) <= 21)] = 0
        solve(rig, out, side, dy)
        after = pose(rig, out)
        z = floor(after, surface)

        def ankle(fn):
            return fn(side + "Foot")[1]

        def slip(fn):
            v = np.zeros((len(y), 3))
            floor(fn, surface, v)
            return np.linalg.norm(v[:-1, [0, 2]], axis=1)

        support = (y[:-1] <= 0.005) & (y[1:] <= 0.005)
        stats[side] = dict(
            before_mm=y * 1000,
            after_mm=z * 1000,
            correction_mm=1000 * dy,
            support_steps=int(support.sum()),
            travel_mm=[1000 * slip(fn)[support].sum() for fn in (get, after)],
            ankle_span_mm=[1000 * np.ptp(ankle(fn), axis=0) for fn in (get, after)],
            roll_error_deg=np.max(
                (get(side + "Foot")[0].inv() * after(side + "Foot")[0]).magnitude()
            )
            * 180
            / np.pi,
        )
    return out, stats
