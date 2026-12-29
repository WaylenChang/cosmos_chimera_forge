"""Paired samples of 809C and 810 uncovered skin and actual blade meshes."""

from motion810_blades import (
    DEST,
    HOME,
    CONTROL,
    TRIAL,
    HANDS,
    Weapons,
    m,
    np,
    read,
    write,
)
from motion434_screen import fk, skin_mesh
from motion742_check import linear
from motion807_shield_check import regions, hits, crossing, test, legacy


def main(*, all_ticks=False):
    d, a = m.read(CONTROL / m.MODEL)[1:]
    names, x, _, _, faces, j, w = skin_mesh(d, a)
    blocks, tests = regions(names, faces, j, w, x)
    skin = linear(names, x, j, w)
    bones = np.array(names)[j[np.arange(len(j)), w.argmax(1)]]
    keep = {}
    for side in ("Left", "Right", "Both"):
        skip = np.isin(
            bones,
            [
                name
                for name in names
                if (side == "Both" or name.startswith(side))
                and any(
                    part in name
                    for part in ("Hand", "Index", "Little", "Middle", "Ring", "Thumb")
                )
            ],
        )
        keep[side] = faces[~skip[faces].any(1)]
    weapons = Weapons()
    rows = {r["clip"]: r for r in read(TRIAL)}
    previous = DEST / "skin-first.json"
    old = read(previous) if previous.exists() else {}
    results = {}
    for r in read(DEST / "trial.json"):
        k = r["clip"]
        if r["family"] == "mobile" and (
            r["mode"] != "block"
            or r["held"]
            not in ("gun", "sickle", "bow", "sniper", "sidearm", "rocket", "right")
        ):
            continue
        if r["family"] == "mobile" and r["held"] == "bow" and "line" not in k:
            continue
        events = set(r["events"] or [r["event"] or r["frames"] // 2])
        ticks = sorted(
            {
                e + i
                for e in events
                for i in (
                    (-7, -5, -3, -1, 0, 3, 5) if k.startswith("chr_atk") else (-5, 0, 4)
                )
            }
        )
        if all_ticks:
            ticks = list(range(r["frames"] + 1))
        result = results[k] = dict(
            ticks=ticks, control=rows[k]["source"], trial=r["source"]
        )
        active = (
            HANDS
            if r["family"] == "dual"
            else HANDS[:1]
            if r["family"] != "mobile"
            else ()
        )
        parts = {side: legacy.triangle(weapons.part(r, side)) for side, p in active}
        for label, f in (
            ("control", HOME / rows[k]["folder"] / rows[k]["file"]),
            ("trial", DEST / r["file"]),
        ):
            assert m.digest(f) == result[label]
            item = old.get(k, {})
            if item.get(label) == result[label] and item.get("ticks") == ticks:
                result[label + "_flags"] = item[label + "_flags"]
                continue
            raw = dict(np.load(f))
            q = {
                key: value[np.array(ticks) * 4]
                for key, value in raw.items()
                if value.ndim and len(value) == len(raw["time"])
            }
            _, delta = fk(d, a, q)
            flags = result[label + "_flags"] = {}
            for idx, t in enumerate(ticks):
                pts = skin @ np.stack([delta[n][idx, :3].T for n in names]).reshape(
                    -1, 3
                )
                counts = {key: int(v) for key, v in hits(pts, blocks, tests).items()}
                pair = []
                for side, p in active:
                    M = q[p + "rotation"][idx]
                    origin = q[p + "origin"][idx]
                    tri = parts[side]
                    local = (pts - origin) @ M
                    count = crossing(
                        local, keep["Both" if r["family"] == "heavy" else side], tri
                    )
                    if count:
                        counts[side + "_weapon"] = int(count)
                    pair.append(tri @ M.T + origin)
                if len(pair) == 2:
                    c = test(*pair)
                    if c:
                        counts["weapons"] = int(c)
                if counts:
                    flags[t] = counts
        if result["trial_flags"]:
            print(k, result["control_flags"], result["trial_flags"], flush=True)
    write(DEST / ("skin-every-tick.json" if all_ticks else "skin.json"), results)
    print(
        len(results),
        "clips",
        sum(len(r["ticks"]) for r in results.values()),
        "paired poses",
    )


if __name__ == "__main__":
    main()
