"""Separate passing sidearms, retaining both 812B mount matrices and the impact."""

from motion812_ranged_check import (
    ranged,
    triangle,
    HANDS,
    world,
    np,
    m,
    read,
    write,
    DEST,
    test,
)
from motion810_blades import align_arm
from scipy.spatial import ConvexHull


def mounted(r, q):
    W = world(q, ranged.b)
    return [ranged.weapons.mounted(r, W, s, p, len(q["time"]))[:2] for s, p in HANDS]


def arc(q, apex):
    W = world(q, ranged.b)
    ticks = q["time"] * 30
    # Zero displacement, velocity and acceleration on the impact hold.
    a = np.minimum(ticks / 13, (48 - ticks) / 29)
    pulse = ranged.ease(a, 0.055, 0.63) * (1 - ranged.ease(a, 0.69, 0.955))
    result = q.copy()
    for (s, _), sign in zip(HANDS, [1, -1]):
        u, e, h = [W[s + x][1] for x in ("UpperArm", "LowerArm", "Hand")]
        reach = np.linalg.norm(e - u, axis=1) + np.linalg.norm(h - e, axis=1)
        proposed = h + sign * pulse[:, None] * np.array(apex)
        # A single continuous orbit, shortened towards the shoulder at extension.
        v = proposed - u
        d = np.linalg.norm(v, axis=1)
        limit = reach - 0.002 * pulse
        scale = np.minimum(1, limit / d)
        align_arm(result, W, s, u + v * scale[:, None], ranged.identity(q))
    return result


def screen(r, q, tri, axes, exact=False):
    (A, P), (B, Q) = mounted(r, q)
    pts = np.unique(tri.reshape(-1, 3), axis=0)
    pts = pts[ConvexHull(pts).vertices]
    X = pts @ ranged.tr(A) + P[:, None, :]
    Y = pts @ ranged.tr(B) + Q[:, None, :]
    x = X @ axes
    y = Y @ axes
    sep = np.maximum(x.min(1) - y.max(1), y.min(1) - x.max(1)).max(1)
    flags = {}
    if exact:
        for t in np.flatnonzero(sep < 0.0001):
            pairs = test(tri @ A[t].T + P[t], tri @ B[t].T + Q[t])
            if pairs:
                flags[str(t / 4)] = int(pairs)
    return float(sep.min()), flags


def build():
    ranged.load()
    rows = read(DEST / "trialB.json")
    assert len(rows) == 190
    i = np.arange(72)
    z = (i + 0.5) / len(i)
    a = 2.39996323 * i
    xy = np.sqrt(1 - z * z)
    axes = np.vstack([np.eye(3), np.c_[xy * np.cos(a), xy * np.sin(a), z]]).T
    report = {}
    for r in rows:
        if r["camera"] != 612 or r["mode"] != "block":
            continue
        k = r["clip"]
        tri = triangle(ranged.weapons.part(r, "Right"))
        q = dict(np.load(DEST / r["file"]))
        before, flags = screen(r, q, tri, axes, True)
        print(k, "B", round(before, 4), len(flags), flush=True)
        rec = report[k] = dict(before=flags, samples=len(q["time"]), source=r["source"])
        if not flags:
            continue
        best = None
        for x in (0.13, 0.17, 0.21, 0.25):
            for y, z in (
                (0.12, 0.04),
                (0.07, 0.025),
                (0.17, 0.04),
                (-0.1, 0.035),
                (0, 0.07),
            ):
                trial = arc(q, [-x, y, z])
                sep, _ = screen(r, trial, tri, axes)
                if sep > -0.045:
                    _, remaining = screen(r, trial, tri, axes, True)
                    if not remaining:
                        best = (sep, trial, [-x, y, z])
                        break
                if best is None or sep > best[0]:
                    best = (sep, trial, [-x, y, z])
            if best[0] > -0.045 and not screen(r, best[1], tri, axes, True)[1]:
                break
        sep, trial, params = best
        sep, left = screen(r, trial, tri, axes, True)
        print(k, "C", round(sep, 4), params, list(left), flush=True)
        assert not left
        j = 4 * r["event"]
        for (A, P), (B, Q) in zip(mounted(r, q), mounted(r, trial)):
            assert abs(A - B).max() < 1e-6 and abs(P[j] - Q[j]).max() < 1e-6
        r["file"] = "guardC-" + k + ".npz"
        np.savez(DEST / r["file"], **trial)
        r["source"] = m.digest(DEST / r["file"])
        rec.update(
            after=left, trial=r["source"], offset=params, lower_bound_mm=sep * 1000
        )
    write(DEST / "pairC.json", report)
    write(DEST / "trialC.json", rows)


if __name__ == "__main__":
    build()
