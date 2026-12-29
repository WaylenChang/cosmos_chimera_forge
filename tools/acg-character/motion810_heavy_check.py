"""Paired 809C to 810 heavy skin checks on final wield and support poses."""

import base64
from motion810_heavy import OUT, inputs, h, np, baseline
from motion809_heavy import resize
from motion434_screen import fk as skin_fk, skin_mesh
from motion742_check import linear
from motion732_skin import regions, hits
from motion445_skin import test, classify


def samples(r):
    k, e = r["clip"], r["event"]
    if (
        "_whirlwind_" in k
        or k.startswith("chr_atk_melee_")
        or k == "chr_atk_axe_hammer_2h_dash"
    ):
        return []
    if k.endswith("_whirlwind"):
        return [e + i for e in r["events"][-2:] for i in (-6, -3, -1, 0, 2, 5)]
    if k.endswith("_front"):
        return [5, 10, 14, 18] + list(range(20, 54))
    return [e + i for i in (-11, -8, -6, -4, -3, -2, -1, 0, 2, 4, 5, 6, 7, 8)]


def run(selected, fn):
    rows, d, a = inputs()
    names, x, _, _, faces, j, w = skin_mesh(d, a)
    main = j[np.arange(len(j)), w.argmax(1)]
    labels = np.array(names)[main]
    region = np.array([classify(s) for s in names])[main]
    body = faces[
        (
            np.isin(region, ["LeftLeg", "RightLeg", "Trunk", "Head"])
            | np.char.endswith(labels, "Arm")
        )[faces].any(1)
    ]
    trunk = faces[(region[faces] == "Trunk").any(1)]
    arms = {}
    for s, sign in [("Left", 1), ("Right", -1)]:
        far = (labels == s + "UpperArm") & (
            (x[:, 0] - h.b[s + "UpperArm"][0, 3]) * sign > 0.063
        )
        arms[s] = faces[far[faces].all(1)]
    deform = linear(names, x, j, w)
    blocks, checks = regions(names, faces, j, w, x)
    results = {}
    for k, r in rows.items():
        if selected and k not in selected:
            continue
        picks = sorted(set(samples(r)))
        if not picks:
            continue
        report = {"ticks": picks, "source": h.m.digest(OUT / r["file"])}
        part = h.kit[r["camera"]]["parts"][r["held"]]
        raw = np.frombuffer(base64.b64decode(part["position"]), "<f4").reshape(-1, 3)
        for version, source in [
            ("809C", baseline(r)),
            ("810", dict(np.load(OUT / r["file"]))),
        ]:
            q = {name: a[np.array(picks) * 4] for name, a in source.items()}
            _, delta = skin_fk(d, a, q)
            v = resize(r["camera"], r["held"], raw)
            tri = v[
                np.frombuffer(base64.b64decode(part["index"]), "<u2").reshape(-1, 3)
            ]
            low, high = v.min(0), v.max(0)
            flags = {}
            for idx, tick in enumerate(picks):
                points = deform @ np.stack(
                    [delta[n][idx, :3] for n in names], 0
                ).transpose(0, 2, 1).reshape(-1, 3)
                issue = {
                    name: int(n) for name, n in hits(points, blocks, checks).items()
                }
                for s in h.SIDES:
                    n = test(points[arms[s]], points[trunk])
                    if n:
                        issue[s + " upper"] = int(n)
                local = (points - q["origin"][idx]) @ q["rotation"][idx]
                candidates = body
                for axis in (0, 2, 1):
                    coord = local[:, axis][candidates]
                    candidates = candidates[
                        (coord.min(1) <= high[axis]) & (coord.max(1) >= low[axis])
                    ]
                for label in np.unique(labels[candidates[:, 0]]):
                    t = candidates[labels[candidates[:, 0]] == label]
                    n = test(local[t], tri)
                    if n:
                        issue["tool/" + str(label)] = n
                if issue:
                    flags[str(tick)] = issue
            report[version] = flags
        results[k] = report
        print(k, report["809C"], report["810"], flush=True)
        h.write(OUT / fn, results)
    h.write(OUT / fn, results)


if __name__ == "__main__":
    import sys

    run(sys.argv[2:], sys.argv[1] if len(sys.argv) > 1 else "skin.json")
