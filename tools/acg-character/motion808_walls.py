"""Compare all skinned sleeve edges with the common pose before the sweep."""

import sys
import base64
import json
from pathlib import Path

import numpy as np

root = Path(__file__).resolve().parents[2] / "Art/_incoming/motion797"


def arrays(items):
    return np.stack(
        [np.frombuffer(base64.b64decode(item), "<f4").reshape(-1, 3) for item in items]
    )


def distances(x, links):
    return np.linalg.norm(x[:, links[:, 0]] - x[:, links[:, 1]], axis=2)


def cut_shapes():
    import struct

    source = root.parent / "astraArt18/fitting/motion808d/amemori_sumiha.glb"
    with source.open("rb") as f:
        f.seek(12)
        n, _ = struct.unpack("<II", f.read(8))
        gltf = json.loads(f.read(n))
        base = f.tell() + 8

        def read(k):
            a = gltf["accessors"][k]
            v = gltf["bufferViews"][a["bufferView"]]
            dt = {5123: "<u2", 5125: "<u4", 5126: "<f4"}[a["componentType"]]
            size = np.dtype(dt).itemsize
            width = {"SCALAR": 1, "VEC3": 3}[a["type"]]
            stride = v.get("byteStride", width * size)
            start = base + v.get("byteOffset", 0) + a.get("byteOffset", 0)
            f.seek(start)
            return np.ndarray(
                (a["count"], width),
                dtype=dt,
                buffer=f.read(stride * a["count"]),
                strides=(stride, size),
            ).copy()

        cuts = []
        for i, m in enumerate(gltf["meshes"]):
            if not any(n.get("mesh") == i for n in gltf["nodes"]):
                continue
            for p in m["primitives"]:
                k = p["attributes"]["POSITION"]
                if gltf["accessors"][k]["count"] == 4674:
                    cuts.append((m["name"], read(k), read(p["indices"]).reshape(-1, 3)))
        return cuts


def summarize():
    trial = sys.argv[1] if len(sys.argv) > 1 else "d"
    assert trial in ("d", "e")
    paths = [
        max((root / f"room808{t}").glob("audit-*/walls.json")) for t in ("b", trial)
    ]
    a, b = [json.loads(p.read_bytes()) for p in paths]
    assert a["geometry"] == b["geometry"]
    for x, y in zip(a["rows"], b["rows"], strict=True):
        for k in ("i", "body", "hip", "t", "clip"):
            assert x[k] == y[k], k
        if trial == "d" and x["i"] <= 210:
            assert x["surfaces"] == y["surfaces"]
    result = dict(controls=[str(p.relative_to(root)) for p in paths], pieces=[])
    cuts = cut_shapes()
    for j, spec in enumerate(a["geometry"]):
        tri = np.frombuffer(base64.b64decode(spec["tri"]), "<u4").reshape(-1, 3)
        edges = np.unique(
            np.sort(
                np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]]), axis=1
            ),
            axis=0,
        )
        u, v = [
            np.stack([arrays(r["surfaces"])[j] for r in data["rows"]])
            for data in (a, b)
        ]
        assert np.isfinite(u).all() and np.isfinite(v).all()
        # Frame 210 is a shared moving shape. It is not an unloaded rest length.
        ref = distances(u[3:4], edges)[0]
        use = ref >= 0.001
        name, rest, source_tri = cuts[j]
        source_edges = np.unique(
            np.sort(
                np.concatenate(
                    [
                        source_tri[:, [0, 1]],
                        source_tri[:, [1, 2]],
                        source_tri[:, [2, 0]],
                    ]
                ),
                axis=1,
            ),
            axis=0,
        )
        assert set(map(tuple, edges)) <= set(map(tuple, source_edges))
        assert name.replace(" ", "_").replace(".", "") == spec["name"]
        cut = distances(rest[None, :, :], edges)[0]
        cut_use = cut >= 0.001
        pair = dict(
            piece=spec["name"],
            edges=int(use.sum()),
            cut_edges=int(cut_use.sum()),
            rows=[],
        )
        for m in (u, v):
            lengths = distances(m, edges)
            ratio = lengths[:, use] / ref[use]
            strain = lengths[:, cut_use] / cut[cut_use]
            step = np.linalg.norm(np.diff(m, axis=0), axis=2)
            pair["rows"].append(
                [
                    dict(
                        i=r["i"],
                        cut_max=float(strain[k].max()),
                        cut_p99=float(np.quantile(strain[k], 0.99)),
                        cut_p95=float(np.quantile(strain[k], 0.95)),
                        p99=float(np.quantile(ratio[k], 0.99)),
                        max_ratio=float(ratio[k].max()),
                        max_edge=float(lengths[k].max()),
                        p99_step=float(np.quantile(step[k - 1], 0.99)) if k else None,
                    )
                    for k, r in enumerate(a["rows"])
                ]
            )
        result["pieces"].append(pair)
        print(
            pair["piece"],
            pair["edges"],
            "max change mm",
            round(float(np.linalg.norm(v - u, axis=2).max()) * 1000, 2),
        )
        for rows in pair["rows"]:
            print(
                "cut max/p99/p95",
                [
                    (
                        round(max(x[key] for x in rows), 3),
                        max(rows, key=lambda x: x[key])["i"],
                    )
                    for key in ["cut_max", "cut_p99", "cut_p95"]
                ],
            )
            print(
                "peak ratio,peak p99,peak edge mm,p99 travel at 211 mm",
                *(
                    round(z, 3)
                    for z in (
                        max(q["max_ratio"] for q in rows),
                        max(q["p99"] for q in rows),
                        1000 * max(q["max_edge"] for q in rows),
                        1000 * rows[4]["p99_step"],
                    )
                ),
            )
    (paths[1].parent / "comparison.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2), "utf8"
    )


if __name__ == "__main__":
    summarize()
