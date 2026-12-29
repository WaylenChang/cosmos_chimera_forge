"""Isolate the effect of enlarging the equipment in the two non-attack rolls."""

from motion809_shield import (
    OUT,
    controls_before_rolls,
    load,
    geometry,
    read,
    fk,
    np,
    write,
)
from motion807_shield_check import skin_mesh, linear, crossing


def main():
    d, a, _ = load()
    g, _ = geometry()
    names, x, _, _, faces, j, w = skin_mesh(d, a)
    skin = linear(names, x, j, w)
    dominant = np.asarray(names)[j[np.arange(len(w)), w.argmax(1)]]
    controls = controls_before_rolls()
    data = read(OUT / "paired.json")
    reports = {}
    for k, r in data.items():
        if not k.startswith("chr_adv_"):
            continue
        row, path = controls[k]
        q = dict(np.load(path))
        _, D = fk(d, a, q)
        issues = {}
        for t, parts in r["809"].items():
            i = int(t) * 4
            pts = skin @ np.stack([D[b][i, :3].T for b in names]).reshape(-1, 3)
            for name in parts:
                side, prefix = ("Left", "left_") if name == "shield" else ("Right", "")
                hand = np.isin(
                    dominant,
                    [
                        b
                        for b in names
                        if b.startswith(side)
                        and any(
                            p in b
                            for p in (
                                "Hand",
                                "Index",
                                "Little",
                                "Middle",
                                "Ring",
                                "Thumb",
                            )
                        )
                    ],
                )
                tri = g[name] @ q[prefix + "rotation"][i].T + q[prefix + "origin"][i]
                n = crossing(pts, faces[~hand[faces].any(1)], tri)
                issues[t] = dict(
                    part=name,
                    original=int(n),
                    enlargedControl=r["808B"][t][name],
                    new=parts[name],
                )
        reports[k] = issues
        print(k, issues, flush=True)
    write(OUT / "carry-geometry.json", reports)


if __name__ == "__main__":
    main()
