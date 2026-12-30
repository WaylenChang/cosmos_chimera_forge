"""Compare the physical meshes and native-key foot travel against 19859."""

import json
import numpy as np
import body_profile as p
from body_profile import b, ik, m, require
from stance_xz import sample


def geometry(src, g, old, a, k):
    result = {
        "faces": 0,
        "new_degenerate": 0,
        "reversed": 0,
        "min_area_ratio": 1.0,
        "max_area_ratio": 1.0,
    }
    require(
        src["meshes"] == g["meshes"] and src["materials"] == g["materials"],
        "Surface contract",
    )
    for mesh in g["meshes"]:
        for prim in mesh["primitives"]:
            ix = prim["indices"]
            tri = a(ix).reshape(-1, 3)
            pos = prim["attributes"]["POSITION"]

            def areas(read):
                x, y, z = read(pos).astype(float)[tri].transpose(1, 0, 2)
                return np.cross(y - x, z - x)

            x, y = areas(old), areas(a) / (k * k)
            before, after = np.linalg.norm(x, axis=1), np.linalg.norm(y, axis=1)
            # Ignore sub-resolution slivers in orientation and area tests.
            valid = before > 1e-9
            ratio = after[valid] / before[valid]
            result["faces"] += len(tri)
            result["new_degenerate"] += int(np.sum((after < 1e-13) & valid))
            result["reversed"] += int(np.sum((x[valid] * y[valid]).sum(1) <= 0))
            result["min_area_ratio"] = min(
                result["min_area_ratio"], ratio.min(initial=1)
            )
            result["max_area_ratio"] = max(
                result["max_area_ratio"], ratio.max(initial=1)
            )
    return result


def audit(dst=p.DEST):
    bank = json.loads(
        (dst / "studio.js")
        .read_text(encoding="utf8")
        .split(" const supportData=")[1]
        .split(";")[0]
    )
    previous = json.loads(
        (p.control.DEST / "studio.js")
        .read_text(encoding="utf8")
        .split(" const supportData=")[1]
        .split(";")[0]
    )
    output = {}
    for role in m.ROLES:
        _, src, old = b.read(p.control.DEST / (role + ".glb"))
        _, g, a = b.read(dst / (role + ".glb"))
        k = g["scenes"][0]["extras"]["metresPerFitUnit"]
        rig, _, s, _ = ik.measure(g, a)
        ref, _, s0, _ = ik.measure(src, old)
        stats = geometry(src, g, old, a, k)
        print(role, stats, flush=True)
        rows = []
        for name in sorted(p.control.FOCUS):
            c = b.catalog(g)[name]
            t, d = m.tracks(g, a, c, b.CORE)
            _, o = m.tracks(src, old, c, b.CORE)
            for style in ik.STYLES:
                new = ik.pose(rig, p.variants(bank, role, name, style, d))
                prior = ik.pose(ref, p.variants(previous, role, name, style, o))
                for side in ik.SIDES:
                    h0, v0 = sample(prior, s0[style, side], len(t), name)
                    h, v = sample(new, s[style, side], len(t), name)
                    mask = np.maximum(h0[1:], h0[:-1]) <= 0.005

                    def dist(x):
                        return np.linalg.norm(x[mask], axis=1) * 1000

                    a0, a1 = dist(v0), dist(v)
                    rows.append(
                        dict(
                            clip=name,
                            style=style,
                            side=side,
                            steps=int(mask.sum()),
                            old_mm=a0.sum(),
                            new_mm=a1.sum(),
                            old_peak=a0.max(initial=0),
                            new_peak=a1.max(initial=0),
                            low_mm=h.min() * 1000,
                            indices=np.flatnonzero(mask),
                        )
                    )
        output[role] = dict(geometry=stats, rows=rows)
        print(
            "Stance sum and peak",
            [
                (sum(r[x + "_mm"] for r in rows), max(r[x + "_peak"] for r in rows))
                for x in ["old", "new"]
            ],
            flush=True,
        )
    (dst / "acceptance" / "physical.json").write_text(p.dump(output))


if __name__ == "__main__":
    audit()
