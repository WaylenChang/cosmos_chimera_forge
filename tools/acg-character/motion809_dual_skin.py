"""Inspect uncovered limb and leg crossings at paired 809 source times."""

from time import perf_counter
from motion809_dual import (
    OUT,
    HANDS,
    FULL,
    SPIN,
    SEGMENTS,
    load,
    read,
    write,
    m,
    np,
    fk,
    source_rows,
)
from motion809_dual_check import tools
from motion807_dual_check import (
    test,
    mounted_pairs,
    regions,
    hits,
    skin_mesh,
    linear,
    classify,
    parts,
)
from motion808_dual import SOURCE
from motion809_dual_travel import exported
import sys


def check():
    travel = "--travel" in sys.argv
    timer = perf_counter()
    doc, a = load()
    names, x, _, _, faces, j, w = skin_mesh(doc, a)
    labels = np.array([classify(n) for n in names])[j[np.arange(len(j)), w.argmax(1)]]
    legs = faces[np.isin(labels[faces], ["LeftLeg", "RightLeg"]).any(1)]
    blocks, checks = regions(names, faces, j, w, x)
    skin = linear(names, x, j, w)
    result = {}
    old = source_rows()
    enlarged = tools()
    original = {
        k: parts.joint(g["left"])[0] for k, g in read(SOURCE / "parts.json").items()
    }
    total = 0
    for r in read(OUT / "trial.json"):
        k = r["clip"]
        src = r.get("baseClip", k)
        if travel != (k == "chr_adv_dual_roll"):
            continue
        if src in SEGMENTS:
            continue
        picks = {i * 4 for e in r["events"] for i in (e - 4, e - 1, e, e + 1, e + 4)}
        if src == FULL:
            picks.update(range(64, 173, 8))
        if src == SPIN:
            picks.update(range(88, 200, 12))
        if "roll" in k:
            picks.update(range(40, 122, 8))
        if "guard" in k:
            picks.update((0, 24, 48, 80, 100, 120, 152))
        if "cross" in k:
            picks.update(range(84, 109, 4))
        if travel:
            picks.update(range(40, 185, 2))
            pair = next(q for row, q in exported(doc, a) if row["clip"] == k)
            old[k] = dict(source="808B GLB c6dcc77e + player 9aee373e"), None
        assert picks
        total += len(picks)
        issue = result[k] = dict(steps=sorted(picks))
        heads = {
            h
            for pair in mounted_pairs(src, r.get("variant", ""), enlarged)
            for h in pair
        }
        for label, vertices, path, pin in (
            ("control", original, old[k][1], old[k][0]["source"]),
            ("trial", enlarged, OUT / r["file"], r["source"]),
        ):
            if path is None:
                q = pair
            else:
                assert m.digest(path) == pin
                q = dict(np.load(path))
            _, delta = fk(doc, a, q)
            flags = {}
            for i in sorted(picks):
                pts = skin @ np.stack([delta[n][i, :3].T for n in names]).reshape(-1, 3)
                for kind, v in hits(pts, blocks, checks).items():
                    flags.setdefault(kind, {})[i] = int(v)
                for p, s in HANDS:
                    local = (pts - q[p + "origin"][i]) @ q[p + "rotation"][i]
                    bound = local[legs]
                    lo, hi = bound.min(1), bound.max(1)
                    for h in heads:
                        v = vertices[h]
                        cand = bound[((lo <= v.max(0)) & (hi >= v.min(0))).all(1)]
                        if len(cand) and test(cand, v.reshape(-1, 3, 3)):
                            flags.setdefault(s + ":" + h, {})[i] = 1
            issue[label] = dict(source=pin, flags=flags)
        print(k, issue["control"]["flags"], issue["trial"]["flags"], flush=True)
    write(
        OUT / ("skin-roll.json" if travel else "skin.json"),
        dict(seconds=perf_counter() - timer, samples_per_version=total, clips=result),
    )
    print(total)


if __name__ == "__main__":
    check()
