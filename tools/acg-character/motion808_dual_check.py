"""Paired 807B/808 checks at the same source steps. The viewer stays independent."""

from time import perf_counter
from motion808_dual import (
    BASE,
    SOURCE,
    OUT,
    HANDS,
    load,
    read,
    write,
    m,
    np,
    fk,
    sample,
)
from motion807_dual_check import (
    parts,
    test,
    mounted_pairs,
    compare_motion,
    regions,
    hits,
    skin_mesh,
    linear,
    classify,
)


def screen(doc, a, row, q, surface, vertices):
    names, skin, blocks, checks, legs = surface
    src = row.get("baseClip", row["clip"])
    combos = mounted_pairs(src, row.get("variant", ""), vertices)
    tools = {h for pair in combos for h in pair}
    nodes, delta = fk(doc, a, q)
    report = compare_motion(row, q, nodes)
    heads = {}
    floors, flags = {}, {}
    for p, s in HANDS:
        grip = nodes[s + "Hand"] @ q[p + "mount"]
        origin, rotation = q[p + "origin"], q[p + "rotation"]
        assert np.max(abs(grip[:, :3, 3] - origin)) < 1e-8
        assert np.max(abs(grip[:, :3, :3] - rotation)) < 1e-8
        for h in sorted(tools):
            v = vertices[h] @ rotation.transpose(0, 2, 1) + origin[:, None, :]
            floors[s + h] = float(v[:, :, 1].min())
            heads[s, h] = (v.min(1), v.max(1), v.reshape(len(v), -1, 3, 3))
    for left, right in combos:
        lo, hi, A = heads["Left", left]
        mn, mx, B = heads["Right", right]
        for i in np.flatnonzero(((hi >= mn) & (mx >= lo)).all(1)):
            if test(A[i], B[i]):
                flags.setdefault("pair:" + left + "/" + right, []).append(int(i))
    # Include load, lead, contact, staggered release and recovery of each arm.
    picks = {4 * i for e in row["events"] for i in range(e - 6, e + 7)}
    picks.update(4 * e + u for e in row["events"] for u in (-3, -2, -1, 1, 2, 3))
    for i in sorted(picks):
        pts = skin @ np.stack([delta[n][i, :3] for n in names]).transpose(
            0, 2, 1
        ).reshape(-1, 3)
        for kind in hits(pts, blocks, checks):
            flags.setdefault("self:" + kind, []).append(i)
        for p, s in HANDS:
            bound = ((pts - q[p + "origin"][i]) @ q[p + "rotation"][i])[legs]
            lo, hi = bound.min(1), bound.max(1)
            for h in sorted(tools):
                v = vertices[h]
                cand = bound[((lo <= v.max(0)) & (hi >= v.min(0))).all(1)]
                if len(cand) and test(cand, v.reshape(-1, 3, 3)):
                    flags.setdefault("leg:" + s + h, []).append(i)
    return dict(
        **report,
        skin_samples=len(picks),
        pair_samples=len(combos) * len(q["time"]),
        min_floor_m=min(floors.values()),
        flags=flags,
    )


def check():
    start = perf_counter()
    doc, a = load()
    names, x, _, _, faces, j, w = skin_mesh(doc, a)
    labels = np.array([classify(n) for n in names])[j[np.arange(len(j)), w.argmax(1)]]
    legs = faces[np.isin(labels[faces], ["LeftLeg", "RightLeg"]).any(1)]
    surface = (names, linear(names, x, j, w), *regions(names, faces, j, w, x), legs)
    vertices = {
        k: parts.joint(g["left"])[0] for k, g in read(SOURCE / "parts.json").items()
    }
    base = {r["clip"]: r for r in read(BASE / "trial.json")}
    rows = read(OUT / "trial.json")
    evidence = {}
    for row in rows:
        k = row["clip"]
        old = base[k]
        assert old == dict(row, source=old["source"])
        entry = evidence[k] = {}
        for kind, folder, r in (("control", SOURCE, old), ("trial", OUT, row)):
            path = folder / r["file"]
            assert m.digest(path) == r["source"]
            q = dict(np.load(path))
            entry[kind] = dict(
                source=r["source"], **screen(doc, a, r, q, surface, vertices)
            )
            if kind == "trial":
                for e, s in zip(row["events"], row["sides"], strict=True):
                    v = sample(q, e, s)
                    assert (
                        v[3] < v[4] < v[5]
                        and 0 < v[6] < v[7] < v[8]
                        and v[5] > 7 * v[6]
                    )
        print(k, entry["control"]["flags"], entry["trial"]["flags"], flush=True)
    assert len(evidence) == len(rows) == 12
    for d in evidence.values():
        assert all(
            d["control"][k] == d["trial"][k] for k in ("skin_samples", "pair_samples")
        )
    totals = {
        k: sum(d["trial"][k] for d in evidence.values())
        for k in ("skin_samples", "pair_samples")
    }
    print(totals)
    write(
        OUT / "verified.json",
        dict(seconds=perf_counter() - start, per_version=totals, clips=evidence),
    )
    assert all(
        not r["flags"] and r["min_floor_m"] >= 0
        for d in evidence.values()
        for r in d.values()
    )


if __name__ == "__main__":
    check()
