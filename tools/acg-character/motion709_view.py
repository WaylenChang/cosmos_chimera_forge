"""Sparse views and collision replay on the 707 bare surface."""

from motion709_arms import setup, prop, patched, OUT, skin_mesh, np, projector, h
from PIL import Image, ImageDraw
import motion430_skin as sk
import motion439_grip as grip
import sys
import json
from motion430_fist import crossing


def collide(v, f, p, tri):
    selected = f
    if len(p) == 50:
        # Exact circular bars in the 439 mechanism. Test endpoint projections before box pairs.
        a, b = p[-2:]
        axis = unit(b - a)
        y = unit(
            np.cross(axis, [1.0, 0.0, 0.0] if abs(axis[0]) < 0.95 else [0.0, 1.0, 0.0])
        )
        local = np.column_stack([np.cross(y, axis), y, axis])
        points = (v - a) @ local
        tool = (p - a) @ local
        for dim in range(3):
            coord = points[selected, dim]
            selected = selected[
                (coord.min(1) <= tool[:, dim].max() + 1e-8)
                & (coord.max(1) >= tool[:, dim].min() - 1e-8)
            ]
            if not len(selected):
                return 0
    for ax in np.argsort(np.ptp(p, axis=0)):
        coord = v[selected, ax]
        selected = selected[
            (coord.min(1) <= p[:, ax].max()) & (coord.max(1) >= p[:, ax].min())
        ]
        if not len(selected):
            return 0
    body = v[selected]
    lo, hi = body.min(1), body.max(1)
    prop = p[tri]
    low, high = prop.min(1), prop.max(1)
    pick = np.flatnonzero(((low <= hi.max(0)) & (high >= lo.min(0))).all(1))
    hits = 0
    for start in range(0, len(pick), 40):
        g = pick[start : start + 40]
        i, j = np.where(
            ((lo[:, None, :] <= high[g]) & (hi[:, None, :] >= low[g])).all(2)
        )
        if len(i):
            q1 = 1000 * body[i]
            q2 = 1000 * prop[g[j]]
            hits += int(np.sum(crossing(q1, q2) | crossing(q2, q1)))
    return hits


def unit(a):
    return a / np.linalg.norm(a)


def pieces(v, i):
    for k, (p, col, tri) in grip.geometry(v["draw"][i]).items():
        if k in ("shaft", "tip", "fletching"):
            if not v["arrow_visible"][i]:
                continue
            ray = unit(v["arrow_tip"][i] - v["arrow_nock"][i])
            x = unit(np.cross([0, 1, 0], ray))
            p = (p - grip.mechanism(v["draw"][i])["nock"]) @ np.stack(
                [x, np.cross(ray, x), ray]
            ) + v["arrow_nock"][i]
        else:
            p = p @ v["rotation"][i].T + v["origin"][i]
        yield k, p, col, tri


def review(view):
    doc, arr, inv, pose, sources = setup()
    names, x, n, c, f, j, w = skin_mesh(doc, arr)
    labels = np.array(names)[j[np.arange(len(w)), w.argmax(1)]]
    for side, hue in zip(h.SIDES, ([65, 203, 180], [255, 165, 93])):
        mask = np.isin(
            labels, [side + "Hand"] + [side + a + b for a in h.DIGITS for b in h.LINKS]
        )
        c[mask] = hue
    if view:
        sk.W = sk.H = 217
        draw = sk.renderer()
        image = Image.new("RGB", (sk.W * 6, sk.H * 8))
    place = projector(x, j, w, len(names))
    report = {}
    for row, (k, (t, q)) in enumerate(sources.items()):
        vv = prop(k)
        new = pose(patched(k, q, t))
        base = pose(q)
        keys = [
            0,
            int(vv["release"].argmax()) if vv["release"].max() > 0 else len(t) // 2,
            len(t) - 1,
        ]
        hits = {}
        for i in keys if view else range(len(t)):
            geometry = list(pieces(vv, i))
            for version, m in [("707", base), ("709", new)] if view else [("709", new)]:
                mats = np.stack([(m[b][i] @ inv[b])[:3] for b in names])
                v = place(mats)
                if not view:
                    for part, p, col, tri in geometry:
                        count = collide(v, f, p, tri)
                        if count:
                            oldv = place(
                                np.stack([(base[b][i] @ inv[b])[:3] for b in names])
                            )
                            old = collide(oldv, f, p, tri)
                            hits.setdefault(part, {})[i] = [old, count]
                    continue
                ix = [f]
                verts = [v]
                colors = [c]
                for part, p, col, tri in geometry:
                    ix.append(tri + sum(map(len, verts)))
                    verts.append(p)
                    colors.append(np.sqrt(col) * 255)
                v = np.vstack(verts)
                ix = np.ascontiguousarray(np.vstack(ix), dtype=np.int32)
                a, b, g = v[ix].transpose(1, 0, 2)
                normals = sk.unit(
                    np.column_stack(
                        [
                            np.bincount(
                                ix.ravel(), weights=np.repeat(gg, 3), minlength=len(v)
                            )
                            for gg in np.cross(b - a, g - a).T
                        ]
                    )
                )
                center = (m["UpperChest"][i, :3, 3] + m["LeftHand"][i, :3, 3]) * 0.5
                jx = keys.index(i)
                right, z, span = [
                    ([1, 0, 0], [0.24, 0.15, 1], 1.42),
                    ([0, 0, 1], [-1, 0.23, 0.2], 1.58),
                    ([1, 0, 0], [0, 1, 0.2], 1.36),
                ][jx]
                tile = sk.tile(
                    draw,
                    v,
                    normals,
                    (None, ix, np.vstack(colors)),
                    right,
                    z,
                    center,
                    span,
                )
                ImageDraw.Draw(tile).text(
                    (4, 3),
                    version + " " + k.split("_")[-1] + " " + str(i),
                    fill="white",
                )
                image.paste(tile, ((jx * 2 + (version == "709")) * sk.W, row * sk.H))
        if not view:
            report[k] = hits
            print(k, {a: len(b) for a, b in hits.items()}, flush=True)
    if view:
        image.save(OUT / "compare.jpg", quality=94)
    else:
        (OUT / "contacts.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    review("view" in sys.argv)
