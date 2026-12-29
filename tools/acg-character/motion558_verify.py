"""Check hand and equipment alignment for both 428 pack appearances."""

from motion558_check import (
    h,
    read,
    SOURCE,
    OUT,
    prop,
    load,
    require,
    capture,
    posed,
    joined,
)
from motion551_audit import pairs
from scipy.spatial import cKDTree
import numpy as np
import json


def verify():
    data, w, skin_at, f, labels, q = load()
    raw, doc, arr = read(SOURCE)
    order, inv, _ = h.rig(doc, arr)
    nodes = {
        n["name"]: n
        for n in doc["nodes"]
        if n.get("extras", {}).get("wardrobeSlot") == "pack"
    }
    report = dict(
        change_keys=[10, 50],
        pivot=prop.PIVOT.tolist(),
        hidden={k: nodes[k]["extras"]["wardrobeMeshes"] for k in prop.HIDDEN},
        boundary={},
        styles={},
    )
    arms = np.unique(
        f[
            np.isin(
                labels,
                ["LeftLowerArm", "LeftUpperArm", "RightLowerArm", "RightUpperArm"],
            )
        ]
    )
    for mode, style in enumerate(["original", "alternate"]):
        source = capture(doc, arr)
        for k, n in nodes.items():
            pr = doc["meshes"][n["extras"]["wardrobeMeshes"][mode]]["primitives"][0]
            v, c, ix, a = source[k]
            source[k] = arr(pr["attributes"]["POSITION"]), c, ix, a
        fixed = joined({k: v for k, v in source.items() if k not in prop.HIDDEN})
        mesh = prop.geometry(style)
        report["boundary"][style] = {}
        for i in (40, 200):
            errors = {}
            for name, parts, prefix in [
                ("bag", prop.BAG, ""),
                ("lid", prop.LID, "lid_"),
            ]:
                pts = (
                    mesh[name][0] @ data[prefix + "rotation"][i].T
                    + data[prefix + "origin"][i]
                )
                offset = 0
                for k in parts:
                    target = posed(joined({k: source[k]}), w, inv, 4 * i)
                    errors[k] = float(
                        np.linalg.norm(
                            pts[offset : offset + len(target)] - target, axis=1
                        ).max()
                        * 1000
                    )
                    offset += len(target)
            report["boundary"][style][str(i // 4)] = errors
            require(max(errors.values()) < 0.02, "Dock alignment")
        print(style, report["boundary"][style], flush=True)
        bag, col, bf = mesh["bag"]
        lid, lc, lf = mesh["lid"]
        rows = []
        for i in sorted(
            set(range(0, 241, 8)) | set(range(96, 149, 4)) | {39, 41, 199, 201}
        ):
            j = i * 4
            v = skin_at(j)
            pc = posed(fixed, w, inv, j)
            gap = float(cKDTree(pc).query(v[arms])[0].min() * 1000)
            origin = data["origin"][i]
            b = bag @ data["rotation"][i].T + origin
            cover = lid @ data["lid_rotation"][i].T + data["lid_origin"][i]
            p = np.vstack([b, cover])
            pf = np.vstack([bf, len(b) + lf])
            tags = np.r_[
                np.full(len(bf) - 120, "bag"),
                np.full(120, "handle"),
                np.full(len(lf), "lid"),
            ]
            if not data["visible"][i]:
                pf = pf[tags != "handle"]
                tags = tags[tags != "handle"]
            near = (v >= p.min(0) - 0.025).all(1) & (v <= p.max(0) + 0.025).all(1)
            k = near[f].any(1)
            if k.any():
                mn, mx = v[near].min(0), v[near].max(0)
                test = (
                    (p[pf].min(1) <= mx + 0.025) & (p[pf].max(1) >= mn - 0.025)
                ).all(1)
            else:
                test = np.zeros(len(pf), bool)
            hits = {}
            if test.any():
                group = np.vstack([v, p])
                triangles = np.vstack([f[k], pf[test] + len(v)])
                leg = np.arange(len(triangles)) < int(k.sum())
                hits = pairs(
                    group * 1000, triangles, np.r_[labels[k], tags[test]], leg, ~leg
                )
            row = dict(frame=i / 4, arm_pack_vertex_mm=gap, hits=hits)
            if data["visible"][i]:
                for d in h.DIGITS:
                    pt = v[np.unique(f[labels == ("Right" + d + "Distal")])]
                    radius = ((pt - origin) @ data["rotation"][i] - prop.HANDLE)[:, :2]
                    row[d] = float(np.linalg.norm(radius, axis=1).min() * 1000 - 16.7)
            if 120 <= i <= 132:
                tip = v[np.unique(f[labels == "LeftIndexDistal"])]
                row["index_top_mm"] = float(
                    ((tip - origin) @ data["rotation"][i])[:, 1].min() * 1000 - 17
                )
            rows.append(row)
        report["styles"][style] = dict(
            sample_count=len(rows),
            arm_pack_vertex_min_mm=min(r["arm_pack_vertex_mm"] for r in rows),
            crossings=[r for r in rows if r["hits"]],
            radial_tip_mm={d: min(r[d] for r in rows if d in r) for d in h.DIGITS},
            rows=rows,
        )
        print(style, str(report["styles"][style])[:360], flush=True)
    (OUT.parent / "validation.json").write_text(
        json.dumps(report, indent=2), encoding="utf8"
    )


if __name__ == "__main__":
    verify()
