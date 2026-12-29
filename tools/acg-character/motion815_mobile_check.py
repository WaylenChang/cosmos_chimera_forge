"""Screen 815 mobile weapon grounds and exposed skin on authored clocks."""

from motion815_mobile import (
    OUT,
    STAGE,
    m,
    world,
    group,
    primary,
    mount,
    lock,
    profile,
    digest,
    read,
    write,
    np,
    paired,
)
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
from motion797_floor import hull
from motion797_travel import matrix


def parts(r, W, kit, t):
    name = r["held"]
    side = primary(r)
    if name == "bow":
        # The bow grip and limbs are morph surfaces. Screen the first
        # shape as a ground proxy, skip triangles for this moving shape.
        p = np.array([v["p"] for v in t])
        A = matrix(np.array([v["q"] for v in t]))
        v = np.vstack([hull(kit["geometry"][x]) for x in ("limbs", "grip")])
        yield side, A, p, None, v, 1
        return
    for s, prefix in [("Right", ""), ("Left", "left_")]:
        if prefix and "left_mount" not in t:
            continue
        if prefix + "mount" in t:
            H, h = W[s + "Hand"]
            T = np.array(t[prefix + "mount"]).reshape(4, 4).T
            A = H @ T[:3, :3]
            p = h + H @ T[:3, 3]
        else:
            pose = np.array(t["pose"])
            A = matrix(pose[:, 3:])
            p = pose[:, :3]
        piece = kit["parts"][t.get("profile", name)]
        yield s, A, p, triangle(piece), hull(piece), 4


def check(dest=OUT, short=False):
    rows = read(dest / "trial.json")
    if short:
        rows = [
            r
            for r in rows
            if r["held"]
            in (
                "boomerang",
                "lmg",
                "sniper",
                "rocket",
                "rifle",
                "gun",
                "handle",
                "tube",
            )
        ]
    _, d, a = m.read(STAGE / m.MODEL)
    b = profile(d, a)
    js = (STAGE / "studio.js").read_text("utf8")
    G = {cam: group(js, cam)[2] for cam in {r["camera"] for r in rows}}
    names, x, _, _, faces, j, w = skin_mesh(d, a)
    blocks, tests = regions(names, faces, j, w, x)
    skin = linear(names, x, j, w)
    bones = np.array(names)[j[np.arange(len(j)), w.argmax(1)]]
    hands = {}
    for side in ("Right", "Left"):
        mask = np.isin(
            bones,
            [
                n
                for n in names
                if n.startswith(side)
                and any(
                    p in n
                    for p in ("Hand", "Index", "Little", "Middle", "Ring", "Thumb")
                )
            ],
        )
        hands[side] = mask[faces].any(1)
    results = {}
    for r in rows:
        k, e = r["clip"], r["event"]
        assert digest(OUT / r["file"]) == r["source"]
        with np.load(OUT / r["file"]) as raw:
            q = dict(raw)
        W = world(q, b)
        fitted = lock(q.copy(), r, b)
        V = world(fitted, b)
        delta = max(abs(W[s + "Hand"][1] - V[s + "Hand"][1]).max() for s in hands)
        assert delta < 1e-6
        t = mount(G[r["camera"]]["tracks"][r["template"]], r, q, b)
        ticks = [0, e - 9, e - 4, e, e + 4, e + 9, e + 18]
        if short:
            ticks = [e - 9, e + 9, e + 18]
        result = results[k] = dict(source=r["source"], ticks=ticks, flags={}, tools={})
        tools = list(parts(r, W, G[r["camera"]], t))
        for side, A, p, tri, v, rate in tools:
            low = (A[:, 1] @ v.T).min(1) + p[:, 1]
            i = 1 if r["mode"] == "rise" else 0
            sign = -1 if r["mode"] == "sweep_r" else 1
            proj = sign * (A[e * rate, i] @ v.T + p[e * rate, i])
            tip = v[np.argmax(proj)]
            s = sign * (A[:, :, :] @ tip + p)[:, i]
            result["tools"][side] = dict(
                floor_mm=float(low.min() * 1000),
                edge_speed=float((s[(e + 1) * rate] - s[(e - 1) * rate]) * 15),
                edge_travel_mm=float((s[(e + 8) * rate] - s[(e - 8) * rate]) * 1000),
            )
        samples = {
            key: v[np.array(ticks) * 4]
            for key, v in q.items()
            if key[0].isupper() or key in ("hip", "time")
        }
        _, transforms = fk(d, a, samples)
        for j, tick in enumerate(ticks):
            pts = skin @ np.stack([transforms[n][j, :3].T for n in names]).reshape(
                -1, 3
            )
            counts = {key: int(v) for key, v in hits(pts, blocks, tests).items()}
            pair = []
            for side, A, p, tri, v, rate in tools:
                if tri is None:
                    continue
                skip = (hands["Left"] | hands["Right"]) if paired(r) else hands[side]
                index = tick * rate
                count = crossing((pts - p[index]) @ A[index], faces[~skip], tri)
                if count:
                    counts[side + "_weapon"] = int(count)
                pair.append(tri @ A[index].T + p[index])
            if len(pair) == 2:
                count = test(*pair)
                if count:
                    counts["weapons"] = int(count)
            if counts:
                result["flags"][str(tick)] = counts
        lead = result["tools"][primary(r)]
        if len(result["flags"]) or lead["floor_mm"] < 0 or lead["edge_speed"] <= 0:
            print(k, result["flags"], lead, flush=True)
        if len(results) % 9 == 0:
            write(dest / ("short.json" if short else "skin.json"), results)
    print(
        len(results),
        "sampled attacks",
        sum(len(r["ticks"]) for r in results.values()),
        "poses",
    )
    write(dest / ("short.json" if short else "skin.json"), results)


if __name__ == "__main__":
    import sys

    original = "--first" in sys.argv
    check(
        OUT / "A" if original else OUT, short=not original and "--full" not in sys.argv
    )
