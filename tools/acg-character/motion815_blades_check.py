"""Screen authoring clips against exposed skin and actual right and left props."""

from motion815_blades import Rig, OUT, HANDS, m, np, read, write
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


def check():
    rig = Rig()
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
                    word in n
                    for word in ("Hand", "Index", "Little", "Middle", "Ring", "Thumb")
                )
            ],
        )
        keep[side] = faces[~hand[faces].any(1)]
    results = {}
    rows = read(OUT / "trial.json")
    for r in rows:
        k = r["clip"]
        e = r["event"]
        ticks = sorted(
            {
                2,
                e - 8,
                e - 4,
                e - 2,
                e,
                e + 2,
                e + 4,
                e + 8,
                r["frames"] - 4,
                *r["events"],
            }
        )
        ids = np.array(ticks) * 4
        tools = {}
        if r["camera"]:
            tools["Right"] = triangle(rig.part(r, "Right"))
        if r["shield"]:
            tools["Left"] = triangle(rig.kit(530)["parts"]["shield"])
        if r["family"] == "dual":
            tools["Left"] = triangle(rig.part(r, "Left"))
        assert m.digest(OUT / r["file"]) == r["source"]
        result = results[k] = dict(ticks=ticks, source=r["source"], flags={})
        with np.load(OUT / r["file"]) as raw:
            q = {key: v[ids] for key, v in raw.items() if len(v) == len(raw["time"])}
        _, delta = fk(d, a, q)
        for idx, t in enumerate(ticks):
            pts = skin @ np.stack([delta[n][idx, :3].T for n in names]).reshape(-1, 3)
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
                result["flags"][str(t)] = counts
        print(k, result["flags"], flush=True)
        write(OUT / "skin.json", results)
    print(
        len(results), "clips", sum(len(r["ticks"]) for r in results.values()), "poses"
    )


if __name__ == "__main__":
    check()
