"""Check final defense against 817C and reuse only identical heavy observations."""

from motion817_stage import STAGE, OUT, HOME, c, read, write
from motion817_carry import world, np, mv, tr, frame
from motion816_mobile import geometry, hull, grip
from motion812_blades_check import triangle, test


def weapons(s, k, q):
    (M, p, _), (N, x, _) = geometry(s, k, q)
    g = s.kit(612)["parts"][s.track(k)["profile"]]
    v = triangle(g)
    B, _ = frame(world(q, s.b), s.b)
    vertices = hull(g)
    axes = np.concatenate([B, N, M], axis=2)
    a = tr(axes) @ M @ vertices.T
    b = tr(axes) @ N @ vertices.T
    offset = mv(tr(axes), x - p)
    flags = np.flatnonzero(
        ~((a.max(2) < b.min(2) + offset) | (a.min(2) > b.max(2) + offset)).any(1)
    )
    return dict(
        keys=len(p),
        broad=int(len(flags)),
        cross=[int(i) / 4 for i in flags if test(v @ M[i].T + p[i], v @ N[i].T + x[i])],
    )


def run():
    previous = HOME / "817c"
    path = STAGE.with_name("motion817c")
    prior = read(previous / "integrity.json")
    assert c.digest(path / c.m.MODEL) == prior["model"]
    assert c.digest(path / "studio.js") == prior["player"]
    old = c.Study(path)
    s = c.Study(STAGE)
    assert s.menu == old.menu
    changes = []
    for k in read(OUT / "changes.json"):
        r = s.menu[k]
        x, y = old.read(k), s.read(k)
        if any(not np.array_equal(x[name], y[name]) for name in x):
            assert r["mode"] in ("guard", "block", "parry") and (
                r["camera"] in (605, 612) or r["stem"] == "harpoon_reel"
            ), k
            changes.append(k)
    assert len(changes) == 27, changes
    print(len(changes), "changed defenses", flush=True)
    write(OUT / "increment.json", dict(control="817c", keys=changes))
    for name in ("contact", "recovery"):
        result = read(previous / (name + ".json"))
        if name == "contact":
            assert not set(changes).intersection(result)
        else:
            for k in changes:
                if k in result["stocks"]:
                    result["stocks"][k] = grip(s.read(k), s.menu[k], s.b)
        write(OUT / (name + ".json"), result)
    paired = {}
    for k in changes:
        r = s.menu[k]
        if r["camera"] != 612:
            continue
        paired[k] = weapons(s, k, s.read(k))
        print(k, paired[k], flush=True)
        write(OUT / "pistols.json", paired)
    assert len(paired) == 18
    assert not any(x["cross"] for x in paired.values())


if __name__ == "__main__":
    run()
