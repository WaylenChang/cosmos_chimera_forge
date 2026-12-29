"""Audit all 82 carried, striking and defending shield-family clips after resizing."""

from motion809_shield import (
    SRC,
    OUT,
    ART,
    read,
    write,
    digest,
    np,
    geometry,
    mesh,
    load,
    fk,
    sources,
    group,
    floor,
    resize,
)
from motion807_shield_check import baseline


def missing(d, a, js, clip, k, menu):
    sampler = clip["samplers"][0]
    n = round(float(a(sampler["input"]).ravel()[-1]) * 120) + 1
    q = baseline(d, a, clip, np.arange(n) / (n - 1))
    q["time"] = np.arange(n) / 120
    row = dict(
        menu,
        clip=k,
        frames=(n - 1) // 4,
        template=k,
        event=0,
        events=[],
        folder="shield",
        file=k + ".npz",
    )
    props = group(js, row["camera"])[2]["tracks"][k]
    row["held"] = props["held"]
    row["shield"] = row["stem"] in ("sword_shield_guard", "axe_1h")
    nodes, _ = fk(d, a, q)
    for prefix, side in (("", "Right"), ("left_", "Left")):
        if prefix and not row["shield"]:
            continue
        m = np.array(props[prefix + "mount"]).reshape(4, 4).T
        q[prefix + "mount"] = m
        world = nodes[side + "Hand"] @ m
        q[prefix + "origin"] = world[:, :3, 3]
        q[prefix + "rotation"] = world[:, :3, :3]
    return row, q


def main():
    d, a, _ = load()
    g = geometry()
    js = (SRC / "studio.js").read_text("utf8")
    clips = {c["name"]: c for c in d["animations"]}
    prior = sources()
    new = {r["clip"]: r for r in read(OUT / "trial.json")}
    menu = read(ART / "motion797/room808b/menu.json")["actions"]
    result = {}
    for k, action in menu.items():
        if action.get("family") != "shield":
            continue
        if k in new or k in prior:
            r, p = (new[k], OUT / new[k]["file"]) if k in new else prior[k]
            assert digest(p) == r["source"]
            q = dict(np.load(p))
        else:
            r, q = missing(d, a, js, clips[k], k, action)
        v, s = mesh(g, r)
        x, y = floor(q, r, v, s)
        report = dict(
            samples=len(q["time"]),
            weapon=float(x.min()),
            shield=float(y.min()) if r["shield"] else None,
            weaponTick=float(x.argmin() / 4),
            shieldTick=float(y.argmin() / 4) if r["shield"] else None,
            source=r.get("source", "c6dcc77e"),
            revised=k in new,
        )
        if r["held"] == "sword" and not r.get("variant"):
            report["alternates"] = {}
            for name, tri in g[1].items():
                u, _ = floor(q, r, resize(r["camera"], name, tri), s)
                report["alternates"][name] = float(u.min())
        result[k] = report
        if (
            k not in prior
            or min(x.min(), y.min()) < 0.01
            or min(report.get("alternates", {}).values(), default=1) < 0
        ):
            print(k, report, flush=True)
    assert len(result) == 82
    write(OUT / "floor.json", result)


if __name__ == "__main__":
    main()
