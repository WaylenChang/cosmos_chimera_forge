"""Compare the uncovered body and mounted tools at the original 30 Hz times."""

from time import perf_counter

from motion810_wheel import (
    FULL,
    OUT,
    HANDS,
    read,
    write,
    m,
    np,
    fk,
    load,
    sources,
    tools,
)
from motion807_dual_check import (
    test,
    mounted_pairs,
    regions,
    hits,
    skin_mesh,
    linear,
    classify,
)


def check():
    start = perf_counter()
    doc, a = load()
    names, x, _, _, faces, j, w = skin_mesh(doc, a)
    labels = np.array([classify(n) for n in names])[j[np.arange(len(j)), w.argmax(1)]]
    legs = faces[np.isin(labels[faces], ["LeftLeg", "RightLeg"]).any(1)]
    blocks, tests = regions(names, faces, j, w, x)
    skin = linear(names, x, j, w)
    old = sources()
    v = tools()
    result = {}
    for row in read(OUT / "trial.json"):
        k = row["clip"]
        if row.get("baseClip", k) != FULL:
            continue
        heads = {
            h for pair in mounted_pairs(FULL, row.get("variant", ""), v) for h in pair
        }
        report = result[k] = {}
        for tag, path, pin in (
            ("809C", old[k][1], old[k][0]["source"]),
            ("810", OUT / row["file"], row["source"]),
        ):
            assert m.digest(path) == pin
            q = dict(np.load(path))
            _, delta = fk(doc, a, q)
            flags = {}
            ticks = list(range(13 * 4, 45 * 4 + 1, 4))
            for i in ticks:
                pts = skin @ np.stack([delta[n][i, :3].T for n in names]).reshape(-1, 3)
                for kind, count in hits(pts, blocks, tests).items():
                    flags.setdefault(kind, {})[i] = int(count)
                for p, side in HANDS:
                    local = (pts - q[p + "origin"][i]) @ q[p + "rotation"][i]
                    bound = local[legs]
                    lo, hi = bound.min(1), bound.max(1)
                    for h in heads:
                        tri = v[h]
                        cand = bound[((lo <= tri.max(0)) & (hi >= tri.min(0))).all(1)]
                        if len(cand) and test(cand, tri.reshape(-1, 3, 3)):
                            flags.setdefault(side + ":" + h, {})[i] = 1
            report[tag] = dict(source=pin, flags=flags, ticks120=ticks)
            print(k, tag, flags, flush=True)
    write(OUT / "skin.json", dict(seconds=perf_counter() - start, clips=result))
    assert len(result) == 2 and not any(rep["810"]["flags"] for rep in result.values())


if __name__ == "__main__":
    check()
