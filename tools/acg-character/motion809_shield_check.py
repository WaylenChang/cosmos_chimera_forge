"""Sample uncovered skin and enlarged one-hand equipment at identical clocks."""

import sys
from motion809_shield import (
    geometry,
    mesh,
    load,
    controls_before_rolls,
    OUT,
    read,
    write,
    digest,
    fk,
    np,
)
from motion807_shield_check import skin_mesh, regions, linear, hits, crossing, test


def compare():
    d, a, _ = load()
    g = geometry()
    names, x, _, _, faces, j, w = skin_mesh(d, a)
    blocks, tests = regions(names, faces, j, w, x)
    skin = linear(names, x, j, w)
    bones = np.array(names)[j[np.arange(len(w)), w.argmax(1)]]
    keep = {}
    for side in ("Left", "Right"):
        hand = np.isin(
            bones,
            [
                b
                for b in names
                if b.startswith(side)
                and any(
                    p in b
                    for p in ("Hand", "Index", "Little", "Middle", "Ring", "Thumb")
                )
            ],
        )
        keep[side] = faces[~hand[faces].any(1)]
    control = controls_before_rolls()
    archive = OUT / "before-extra-rolls/paired.json"
    prior = read(archive) if archive.exists() else {}
    results = {}
    rows = read(OUT / "trial.json")
    quick = "--quick" in sys.argv
    for row in sorted(
        rows, key=lambda r: ("def_" not in r["clip"], r.get("variant") is not None)
    ):
        k = row["clip"]
        if (
            k in prior
            and prior[k]["source"] == row["source"]
            and prior[k]["control"] == control[k][0]["source"]
            and not quick
        ):
            results[k] = prior[k]
            continue
        if quick and row.get("variant"):
            continue
        e = row["event"] or 20
        ticks = sorted(
            set([e - 8, e - 5, e - 2, e, e + 2, e + 5, e + 8, e + 10])
            | ({14, 15, 16, 17, 26, 29} if row.get("mode") == "roll" else set())
        )
        if not quick:
            ticks = sorted(
                set(
                    ticks
                    + [
                        0,
                        row["frames"],
                        e - 10,
                        e - 6,
                        e - 4,
                        e - 3,
                        e - 1,
                        e + 1,
                        e + 3,
                        e + 6,
                        e + 9,
                        e + 12,
                    ]
                )
            )
        v, s = mesh(g, row)
        report = dict(
            ticks=ticks, source=row["source"], control=control[k][0]["source"]
        )
        for version, p in (("809", OUT / row["file"]), ("808B", control[k][1])):
            if version == "808B" and quick:
                continue
            assert digest(p) == report["source" if version == "809" else "control"]
            raw = dict(np.load(p))
            q = {b: v[np.array(ticks) * 4] for b, v in raw.items() if "mount" not in b}
            nodes, delta = fk(d, a, q)
            poses = (
                np.stack([delta[b][:, :3] for b in names], 1)
                .transpose(0, 1, 3, 2)
                .reshape(len(ticks), -1, 3)
            )
            issues = {}
            for i, tick in enumerate(ticks):
                skinV = skin @ poses[i]
                problem = {
                    name: int(n) for name, n in hits(skinV, blocks, tests).items()
                }
                tri = {}
                for name, side, prefix, tool in (
                    (row["held"], "Right", "", v),
                    ("shield", "Left", "left_", s),
                ):
                    if name == "shield" and not row["shield"]:
                        continue
                    world = nodes[side + "Hand"][i] @ raw[prefix + "mount"]
                    assert (
                        np.abs(world[:3, :3] - q[prefix + "rotation"][i]).max() < 1e-6
                    )
                    assert np.abs(world[:3, 3] - q[prefix + "origin"][i]).max() < 1e-6
                    t = tool @ world[:3, :3].T + world[:3, 3]
                    tri[name] = t
                    n = crossing(skinV, keep[side], t)
                    if n:
                        problem[name] = int(n)
                if row["shield"]:
                    n = test(tri[row["held"]], tri["shield"])
                    if n:
                        problem["head_shield"] = int(n)
                if problem:
                    issues[tick] = problem
            report[version] = issues
        results[k] = report
        print(k, report["809"], flush=True)
        if not quick:
            write(OUT / "paired-progress.json", results)
    if not quick:
        assert len(results) == len(rows) == 44
    write(OUT / ("quick.json" if quick else "paired.json"), results)


if __name__ == "__main__":
    compare()
