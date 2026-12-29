"""Independent full 120 Hz check for each 742 candidate using 428 skin and tool faces."""

import json
from hashlib import sha256
from scipy.sparse import csr_matrix
from PIL import Image, ImageDraw
import numpy as np
import motion742_prop as prop
from motion742_body import OUT, body
from motion434_screen import skin_mesh, fk
from motion429_hands import read, SRC, MODEL
from motion702_contact import groups, hits
import motion431_contact as distance
import motion430_skin as sk


def linear(names, x, j, w):
    i, m = np.nonzero(w)
    b = j[i, m].astype(int)
    idx = ((b * 4)[:, None] + np.arange(4)).ravel()
    data = (w[i, m, None] * np.column_stack([x[i], np.ones(len(i))])).ravel()
    return csr_matrix((data, (np.repeat(i, 4), idx)), shape=(len(x), len(names) * 4))


def run(subset=None):
    raw, d, a = read(SRC / "amemori_sumiha.glb")
    assert sha256(raw).hexdigest() == MODEL
    names, x, n, col, f, j, w = skin_mesh(d, a)
    blocks, checks = groups((names, x, col, f, j, w, None))
    labels = np.asarray(names)[j[np.arange(len(w)), w.argmax(1)]]
    f = np.ascontiguousarray(f, np.int32)
    digits = [
        s + k
        for s in ["Left", "Right"]
        for k in ("Thumb", "Index", "Middle", "Ring", "Little")
    ]
    groups0 = np.zeros(len(f), np.int32)
    for i, bone in enumerate(digits, 1):
        groups0[np.char.startswith(labels, bone)[f[:, 0]]] = i
    mat = linear(names, x, j, w)
    assert (
        distance.CACHE
        / ("distance_" + sha256(distance.C.encode()).hexdigest()[:12] + ".dll")
    ).exists()
    test = distance.binary()
    draw = sk.renderer()
    sk.W = sk.H = 185
    sheet = Image.new("RGB", (7 * sk.W, len(body.CLIPS) * sk.H))
    result = {}
    for row, k in enumerate(
        subset or (body.BURST, body.DASH, body.FRONT, body.SWEEP, body.GROUND)
    ):
        nkeys = 4 * max(body.KEY[k]) + 1
        file = OUT / "body" / f"{k}_{nkeys}.npz"
        import time

        for _ in range(160):
            if (OUT / "body" / f"{k}_{max(body.KEY[k]) + 1}.npz").exists():
                break
            time.sleep(1)
        q = dict(np.load(file))
        reduced = dict(np.load(OUT / "body" / f"{k}_{max(body.KEY[k]) + 1}.npz"))
        assert all(np.array_equal(v[::4], reduced[key]) for key, v in q.items())
        m, delta = fk(d, a, q)
        op, c, g = prop.geometry(k)
        localtri = op[g]
        header = localtri[:, :, 1].min(1) > 0.45
        subsets = [localtri[~header], localtri[header]]
        metrics = dict(
            samples=nkeys,
            sha256=sha256(file.read_bytes()).hexdigest(),
            tool_crossings={},
            limb_crossings={},
            max_gap_mm={},
            min_gap_mm={},
            low=10.0,
        )
        res = []
        ids = [
            0,
            4 * body.EVENT[k] - 14,
            4 * body.EVENT[k],
            4 * body.EVENT[k] + 12,
            nkeys - 1,
        ]
        for i in range(nkeys):
            v = mat @ np.stack([delta[b][i, :3].T for b in names]).reshape(-1, 3)
            metrics["low"] = min(metrics["low"], float(v[:, 1].min()))
            found = hits(v, blocks, checks)
            if found:
                metrics["limb_crossings"][i] = {b: int(n) for b, n in found.items()}
            rot, orig = q["rotation"][i], q["origin"][i]
            local = np.ascontiguousarray((v - orig) @ rot, dtype=float)
            gap = np.full(len(digits) + 1, 1e8)
            for tri in subsets:
                lo = tri.min((0, 1)) - 0.004
                hi = tri.max((0, 1)) + 0.004
                chosen = np.arange(len(f))
                for ax in np.argsort(hi - lo):
                    p = local[:, ax]
                    fit = p >= lo[ax]
                    near = p <= hi[ax]
                    u, b, z = f[chosen].T
                    chosen = chosen[
                        (fit[u] | fit[b] | fit[z]) & (near[u] | near[b] | near[z])
                    ]
                if len(chosen) == 0:
                    continue
                for sub in np.array_split(tri, int(np.ceil(len(tri) / 168))):
                    val = test(local, f[chosen], groups0[chosen], sub, len(gap))
                    gap = np.minimum(gap, val[:, 0])
                    for b in np.flatnonzero(val[:, 3]):
                        metrics["tool_crossings"].setdefault(i, []).append(
                            str(labels[f[chosen[int(val[b, 1])], 0]])
                        )
            res.append(np.sqrt(gap[1:]) * 1000)
            if i in ids:
                V = np.vstack([v, op @ rot.T + orig])
                C = np.vstack([col, 255 * c.clip(0, 1) ** 0.45])
                triangles = np.ascontiguousarray(np.vstack([f, g + len(v)]), np.int32)
                a0, b0, c0 = V[triangles].transpose(1, 0, 2)
                normal = sk.unit(
                    np.stack(
                        [
                            np.bincount(
                                triangles.ravel(), np.repeat(axis, 3), minlength=len(V)
                            )
                            for axis in np.cross(b0 - a0, c0 - a0).T
                        ],
                        axis=1,
                    )
                )
                views = [
                    (
                        ids.index(i),
                        [0.85, 0, 0.45],
                        [-0.45, 0.12, 0.85],
                        [0, 1.08, 0.38],
                        2.58,
                    )
                ]
                if i == ids[2]:
                    for colnum, height, sign in [
                        (5, prop.RIGHT, -1),
                        (6, prop.LEFT, 1),
                    ]:
                        views.append(
                            (
                                colnum,
                                rot[:, 0] * sign,
                                rot[:, 2] * sign + 0.24 * rot[:, 0],
                                orig + rot[:, 1] * height,
                                0.29,
                            )
                        )
                for colnum, across, front, ctr, width in views:
                    pic = sk.tile(
                        draw, V, normal, (None, triangles, C), across, front, ctr, width
                    )
                    ImageDraw.Draw(pic).text(
                        (4, 5), k[8:] + f" {i / 4:g}", fill="white"
                    )
                    sheet.paste(pic, (colnum * sk.W, row * sk.H))
        metrics["max_gap_mm"] = dict(zip(digits, np.max(res, axis=0).tolist()))
        metrics["min_gap_mm"] = dict(zip(digits, np.min(res, axis=0).tolist()))
        result[k] = metrics
        print(
            k,
            len(metrics["tool_crossings"]),
            len(metrics["limb_crossings"]),
            np.min(res),
            np.max(res),
            flush=True,
        )
        (OUT / "skin.json").write_text(json.dumps(result, indent=1))
        sheet.save(OUT / "hands.jpg", quality=95)


if __name__ == "__main__":
    import sys

    run(sys.argv[1:])
