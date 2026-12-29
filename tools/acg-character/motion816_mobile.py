"""Amemori 816. Preserve the carry through the roll and turn the whole stock together."""

from motion815_mobile import paired, primary, world, reference, carrier, lock, ease
from motion815_mobile_roll import apply as turn_spine
from motion797_floor import hull
from motion797_travel import matrix, mv, tr
from scipy.spatial.transform import Rotation, Slerp
from scipy.ndimage import gaussian_filter1d
import numpy as np


def grip(q, row, b):
    W = world(q, b)
    side = primary(row)
    other = ("Right" if side == "Left" else "Left") + "Hand"
    ref = reference(row["stem"])
    A, h = carrier(W, ref, side)
    H, p = ref[other[:-4]]
    error = np.linalg.norm(A @ p + h - W[other][1], axis=1)
    M = tr(A @ H) @ W[other][0]
    angle = np.linalg.norm(Rotation.from_matrix(M).as_rotvec(), axis=1)
    return float(error.max() * 1000), float(np.rad2deg(angle).max())


def support(q, row, b):
    # The old blend suppressed the support solve even on pure traversal.
    # The primary wrist and the tool already coincide. Leave the shot and
    # draw alone and only restore the free roll and the backward counter.
    if not paired(row):
        return
    fixed = lock(q.copy(), row, b)
    W, V = world(q, b), world(fixed, b)
    hand = primary(row) + "Hand"
    assert np.max(abs(W[hand][1] - V[hand][1])) < 1e-6
    side = "Right" if primary(row) == "Left" else "Left"
    for end in ("UpperArm", "LowerArm", "Hand"):
        name = side + end
        v = fixed[name]
        q[name] = v * np.where((v * q[name]).sum(1) < 0, -1, 1)[:, None]


def geometry(s, k, q):
    """Evaluate the geometry actually mounted on each hand, including the second pistol."""
    row, t = s.menu[k], s.track(k)
    g = s.kit(row["camera"])
    W = world(q, s.b)
    if row["camera"] == 446:
        clock = np.arange(len(t))
        u = np.arange(len(q["time"])) / 4
        A = Slerp(clock, Rotation.from_quat([a["q"] for a in t]))(u).as_matrix()
        p = np.stack(
            [np.interp(u, clock, x) for x in np.array([a["p"] for a in t]).T], axis=1
        )
        yield A, p, np.vstack([hull(g["geometry"][n]) for n in ("grip", "limbs")])
        return
    x = hull(g["parts"][t.get("profile", t["held"])])
    if "mount" in t:
        for side, key in (("Right", "mount"), ("Left", "left_mount")):
            if key not in t:
                continue
            H, p = W[side + "Hand"]
            M = np.asarray(t[key]).reshape(4, 4).T
            yield H @ M[:3, :3], p + H @ M[:3, 3], x
    else:
        a = np.asarray(t["pose"])
        assert len(a) == len(q["time"])
        yield matrix(a[:, 3:]), a[:, :3], x


def lowest(s, k, q):
    return np.minimum.reduce(
        [p[:, 1] + (M[:, 1] @ x.T).min(1) for M, p, x in geometry(s, k, q)]
    )


def carriage(s, pair):
    # One angular displacement for the source and its counter. Use the
    # loaded hulls directly, since an aiming hand need not match idle.
    curves = []
    for k, q in pair.items():
        pivot = world(q, s.b)["Spine"][1]
        curves.extend((pivot, *item) for item in geometry(s, k, q))
    t = np.arange(len(pivot)) / 4
    # Preserve the original aim, trigger, flight and retrieval in full.
    w = ease(t, 1, 7) * (1 - ease(t, 37, 43))
    turns = np.zeros_like(pivot)
    for i in range(15):
        R = Rotation.from_rotvec(turns).as_matrix()
        low = np.full(len(t), np.inf)
        grad = np.zeros_like(pivot)
        for c, A, p, hulls in curves:
            index = ((R @ A)[:, 1] @ hulls.T).argmin(1)
            v = mv(R, p - c + mv(A, hulls[index]))
            y = c[:, 1] + v[:, 1]
            update = y < low
            grad[update] = np.cross(v[update], [0.0, 1.0, 0.0])
            low = np.minimum(low, y)
        if low[w > 0.5].min() >= 0.019:
            break
        d = np.maximum(0.033 - low, 0) / np.maximum((grad * grad).sum(1), 0.028)
        shift = gaussian_filter1d(
            grad * np.minimum(d, 0.65)[:, None], 7 if i < 5 else 4, axis=0
        )
        turns += shift * 1.34 * w[:, None]
    assert np.max(np.linalg.norm(turns, axis=1)) < 0.40
    return turns


def revise_track(t, A, pivot):
    # Mount matrices are already local to the hands. Explicit world tracks
    # and their unreleased accessories require the same turn as the torso.
    if isinstance(t, list):
        for r, R, c in zip(t, A[::4], pivot[::4], strict=True):
            if np.array_equal(R, np.eye(3)):
                continue
            r["p"] = (c + R @ (r["p"] - c)).tolist()
            r["q"] = (
                (Rotation.from_matrix(R) * Rotation.from_quat(r["q"]))
                .as_quat()
                .tolist()
            )
        return
    ids = np.any(A != np.eye(3), axis=(1, 2))
    R, c = A[ids], pivot[ids]
    for part in [t, *t.get("parts", {}).values()]:
        if "pose" in part:
            p = np.asarray(part["pose"]).copy()
            p[ids, :3] = c + mv(R, p[ids, :3] - c)
            q = p[ids, 3:]
            p[ids, 3:] = (Rotation.from_matrix(R) * Rotation.from_quat(q)).as_quat()
            part["pose"] = p.tolist()
        if "nodes" in part:
            x = np.asarray(part["nodes"]).copy()
            x[ids] = (x[ids] - c[:, None, :]) @ tr(R) + c[:, None, :]
            part["nodes"] = x.tolist()


def pairs(s):
    stems = {r["stem"] for r in s.menu.values() if r["family"] == "mobile"}
    assert len(stems) == 27
    for stem in sorted(stems):
        for direction in ("forward", "backward"):
            first = "chr_adv_" + stem + "_roll_" + direction
            second = (
                "chr_atk_"
                + stem
                + ("_roll" if direction == "forward" else "_roll_backward")
            )
            assert s.routes[second] == {"from": first, "tick": 21, "offset": 0}
            yield first, second, direction


def apply(s):
    for first, second, direction in pairs(s):
        pair = {k: s.read(k) for k in (first, second)}
        low = min(lowest(s, k, q)[:169].min() for k, q in pair.items())
        turns = carriage(s, pair) if low < 0.0 else None
        for k, q in pair.items():
            fixed = paired(s.menu[k]) and (k == first or direction == "backward")
            if fixed:
                support(q, s.menu[k], s.b)
            if turns is not None:
                c = world(q, s.b)["Spine"][1]
                turn_spine(q, s.b, turns)
                revise_track(s.track(k), Rotation.from_rotvec(turns).as_matrix(), c)
                y = lowest(s, k, q)[:169].min()
                assert y > 0.01, (k, low, y)
            if fixed or turns is not None:
                s.put(k, q)
