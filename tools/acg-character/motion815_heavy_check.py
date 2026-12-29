"""Reopen 815 heavy clips and audit hand, foot, tool and contact trajectories."""

from motion815_heavy import (
    OUT,
    read,
    write,
    digest,
    np,
    h,
    inputs,
    Scan,
    matrix,
    calculate,
    apply_grip,
)


def error(a, b):
    return max(
        float(abs(matrix(a[k]) - matrix(b[k])).max())
        if k[0].isupper()
        else float(abs(a[k] - b[k]).max())
        for k in a
        if k != "time"
    )


def verify():
    data, doc, get = inputs()
    rows = read(OUT / "trial.json")
    assert len({r["clip"] for r in rows}) == len(rows) == len(data) * 3
    audit = {}
    for stem, (base, sweep, idle, low) in data.items():
        probe = Scan(doc, get, base)
        for row in (r for r in rows if r["stem"] == stem):
            path = OUT / row["file"]
            assert digest(path) == row["source"]
            with np.load(path) as f:
                q = dict(f)
            mode, k = row["mode"], row["clip"]
            assert np.array_equal(q["time"], sweep["time"])
            assert row["events"] == base["events"] == [35]
            start, j = (low, 36 * 4) if mode == "rise" else (idle, 0)
            assert (
                max(
                    abs(q[key][[0, -1]] - np.array([start[key][j], idle[key][0]])).max()
                    for key in ("hip", "origin", "rotation")
                )
                < 1e-6
            )
            for key in q:
                if key[0].isupper():
                    assert (
                        abs(
                            matrix(q[key][[0, -1]])
                            - matrix(np.stack([start[key][j], idle[key][0]]))
                        ).max()
                        < 1e-6
                    ), (k, key)
            original = {name: p.copy() for name, p in q.items()}
            apply_grip(q, stem, h.b)
            assert error(q, original) < 1e-5
            q = original
            info = calculate(row, q, idle, mode)
            ticks = np.array(
                [5, 12, 18, 23, 27, 30, 33, 35, 37, 40, 45, 50, 52, 54, 58]
            )
            hits = probe.audit(q, 4 * ticks)
            audit[k] = dict(
                source=row["source"], ticks=ticks.tolist(), flags=hits, **info
            )
            write(OUT / "sampled.json", audit)
            print(k, hits, flush=True)


if __name__ == "__main__":
    verify()
