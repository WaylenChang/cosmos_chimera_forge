"""Reopen 814 paired attack keys and all 7 x 7 guard equipment combinations."""

import base64
import itertools
from motion814_dual import (
    OUT,
    Rig,
    HANDS,
    length,
    center,
    m,
    read,
    write,
    np,
    mount,
    FULL,
)
from motion812_blades_check import (
    triangle,
    test,
    skin_mesh,
    fk,
    linear,
    regions,
    hits,
    crossing,
)


def run(clearance=False):
    g = Rig()
    d, a = g.doc, g.a
    names, x, _, _, faces, j, w = skin_mesh(d, a)
    skin = linear(names, x, j, w)
    blocks, tests = regions(names, faces, j, w, x)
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
                    j in n
                    for j in ("Hand", "Index", "Little", "Middle", "Ring", "Thumb")
                )
            ],
        )
        keep[side] = faces[~hand[faces].any(1)]
    triangles = {
        head: {s: triangle(g.dual[head][s.lower()]) for s, p in HANDS}
        for head in g.dual
    }

    def body(q):
        _, delta = fk(d, a, q)
        return skin @ np.stack([delta[n][0, :3].T for n in names]).reshape(-1, 3)

    def screen(q, pair):
        pts = body(q)
        out = {key: int(n) for key, n in hits(pts, blocks, tests).items()}
        tools = []
        for (side, p), head in zip(HANDS, pair, strict=True):
            A = q[p + "rotation"][0]
            origin = q[p + "origin"][0]
            tri = triangles[head][side]
            count = crossing((pts - origin) @ A, keep[side], tri)
            if count:
                out[side + "_weapon"] = int(count)
            tools.append(tri @ A.T + origin)
        n = test(*tools)
        if n:
            out["weapons"] = int(n)
        return out

    def sample(clip, i):
        return {n: (v if n.endswith("mount") else v[[i]]) for n, v in clip.items()}

    arms = read(OUT / ("armsB.json" if clearance else "arms.json"))
    report = {}
    for r in read(OUT / "trial.json"):
        k = r["clip"]
        if clearance and k not in arms:
            continue
        path = OUT / r["file"]
        assert m.digest(path) == r["source"]
        old, _ = g.source(k)
        q = dict(np.load(path))
        assert np.array_equal(old["time"], q["time"])
        if r["family"] != "dual":
            continue
        assert not k.startswith(FULL)
        data = report[k] = dict(source=r["source"], samples=0, before={}, after={})
        if k in arms:
            i = 4 * (r["event"] or 20)
            cases = itertools.product(g.dual, repeat=2)
            errors = []
            for pair in cases:
                key = "/".join(pair)
                prev = sample(old, i)
                trial = sample(q, i)
                mode = "mixed" if pair.count("sword") == 1 else "regular"
                for (s, p), head in zip(HANDS, pair, strict=True):
                    for suffix in ("UpperArm", "LowerArm", "Hand"):
                        name = s + suffix
                        raw = base64.b64decode(arms[k][mode][head][name])
                        v = np.frombuffer(raw, "<f4").reshape(-1, 4)
                        assert len(v) == len(q["time"])
                        trial[name] = v[[i]].astype(float)
                    mount(trial, g.b, s, p)
                    _, c, A = center(trial, g.b)
                    verts = triangles[head][s][:, :, 1]
                    mid = 0.5 * (verts.min() + verts.max())
                    axis = trial[p + "rotation"][0, :, 1]
                    err = trial[p + "origin"][0] + axis * mid - c[0]
                    assert err[2] > 0.1
                    errors.append(
                        [
                            length(err[:2]) * 1000,
                            length((A[0].T @ err)[:2]) * 1000,
                            abs(A[0, :, 2] @ axis),
                        ]
                    )
                for label, pose in (("before", prev), ("after", trial)):
                    flags = screen(pose, pair)
                    if flags:
                        data[label][key] = flags
                data["samples"] += 1
            data["worst_projection_mm_chest_mm_dot"] = np.max(errors, axis=0).tolist()
            assert np.max(errors) < 0.001
        else:
            pair = (
                "twin"
                if r.get("variant") == "short"
                else {"dagger": "dagger", "medium": "hammer"}.get(
                    r.get("variant"), "sword"
                ),
            ) * 2
            ticks = set(e + x for e in r["events"] for x in (-4, 0, 4))
            if r.get("mode") in ("jump", "roll"):
                ticks |= {r["event"] + 6, r["event"] + 16, r["frames"]}
            for t in sorted(ticks):
                for label, pose in (("before", old), ("after", q)):
                    flags = screen(sample(pose, 4 * t), pair)
                    if flags:
                        data[label][str(t)] = flags
                data["samples"] += 1
        data["new"] = {
            key: value
            for key, value in data["after"].items()
            if key not in data["before"]
        }
        data["worse"] = {
            key: {
                name: count
                for name, count in flags.items()
                if count > data["before"][key].get(name, 0)
            }
            for key, flags in data["after"].items()
            if key in data["before"]
        }
        data["worse"] = {key: value for key, value in data["worse"].items() if value}
        print(
            k,
            data["samples"],
            len(data["before"]),
            len(data["after"]),
            len(data["new"]),
            len(data["worse"]),
            flush=True,
        )
        write(OUT / ("skinB.json" if clearance else "skin.json"), report)


if __name__ == "__main__":
    import sys

    run("--clearance" in sys.argv)
