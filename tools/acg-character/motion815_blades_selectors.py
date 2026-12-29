"""Reopen the sealed 815 blade motions and audit active 814D selector combinations."""

from itertools import product
from motion815_blades import (
    Rig,
    HANDS,
    OUT,
    np,
    m,
    read,
    unpack,
    write,
    measure,
    world,
)


def choices(g, r):
    short = r.get("variant") == "short"
    if r["family"] == "dual":
        for a, b in product(g.dual, repeat=2):
            if short == ({a, b} <= {"twin", "dagger", "wand"}):
                yield a, b
    elif r["camera"] in (548, 560, 587):
        for head in ("sword", *g.single):
            if short == (head in ("dagger", "wand")):
                yield head, ("shield" if r["shield"] else None)
    else:
        yield r["held"], ("shield" if r["shield"] else None)


def geometry(g, r, head, side):
    if r["family"] == "dual":
        part = g.dual[head][side.lower()]
    elif head == "shield":
        part = g.kit(530)["parts"][head]
    elif r["camera"] in (548, 560, 587) and head != "sword":
        part = g.single[head]
    else:
        part = g.part(r, side)
    return unpack(part["position"])


def check():
    g = Rig()
    rows = read(OUT / "trial.json")
    skin = read(OUT / "skin.json")
    old = read(OUT / "measure.json")
    assert {r["clip"] for r in rows} == set(old) == set(skin)
    assert len(rows) == len(skin) == 27
    axis = {"sweep_l": [1, 0, 0], "sweep_r": [-1, 0, 0], "rise": [0, 1, 0]}
    summary = {}
    for r in rows:
        k = r["clip"]
        assert m.digest(OUT / r["file"]) == r["source"] == skin[k]["source"]
        assert not skin[k]["flags"], k
        q = dict(np.load(OUT / r["file"]))
        src, _ = g.load(r["template"])
        assert q.keys() >= src.keys()
        assert np.array_equal(q["time"], np.arange(4 * r["frames"] + 1) / 120)
        for name in src:
            if name.endswith("mount"):
                assert np.allclose(src[name], q[name], rtol=0, atol=1e-6)
        for name in ("rotation", "origin", "left_rotation", "left_origin"):
            if name in q:
                q.pop(name)
        report = measure(g, q, r)
        assert old[k] == report
        info = summary[k] = dict(
            source=r["source"], heads={}, events=r["events"], combinations=0
        )
        expected = dict(zip(r["sides"], r["events"], strict=True))
        for pair in choices(g, r):
            info["combinations"] += 1
            for (side, p), head in zip(HANDS, pair, strict=True):
                if not head or side + "_" + head in info["heads"]:
                    continue
                row = report[side]
                assert row["wrist_deg"] < 70
                item = info["heads"][side + "_" + head] = {}
                if head == "unarmed":
                    tip = world(q, g.b)[side + "Hand"][1]
                else:
                    V = geometry(g, r, head, side)
                    A = q[p + "rotation"]
                    origin = q[p + "origin"]
                    floor = float((origin[:, 1] + (A[:, 1] @ V.T).min(1)).min() * 1000)
                    assert floor > 0, (k, head, floor)
                    item["floor_mm"] = floor
                    if head == "shield":
                        continue
                    assert not row["grip"]["reversed_keys"]
                    assert not row["grip"]["inverted_joint_keys"]
                    tip = origin + A[:, :, 1] * V[:, 1].max()
                if side in expected:
                    j = expected[side] * 4
                    velocity = (tip[j + 1] - tip[j - 1]) * 60
                    speed = float(velocity @ axis[r["mode"]])
                    assert speed > 0, (k, side, head, speed)
                    item["speed_mps"] = speed
    write(OUT / "selectors.json", summary)
    items = [i for v in summary.values() for i in v["heads"].values()]
    print(
        "Clips",
        len(summary),
        "selector combinations",
        sum(v["combinations"] for v in summary.values()),
        "poses",
        sum(len(v["ticks"]) for v in skin.values()),
        "min directed m/s",
        min(x["speed_mps"] for x in items if "speed_mps" in x),
        "min floor mm",
        min(x["floor_mm"] for x in items if "floor_mm" in x),
    )


if __name__ == "__main__":
    check()
