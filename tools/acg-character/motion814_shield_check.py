"""Focused surface comparisons for 814 single weapons and guard variants."""

from motion814_shield import Owner, DEST, HANDS, m, np, read, write
from motion812_blades_check import (
    triangle,
    crossing,
    fk,
    skin_mesh,
    linear,
    regions,
    hits,
    test,
)


def check(rig, base=False):
    d, a = rig.doc, rig.a
    names, x, _, _, faces, j, w = skin_mesh(d, a)
    blocks, tests = regions(names, faces, j, w, x)
    skin = linear(names, x, j, w)
    bones = np.array(names)[j[np.arange(len(j)), w.argmax(1)]]
    keep = {}
    for side, p in HANDS:
        hand = np.isin(
            bones,
            [
                n
                for n in names
                if n.startswith(side)
                and any(
                    s in n
                    for s in ("Hand", "Index", "Little", "Middle", "Ring", "Thumb")
                )
            ],
        )
        keep[side] = faces[~hand[faces].any(1)]
    results = {}
    rows = (
        read(DEST / "base.json")
        if base
        else read(DEST / "added.json") + read(DEST / "trial.json")
    )
    for r in rows:
        k = r["clip"]
        e = r["event"] or r["frames"] // 2
        ticks = [e - 4, e, e + 4]
        if "_spin" in k:
            ticks.extend([e + 7, e + 11, e + 15])
        if "_front" in k or "_sweep" in k:
            ticks.extend([2, r["frames"] - 2, e + 10])
        if k.startswith("chr_def_"):
            ticks.extend([4, 7, 10, r["frames"] - 6])
        if "_roll" in k:
            ticks.extend([19, 25, 31, 37])
        if "_dash" in k:
            ticks.extend([22, 27, 30, 40])
        ticks = sorted(set(ticks))
        if base:
            ticks = sorted(
                set(ticks + [2, 6, 8, 11, 16, 19, r["frames"] - 9, r["frames"] - 3])
            )
        ids = np.array(ticks) * 4
        tools = {"Right": triangle(rig.part(r, "Right"))}
        if r["shield"]:
            tools["Left"] = triangle(rig.kit(530)["parts"]["shield"])
        assert m.digest(DEST / r["file"]) == r["source"]
        result = results[k] = dict(ticks=ticks, source=r["source"])
        for label, raw in [
            ("control", rig.source(r["template"])[0]),
            ("new", dict(np.load(DEST / r["file"]))),
        ]:
            q = {
                key: v[ids]
                for key, v in raw.items()
                if v.ndim and len(v) == len(raw["time"])
            }
            _, delta = fk(d, a, q)
            flags = result[label] = {}
            for idx, t in enumerate(ticks):
                pts = skin @ np.stack([delta[n][idx, :3].T for n in names]).reshape(
                    -1, 3
                )
                counts = {key: int(v) for key, v in hits(pts, blocks, tests).items()}
                pair = []
                for side, p in HANDS:
                    if side not in tools:
                        continue
                    A = q[p + "rotation"][idx]
                    origin = q[p + "origin"][idx]
                    tri = tools[side]
                    count = crossing((pts - origin) @ A, keep[side], tri)
                    if count:
                        counts[side + "_weapon"] = int(count)
                    pair.append(tri @ A.T + origin)
                if len(pair) == 2:
                    c = test(*pair)
                    if c:
                        counts["weapons"] = int(c)
                if counts:
                    flags[str(t)] = counts
        if result["new"] or result["control"]:
            print(k, result["control"], result["new"], flush=True)
        write(DEST / ("base-skin.json" if base else "skin.json"), results)
    print(
        len(results),
        "clips",
        sum(len(r["ticks"]) for r in results.values()),
        "paired poses",
    )


if __name__ == "__main__":
    import sys

    check(Owner(), "--base" in sys.argv)
