"""Paired unoccluded body, limb and held surface checks for 808 shield attacks."""

from motion808_shield import SRC, TRIAL, OUT, BEFORE, load, fk, np, read, write, digest
from motion807_shield_check import (
    json,
    legacy,
    group,
    skin_mesh,
    regions,
    linear,
    hits,
    crossing,
    test,
)


def compare():
    d, a = load()
    js = (SRC / "studio.js").read_text("utf8")
    stock = {
        k: legacy.triangle(group(js, i)[2]["parts"][k])
        for k, i in (("shield", 530), ("axe", 530), ("sword", 548))
    }
    swaps = {
        k: legacy.triangle(v)
        for k, v in json.JSONDecoder()
        .raw_decode(js.split("shield794=", 1)[1])[0]
        .items()
    }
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
    control = {r["clip"]: r for r in read(TRIAL)}
    results = {}
    rows = read(OUT / "trial.json")
    for row in rows:
        k = row["clip"]
        # Every changed 30 Hz pose, plus half-ticks on the way into impact.
        e = row["event"]
        ticks = sorted(
            set([0, row["frames"], *range(e - 9, e + 10), e + 13])
            | {e - 2.5, e - 1.5, e - 0.5, e + 0.5}
        )
        action = row.get("variant")
        head = (
            {"short": "dagger", "medium": "axe"}.get(action, action)
            if action
            else row["held"]
        )
        blade = swaps[head] if action else stock[head]
        report = dict(ticks=ticks, source=row["source"], control=control[k]["source"])
        for version, folder, entry in (("807B", BEFORE, control[k]), ("808", OUT, row)):
            p = folder / entry["file"]
            assert digest(p) == entry["source"]
            raw = dict(np.load(p))
            q = {
                b: v[np.rint(np.array(ticks) * 4).astype(int)]
                for b, v in raw.items()
                if "mount" not in b
            }
            nodes, delta = fk(d, a, q)
            poses = (
                np.stack([delta[b][:, :3] for b in names], 1)
                .transpose(0, 1, 3, 2)
                .reshape(len(ticks), -1, 3)
            )
            issues = {}
            for i, tick in enumerate(ticks):
                v = skin @ poses[i]
                problem = {name: int(n) for name, n in hits(v, blocks, tests).items()}
                tri = {}
                for name, side, prefix, tool in (
                    (head, "Right", "", blade),
                    ("shield", "Left", "left_", stock["shield"]),
                ):
                    world = nodes[side + "Hand"][i] @ raw[prefix + "mount"]
                    assert (
                        np.abs(world[:3, :3] - q[prefix + "rotation"][i]).max() < 1e-8
                    )
                    assert np.abs(world[:3, 3] - q[prefix + "origin"][i]).max() < 1e-8
                    t = tool @ world[:3, :3].T + world[:3, 3]
                    tri[name] = t
                    n = crossing(v, keep[side], t)
                    if n:
                        problem[name] = int(n)
                n = test(tri[head], tri["shield"])
                if n:
                    problem["head_shield"] = int(n)
                if problem:
                    issues[tick] = problem
            report[version] = issues
        for field, old, new in (
            ("new", "807B", "808"),
            ("worse", "807B", "808"),
            ("cleared", "808", "807B"),
        ):
            changes = {}
            for tick, issues in report[new].items():
                for name, value in issues.items():
                    prev = report[old].get(tick, {}).get(name, 0)
                    if value > prev and (field == "worse") == bool(prev):
                        changes.setdefault(name, []).append(tick)
            report[field] = changes
        results[k] = report
        print(k, report["new"], report["worse"], report["cleared"], flush=True)
    assert len(results) == len(rows) == 18
    write(OUT / "paired.json", results)
    assert not any(r["new"] or r["worse"] for r in results.values())


if __name__ == "__main__":
    compare()
