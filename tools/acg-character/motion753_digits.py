"""Track visible finger-surface gaps to both prop handles at all native timestamps."""

from hashlib import sha256
from motion753_check import (
    setup,
    data,
    SPECS,
    fk,
    OUT,
    prop,
    DIGITS,
    LINKS,
    np,
    json,
    deform_blocks,
)


def audit():
    doc, arr, mesh, lab, *_ = setup()
    names, x, n, c, F, j, w = mesh
    table = {}
    for k in SPECS:
        q, g, event, style, digest, meshhash = data(k)
        assert sha256(prop.make(style)[0][0].tobytes()).hexdigest() == meshhash
        _, d = fk(doc, arr, q)
        mats = np.stack([d[b][:, :3] for b in names], 1)
        row = {}
        for s, side in [(1, "Left"), (-1, "Right")]:
            handle = prop.seat(s)
            axes = prop.tilt(s)
            ids = {
                finger: np.isin(lab, [side + finger + b for b in LINKS])
                for finger in DIGITS
            }
            mask = np.logical_or.reduce(list(ids.values()))
            points = x[mask]
            idx = j[mask]
            weight = w[mask]
            order = np.stack([ids[b][mask] for b in DIGITS])
            distances = []
            for i, mat in enumerate(mats):
                verts = deform_blocks(mat, idx, weight, points)
                local = ((verts - q["origin"][i]) @ q["rotation"][i] - handle) @ axes
                gap = np.hypot(
                    np.maximum(0, np.linalg.norm(local[:, ::2], axis=1) - 0.01625),
                    np.maximum(0, abs(local[:, 1]) - 0.061),
                )
                distances.append([1000 * gap[ix].min() for ix in order])
            for finger, values in zip(DIGITS, np.array(distances).T):
                row[side + finger] = dict(
                    min_mm=float(values.min()),
                    max_mm=float(values.max()),
                    event_mm=float(values[event * 4]),
                )
        table[k] = row
        print(
            k,
            round(
                max(r["max_mm"] for name, r in row.items() if name != "RightIndex"), 3
            ),
            round(row["RightIndex"]["event_mm"], 3),
            flush=True,
        )
    (OUT / "digits.json").write_text(json.dumps(table, indent=2))


if __name__ == "__main__":
    audit()
