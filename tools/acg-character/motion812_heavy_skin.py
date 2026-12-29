"""Paired 811/812 skin tests against the actual heavy mesh, excluding gripping digits."""

from motion812_heavy import load, h, np, ROOT, OUT, json
from motion434_screen import fk, skin_mesh
from motion742_check import linear
from motion732_skin import regions, hits
from motion445_skin import test
import base64


def triangle(part):
    pts = np.frombuffer(base64.b64decode(part["position"]), "<f4").reshape(-1, 3)
    ids = np.frombuffer(base64.b64decode(part["index"]), "<u2").reshape(-1, 3)
    return pts[ids].astype(float)


def crossing(pts, faces, tri):
    for axis in (0, 2, 1):
        col = pts[faces, axis]
        faces = faces[
            (col.min(1) <= tri[:, :, axis].max())
            & (col.max(1) >= tri[:, :, axis].min())
        ]
        if not len(faces):
            return 0
    # Long shafts and compact heads need separate broad phases. A common
    # bounding sphere can turn one ferrule check into millions of pairs.
    lengths = np.ptp(tri, axis=1).max(1)
    total = 0
    for bins in (
        lengths > 0.12,
        (lengths <= 0.12) & (lengths > 0.035),
        lengths <= 0.035,
    ):
        if not bins.any():
            continue
        group = tri[bins]
        low, high = group.min((0, 1)), group.max((0, 1))
        selected = pts[faces]
        selected = selected[
            ((selected.min(1) <= high) & (selected.max(1) >= low)).all(1)
        ]
        if len(selected) and len(group):
            for i in range(0, len(group), 64):
                total += test(selected, group[i : i + 64])
    return total


def samples(k, r):
    if k.startswith("chr_def_"):
        t = r["event"] or r["frames"] // 2
        return [0, 5, t - 1, t, t + 3, t + 7, r["frames"]]
    if k.startswith("chr_atk_"):
        if "_whirlwind_" in k or k.startswith("chr_atk_melee_"):
            return []
        t = r["event"] or r["frames"] // 2
        return [t - 4, t - 1, t, t + 2, t + 6] if t + 6 <= r["frames"] else []
    if k.endswith("roll"):
        return list(range(0, r["frames"] + 1, 5))
    return [0, 6, 10, 16, 21, r["frames"] // 2, r["frames"]]


def run(filter_keys):
    data = load()
    previous = {}
    for name in (
        ("skinatk_.json", "skinadv_hit_wpn_def_.json", "../skin.json")
        if OUT.name == "revision"
        else ("skinatk_.json", "skinadv_hit_wpn_def_.json")
    ):
        if (OUT / name).exists():
            previous.update(json.loads((OUT / name).read_bytes()))
    d, a = h.m.read(ROOT / h.m.MODEL)[1:]
    names, x, _, _, faces, j, w = skin_mesh(d, a)
    blocks, tests = regions(names, faces, j, w, x)
    skin = linear(names, x, j, w)
    bones = np.array(names)[j[np.arange(len(j)), w.argmax(1)]]
    digits = np.isin(
        bones,
        [
            n
            for n in names
            if any(
                p in n for p in ("Hand", "Index", "Middle", "Little", "Thumb", "Ring")
            )
        ],
    )
    keep = faces[~digits[faces].any(1)]
    results = {}
    for k, (r, src) in data.items():
        if filter_keys and not any(x in k for x in filter_keys):
            continue
        ticks = sorted(set(samples(k, r)))
        if not ticks or not (OUT / r["file"]).exists():
            continue
        factor = (len(src["time"]) - 1) // r["frames"]
        tri = triangle(h.kit[r["camera"]]["parts"][r["held"]])
        rec = results[k] = dict(ticks=ticks, source=h.m.digest(OUT / r["file"]))
        if k in previous and all(
            previous[k][name] == rec[name] for name in ["ticks", "source"]
        ):
            results[k] = previous[k]
            continue
        for label, orig in [
            ("control", src),
            ("trial", dict(np.load(OUT / r["file"]))),
        ]:
            if label == "control" and k in previous and previous[k]["ticks"] == ticks:
                rec[label] = previous[k][label]
                continue
            q = {key: val[np.array(ticks) * factor] for key, val in orig.items()}
            _, D = fk(d, a, q)
            flags = rec[label] = {}
            for i, t in enumerate(ticks):
                pts = skin @ np.stack([D[n][i, :3].T for n in names]).reshape(-1, 3)
                count = {name: int(z) for name, z in hits(pts, blocks, tests).items()}
                tool = crossing((pts - q["origin"][i]) @ q["rotation"][i], keep, tri)
                if tool:
                    count["weapon"] = int(tool)
                if count:
                    flags[t] = count
        h.write(OUT / ("report" + "".join(filter_keys) + ".json"), results)
        if rec["trial"]:
            print(k, rec["control"], rec["trial"], flush=True)
    h.write(OUT / ("skin" + "".join(filter_keys) + ".json"), results)
    print("paired samples", sum(len(r["ticks"]) for r in results.values()))


if __name__ == "__main__":
    import sys

    args = sys.argv[1:]
    if "--revision" in args:
        OUT = OUT / "revision"
        args.remove("--revision")
    run(args)
