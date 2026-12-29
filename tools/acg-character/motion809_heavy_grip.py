"""Minimum posed palm and finger surface distance against each complete 809 tool."""

import base64
from hashlib import sha256
from motion809_heavy import load, h, OUT, np, resize
from motion434_screen import fk, skin_mesh
from motion742_check import linear
import motion431_contact as distance


def main():
    dll = distance.CACHE / (
        "distance_" + sha256(distance.C.encode()).hexdigest()[:12] + ".dll"
    )
    assert dll.is_file(), dll
    measure = distance.binary()
    rows, d, a = load()
    names, x, _, _, faces, j, w = skin_mesh(d, a)
    labels = np.array(names)[j[np.arange(len(j)), w.argmax(1)]]
    groups = []
    for side in h.SIDES:
        ids = np.array(
            [
                n.startswith(side)
                and any(
                    f in n
                    for f in ("Hand", "Thumb", "Index", "Middle", "Ring", "Little")
                )
                for n in labels
            ]
        )
        groups.append(faces[ids[faces].all(1)])
    f = np.ascontiguousarray(np.vstack(groups), np.int32)
    g = np.ascontiguousarray(np.repeat([0, 1], [len(b) for b in groups]), np.int32)
    deform = linear(names, x, j, w)
    result = {}
    for k, r in rows.items():
        if not k.startswith(("chr_atk", "chr_def")) or "_whirlwind_" in k:
            continue
        t = r["event"] or 24
        src = dict(np.load(OUT / r["file"]))
        q = {key: arr[[4 * t]] for key, arr in src.items()}
        _, delta = fk(d, a, q)
        mat = (
            np.stack([delta[n][0, :3] for n in names], 0)
            .transpose(0, 2, 1)
            .reshape(-1, 3)
        )
        pts = np.ascontiguousarray(
            (deform @ mat - q["origin"][0]) @ q["rotation"][0], float
        )
        part = h.kit[r["camera"]]["parts"][r["held"]]
        v = resize(
            r["camera"],
            r["held"],
            np.frombuffer(base64.b64decode(part["position"]), "<f4").reshape(-1, 3),
        )
        tri = v[np.frombuffer(base64.b64decode(part["index"]), "<u2").reshape(-1, 3)]
        gap = np.min(
            [
                measure(pts, f, g, tri[i : i + 168], 2)[:, 0]
                for i in range(0, len(tri), 168)
            ],
            axis=0,
        )
        result[k] = dict(tick=t, min_mm_left_right=(1000 * np.sqrt(gap)).tolist())
        if gap.max() > 1e-6:
            print(k, result[k], flush=True)
    h.write(OUT / "grip.json", result)
    print(
        len(result), np.max([r["min_mm_left_right"] for r in result.values()], axis=0)
    )


if __name__ == "__main__":
    main()
